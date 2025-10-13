import React, { useState, useRef } from "react";
import { signOut } from "firebase/auth";
import { auth } from "../firebase";
import { useNavigate } from "react-router-dom";

function EmotionApp() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [uploadedImage, setUploadedImage] = useState(null);
  const [emotion, setEmotion] = useState("-");
  const [tracks, setTracks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const navigate = useNavigate();
  let stream = null;

  // ✅ Logout
  const handleLogout = async () => {
    try {
      await signOut(auth);
      alert("✅ Logged out successfully!");
      navigate("/login");
    } catch (err) {
      console.error(err);
      alert("❌ Error logging out. Try again.");
    }
  };

  // ✅ Camera Functions
  const startCamera = async () => {
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: true });
      if (videoRef.current) videoRef.current.srcObject = stream;
    } catch (err) {
      console.error("Error accessing camera:", err);
      setError("Unable to access camera.");
    }
  };

  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      videoRef.current.srcObject.getTracks().forEach((track) => track.stop());
      videoRef.current.srcObject = null;
    }
  };

  const captureEmotion = async () => {
    setLoading(true);
    setError("");

    const video = videoRef.current;
    const canvas = canvasRef.current;

    if (!video || video.readyState !== 4) {
      setLoading(false);
      return;
    }

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(async (blob) => {
      if (!blob) {
        setLoading(false);
        return;
      }

      const formData = new FormData();
      formData.append("file", blob, "frame.jpg");

      try {
        const response = await fetch("http://127.0.0.1:5000/predict", {
          method: "POST",
          body: formData,
        });

        const data = await response.json();
        setEmotion(data.emotion || "unknown");
        setTracks(data.tracks || []);
        setError(data.error || "");
      } catch (err) {
        console.error(err);
        setError("Network or server error.");
        setEmotion("unknown");
        setTracks([]);
      } finally {
        setLoading(false);
      }
    }, "image/jpeg");
  };

  // ✅ Image Upload Functions
  const handleImageUpload = (event) => {
    const file = event.target.files[0];
    if (file) setUploadedImage(URL.createObjectURL(file));
  };

  const submitUploadedImage = async () => {
    if (!uploadedImage) return;

    setLoading(true);
    setError("");

    const fileInput = document.getElementById("uploadInput");
    const file = fileInput.files[0];
    if (!file) {
      setLoading(false);
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      setEmotion(data.emotion || "unknown");
      setTracks(data.tracks || []);
      setError(data.error || "");
    } catch (err) {
      console.error(err);
      setError("Network or server error.");
      setEmotion("unknown");
      setTracks([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header style={{ position: "relative", marginBottom: "25px" }}>
  <h1>🎵 EmoTune Project</h1>
  <button className="logout-btn" onClick={handleLogout}>
    Logout
  </button>
</header>


      <main className="main-container">
        {/* Left Panel */}
        <div className="left-panel">
          <section className="camera-section">
            <h2>Live Camera Preview</h2>
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              width="400"
              height="300"
            />
            <div className="button-group">
              <button onClick={startCamera} disabled={loading}>
                Start Camera
              </button>
              <button onClick={captureEmotion} disabled={loading}>
                Capture Emotion
              </button>
              <button onClick={stopCamera} disabled={loading}>
                Stop Camera
              </button>
            </div>
            <canvas ref={canvasRef} style={{ display: "none" }} />
          </section>

          <section className="upload-section">
            <h2>Upload Image</h2>
            <input
              id="uploadInput"
              type="file"
              accept="image/*"
              onChange={handleImageUpload}
              disabled={loading}
            />
            {uploadedImage && <img src={uploadedImage} alt="Uploaded Preview" />}
            <button onClick={submitUploadedImage} disabled={loading}>
              Submit Uploaded Image
            </button>
          </section>
        </div>

        {/* Right Panel */}
        <div className="right-panel">
          <section className="result-section">
            <h2>Detected Emotion</h2>
            <p className={`emotion-result ${emotion === "unknown" ? "unknown" : ""}`}>
              {emotion}
            </p>

            <h2>Now Playing</h2>
            {tracks.length > 0 ? (
              <div className="tracks-container">
                {tracks.map((track, index) => (
                  <div key={index} className="track-card">
                    <div className="track-info">
                      <a
                        href={track.external_url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        {track.name}
                      </a>
                      <span>{track.artist}</span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p>No tracks available</p>
            )}

            {loading && <p className="loading">⏳ Processing...</p>}
            {error && <p className="error">❌ {error}</p>}
          </section>
        </div>
      </main>
    </div>
  );
}

export default EmotionApp;
