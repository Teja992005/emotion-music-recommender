import os
import numpy as np
import cv2
from flask import Flask, request, jsonify
from flask_cors import CORS
from tensorflow.keras.models import load_model
from tensorflow.keras.utils import register_keras_serializable
from PIL import Image
import tensorflow as tf

# Spotify utils
from app.utils.spotify import get_spotify_token, get_tracks_by_genre

app = Flask(__name__)
CORS(app)

# ===============================
# Load Haar Cascade for face detection
# ===============================
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# ===============================
# Register Lambda preprocessing
# ===============================
@register_keras_serializable()
def preprocess_grayscale_to_rgb(x):
    return tf.image.grayscale_to_rgb(x)

# ===============================
# Load model
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "../../ml/mobilenetv2_emotion_final.keras")

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")

model = load_model(MODEL_PATH, compile=False)
print("✅ Model loaded successfully!")

# Emotion classes
EMOTIONS = ["angry", "fear", "happy", "sad", "surprise", "neutral"]

# Map emotions to Spotify genres
GENRE_MAP = {
    "happy": "pop",
    "sad": "sad",
    "angry": "rock",
    "fear": "dark",
    "surprise": "pop",
    "neutral": "chill",
}

# ===============================
# Helper: preprocess uploaded image
# ===============================
def preprocess_image(file):
    try:
        # Load as grayscale
        img = np.array(Image.open(file).convert("L"))
    except Exception as e:
        raise ValueError(f"Failed to open image: {str(e)}")

    # Detect face
    faces = face_cascade.detectMultiScale(img, scaleFactor=1.1, minNeighbors=5)

    if len(faces) > 0:
        x, y, w, h = faces[0]
        face_img = img[y:y+h, x:x+w]
    else:
        face_img = img

    # Resize to model's expected input
    face_img = cv2.resize(face_img, (96, 96))

    # Normalize
    face_img = face_img / 255.0

    # Expand dims
    face_img = np.expand_dims(face_img, axis=(0, -1))  # shape: (1, 96, 96, 1)

    # Optional: convert to RGB if your model was trained that way
    # face_img = preprocess_grayscale_to_rgb(face_img)  # shape: (1, 96, 96, 3)

    return face_img

# ===============================
# Routes
# ===============================
@app.route("/", methods=["GET"])
def home():
    return "✅ Flask backend is running! Use /predict for emotion detection."

@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    try:
        img_array = preprocess_image(file)
        preds = model.predict(img_array)
        emotion_idx = int(np.argmax(preds))
        emotion = EMOTIONS[emotion_idx].lower()

        genre = GENRE_MAP.get(emotion, "pop")
        token = get_spotify_token()
        tracks = get_tracks_by_genre(token, genre, limit=3)

        return jsonify({"emotion": emotion, "tracks": tracks})

    except ValueError as ve:
        emotion = "unknown"
        token = get_spotify_token()
        tracks = get_tracks_by_genre(token, "pop", limit=3)
        return jsonify({"emotion": emotion, "tracks": tracks, "error": str(ve)}), 200
    except Exception as e:
        print("❌ Error:", e)
        return jsonify({"error": "Internal server error"}), 500

@app.route("/spotify-track", methods=["GET"])
def spotify_track():
    emotion = request.args.get("emotion", "").lower()
    if not emotion:
        return {"error": "No emotion provided"}, 400

    genre = GENRE_MAP.get(emotion, "pop")
    token = get_spotify_token()
    tracks = get_tracks_by_genre(token, genre, limit=3)

    return {"tracks": tracks}

if __name__ == "__main__":
    app.run(debug=True)
