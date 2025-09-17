import os
import numpy as np
import cv2
from flask import Flask, request, jsonify
from flask_cors import CORS
from tensorflow.keras.models import load_model
from PIL import Image

from app.utils.spotify import get_spotify_token, get_tracks_by_genre

app = Flask(__name__)
CORS(app)

# ===============================
# Load Haar Cascade for face detection
# ===============================
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

# ===============================
# Load model
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "../../ml/emotion_model.keras")

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found at {MODEL_PATH}")

model = load_model(MODEL_PATH)
print("✅ Model loaded successfully!")

# Emotion classes
EMOTIONS = ["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]

# Spotify genre map
GENRE_MAP = {
    "happy": "pop",
    "sad": "sad",
    "angry": "rock",
    "fear": "dark",
    "surprise": "pop",
    "neutral": "chill",
    "disgust": "metal",
}

# ===============================
# Helper: preprocess uploaded/captured image
# ===============================
def preprocess_image(file):
    # Read the file and convert to grayscale
    img = np.array(Image.open(file).convert("L"))

    # Detect faces
    faces = face_cascade.detectMultiScale(img, scaleFactor=1.1, minNeighbors=5)
    if len(faces) == 0:
        raise ValueError("No face detected in the image.")

    # Take first face
    x, y, w, h = faces[0]
    face_img = img[y:y+h, x:x+w]

    # Resize, normalize, and add batch/channel dimensions
    face_img = cv2.resize(face_img, (48, 48))
    face_img = face_img / 255.0
    face_img = np.expand_dims(face_img, axis=(0, -1))
    return face_img

# ===============================
# Routes
# ===============================
@app.route("/", methods=["GET"])
def home():
    return "✅ Flask backend is running! Go to /predict to send images."

@app.route("/spotify-test")
def spotify_test():
    token = get_spotify_token()
    tracks = get_tracks_by_genre(token, "happy", limit=3)
    return {"token": token, "tracks": tracks}

@app.route("/predict", methods=["POST"])
def predict():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]

    try:
        # Preprocess the image and predict emotion
        img_array = preprocess_image(file)
        preds = model.predict(img_array)
        emotion_idx = np.argmax(preds)
        emotion = EMOTIONS[emotion_idx].lower()

        # Map emotion to Spotify genre
        genre = GENRE_MAP.get(emotion, "pop")

        # Fetch Spotify tracks for the detected emotion
        token = get_spotify_token()
        tracks = get_tracks_by_genre(token, genre, limit=3)

        print(f"🎭 Detected emotion: {emotion}")
        print(f"🎵 Fetching Spotify tracks for: {genre}")

        return jsonify({
            "emotion": emotion,
            "tracks": tracks
        })

    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route("/spotify-track", methods=["GET"])
def spotify_track():
    emotion = request.args.get("emotion", "").lower()
    if not emotion:
        return {"error": "No emotion provided"}, 400

    token = get_spotify_token()
    genre = GENRE_MAP.get(emotion, "pop")
    tracks = get_tracks_by_genre(token, genre, limit=3)

    print(f"🎭 Emotion query: {emotion}")
    print(f"🎵 Returning Spotify tracks for: {genre}")

    return {"tracks": tracks}

# ===============================
# Run server
# ===============================
if __name__ == "__main__":
    app.run(debug=True)
