EmoTune — Emotion-Based Music Player 🎵

EmoTune is a web application that detects facial emotions from webcam or uploaded images and plays music tracks from Spotify based on the detected emotion.
 
✨ Features
Real-time emotion detection using a CNN model trained on facial-emotion datasets.
Fetches emotion-based Spotify tracks dynamically via Spotify API.
Supports live webcam preview and image uploads.
Responsive, aesthetically designed frontend with album art thumbnails.
Secure handling of Spotify API credentials in the backend .env file.

✅ Milestone 1 Status
 Repository structured into frontend, backend, ml, docs.
 Python & Node.js environments set up with dependencies installed.
 Facial-emotion dataset preprocessed and split into train/val/test.
 Baseline CNN model defined and tested for all emotions.
 Frontend skeleton built with webcam preview, emotion display, and placeholders for music.
 Spotify Developer app created, credentials stored securely

🎯 Usage
Live Camera:
Start camera → capture frame → detect emotion → see recommended tracks.
Image Upload:
Upload a facial image → submit → detect emotion → see recommended tracks.
Track list includes album art thumbnails and clickable links to Spotify.
Detected emotion and recommended tracks are also logged in the console for debugging.

📁 Folder Structure
emotion-music-project
│
├── backend/           # Flask backend
├── frontend/          # React frontend
├── ml/                # Machine learning model & data
├── docs/              # Documentation
├── .gitignore
├── README.md
└── .env.example


🔑 Spotify Setup
Create a Spotify Developer Account
Create a new app → obtain Client ID and Client Secret
Add Redirect URIs for local and deployed URLs (e.g., http://localhost:3000/callback).
Store credentials securely in .env.
Refresh tokens using app/utils/spotify.py.
Spotify API uses a genre mapping for emotions:
Happy → Pop
Sad → Sad
Angry → Rock
Fear → Dark
Surprise → Pop
Neutral → Chill
Disgust → Metal

⚙️ Notes
CNN model expects 48×48 grayscale images.
If no face is detected, an error is returned.
Make sure your backend is running before using the frontend.
