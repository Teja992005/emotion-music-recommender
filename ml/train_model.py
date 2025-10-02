# backend/app/main.py
import os
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

# Spotify utils
from app.utils.spotify import get_spotify_token, get_tracks_by_genre

# ==========================
# Flask app setup
# ==========================
app = Flask(__name__)
CORS(app)

# ==========================
# Load trained model
# ==========================
MODEL_PATH = os.path.join(os.path.dirname(__file__), "mobilenetv2_emotion_final.keras")
model = load_model(MODEL_PATH, compile=False)

# Class labels
EMOTIONS = ["Angry", "Fear", "Happy", "Sad", "Surprise", "Neutral"]

# ==========================
# Helper function
# ==========================
def preprocess_input_image(img_array):
    """
    Converts grayscale image to RGB, normalizes, and adds batch dimension.
    """
    if img_array.ndim == 2:
        img_array = np.stack([img_array]*3, axis=-1)  # grayscale -> 3 channels
    img_array = img_array / 255.0  # normalize
    img_array = np.expand_dims(img_array, axis=0)  # add batch dimension
    return img_array

# ==========================
# Prediction + Spotify route
# ==========================
@app.route("/predict", methods=["POST"])
def predict_emotion():
    file = request.files.get("image")
    if not file:
        return jsonify({"error": "No image uploaded"}), 400

    # Load image as grayscale
    img = image.load_img(file, color_mode="grayscale", target_size=(48, 48))
    img_array = image.img_to_array(img)

    # Preprocess
    preprocessed = preprocess_input_image(img_array)

    # Predict
    preds = model.predict(preprocessed)
    emotion_idx = int(np.argmax(preds))
    emotion = EMOTIONS[emotion_idx]

    # Spotify recommendation
    try:
        token = get_spotify_token()
        tracks = get_tracks_by_genre(emotion.lower(), token)
    except Exception as e:
        tracks = []
        print(f"Spotify Error: {e}")

    return jsonify({
        "emotion": emotion,
        "probabilities": {EMOTIONS[i]: float(preds[0][i]) for i in range(len(EMOTIONS))},
        "spotify_tracks": tracks
    })

# ==========================
# Health check route
# ==========================
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

# ==========================
# Run Flask
# ==========================
if __name__ == "__main__":
    app.run(debug=True)
