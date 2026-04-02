<div align="center">
  <h1>🎵 EmoTune — AI-Based Emotion-Aware Music Recommender 🎵</h1>
  <p>
    <strong>A smart web application that detects your facial emotions and curates the perfect Spotify playlist for your mood.</strong>
  </p>
  
  [![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](#)
  [![React](https://img.shields.io/badge/React-18.x-61DAFB?logo=react&logoColor=black)](#)
  [![Flask](https://img.shields.io/badge/Flask-Backend-green?logo=flask&logoColor=white)](#)
  [![Spotify API](https://img.shields.io/badge/Spotify-API-1ED760?logo=spotify&logoColor=white)](#)
</div>

---

## 📖 Overview

**EmoTune** takes your music listening experience to the next level. By leveraging a custom-trained Convolutional Neural Network (CNN), EmoTune analyzes your facial expressions in real-time—either via live webcam or image upload—to detect your current emotional state. It then dynamically fetches and recommends Spotify tracks that perfectly match your mood!

## ✨ Key Features

- **Real-Time Emotion Detection:** Analyzes facial expressions using a highly accurate CNN model.
- **Smart Music Curation:** Seamlessly integrates with the **Spotify API** to recommend tracks tailored to 7 distinct emotional states.
- **Flexible Inputs:** Interact via a live webcam feed or simply upload a photo.
- **Modern UI/UX:** A beautifully designed, responsive React frontend featuring album art thumbnails, sleek animations, and dark/light modes.
- **Secure Architecture:** Robust handling of API credentials and user data with environment variables.

---

## 🛠️ Tech Stack

**Frontend:**
- React.js / HTML5 / CSS3
- WebRTC (for Live Webcam access)

**Backend:**
- Python & Flask
- Spotify Web API (Spotipy / direct REST implementation)

**Machine Learning:**
- TensorFlow / Keras (CNN architecture)
- OpenCV (Face detection & image preprocessing)
- Pandas & NumPy (Data manipulation)

---

## 📂 Project Structure

```text
emotion-music-project/
│
├── backend/           # Flask server, route handlers, and Spotify authentication logic
├── frontend/          # React.js application with interactive UI
├── ml/                # CNN model architecture, training scripts, and datasets
├── docs/              # Comprehensive project documentation
├── .env.example       # Example environment variables
└── README.md          # Project overview
```

---

## 🚀 Getting Started

Follow these instructions to set up the project locally.

### Prerequisites

- **Node.js** (v16 or higher) and npm 
- **Python** (v3.8 or higher)
- A **Spotify Developer Account** (to obtain API credentials)

### 1. Spotify API Setup

1. Go to the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard/).
2. Create a new App and obtain your `Client ID` and `Client Secret`.
3. Add `http://localhost:3000/callback` (or your relevant URL) to the **Redirect URIs** in your app settings.

### 2. Backend Setup

Open a terminal and navigate to the `backend` directory:

```bash
cd backend

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure Environment Variables
cp .env.example .env
# Open .env and add your Spotify Client ID and Secret
```

### 3. Frontend Setup

Open a new terminal window and navigate to the frontend directory:

```bash
cd frontend/emotion-music-ui

# Install dependencies
npm install

# Start the frontend development server
npm start
```

---

## 🧠 How the ML Model Works

Our vision model relies on a **Convolutional Neural Network (CNN)** trained on extensive facial-emotion datasets. 
- Input expected: `48x48 pixel` grayscale images.
- The model classifies faces into one of **7 emotions**, mapping directly to Spotify music genres:

| Emotion | Musical Genre / Vibe |
|---------|-----------------------|
| 😄 Happy | Pop / Upbeat |
| 😢 Sad | Acoustic / Sad |
| 😡 Angry | Rock / Heavy Metal |
| 😨 Fear | Dark / Ambient |
| 😲 Surprise| Electro / Pop |
| 😐 Neutral | Chill / Lo-Fi |
| 🤢 Disgust | Metal / Intensity |

---

## 🎯 Usage Instructions

1. **Start both servers:** Ensure both your Flask backend and React frontend are actively running.
2. **Access the App:** Open your browser and navigate to `http://localhost:3000`.
3. **Choose Input Method:** 
   - Select **Live Camera** to let the app instantly read your mood.
   - Choose **Image Upload** to provide a static photo.
4. **Discover Music:** EmoTune will detect the face, analyze the emotion, and present a curated list of Spotify tracks complete with album art and direct play links.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](#) if you want to contribute.

---

## 📝 License

This project is open-sourced under the MIT License.
