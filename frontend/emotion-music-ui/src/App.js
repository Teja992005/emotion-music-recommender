import React, { useRef, useState } from "react";
import "./App.css";

function App() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [uploadedImage, setUploadedImage] = useState(null);
  const [emotion, setEmotion] = useState("-");
  const [tracks, setTracks] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  let stream = null;

  // Start camera
  const startCamera = async () => {
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: true });
      if (videoRef.current) videoRef.current.srcObject = stream;
    } catch (err) {
      console.error("Error accessing camera:", err);
      setError("Unable to access camera.");
    }
  };

  // Stop camera
  const stopCamera = () => {
    if (videoRef.current && videoRef.current.srcObject) {
      let tracks = videoRef.current.srcObject.getTracks();
      tracks.forEach((track) => track.stop());
      videoRef.current.srcObject = null;
    }
  };

  // Capture frame and send to backend
  const captureEmotion = async () => {
    setLoading(true);
    setError("");
    const canvas = canvasRef.current;
    const video = videoRef.current;

    if (!video || video.readyState !== 4) {
      console.error("Video not ready yet");
      setLoading(false);
      return;
    }

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(async (blob) => {
      if (!blob) {
        console.error("Failed to create image blob");
        setLoading(false);
        return;
      }

      const formData = new FormData();
      formData.append("file", blob, "frame.jpg");

      try {
        console.log("➡ Sending frame to backend...");
        const response = await fetch("http://127.0.0.1:5000/predict", {
          method: "POST",
          body: formData,
        });

        const data = await response.json();
        console.log("✅ Backend response (webcam):", data);

        if (response.ok) {
          setEmotion(data.emotion || "Unknown");
          setTracks(data.tracks || []);
        } else {
          setError(data.error || "Error processing image.");
          setEmotion("-");
          setTracks([]);
        }
      } catch (err) {
        console.error("❌ Error sending frame to backend:", err);
        setError("Network or server error.");
        setEmotion("-");
        setTracks([]);
      } finally {
        setLoading(false);
      }
    }, "image/jpeg");
  };

  // Handle image upload
  const handleImageUpload = (event) => {
    const file = event.target.files[0];
    if (file) setUploadedImage(URL.createObjectURL(file));
  };

  // Submit uploaded image for prediction
  const submitUploadedImage = async () => {
    if (!uploadedImage) {
      alert("Please upload an image first!");
      return;
    }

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
      console.log("➡ Sending uploaded image to backend...");
      const response = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();
      console.log("✅ Backend response (upload):", data);

      if (response.ok) {
        setEmotion(data.emotion || "Unknown");
        setTracks(data.tracks || []);
      } else {
        setError(data.error || "Error processing image.");
        setEmotion("-");
        setTracks([]);
      }
    } catch (err) {
      console.error("❌ Error sending uploaded image:", err);
      setError("Network or server error.");
      setEmotion("-");
      setTracks([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header>
        <h1>🎵 EmoTune Project</h1>
      </header>

      <main className="main-container">
        {/* LEFT SIDE */}
        <div className="left-panel">
          {/* Webcam Section */}
          <section className="camera-section">
            <h2>Live Camera Preview</h2>
            <video ref={videoRef} autoPlay playsInline muted width="400" height="300" />
            <div className="button-group">
              <button onClick={startCamera} disabled={loading}>Start Camera</button>
              <button onClick={captureEmotion} disabled={loading}>Capture Emotion</button>
              <button onClick={stopCamera} disabled={loading}>Stop Camera</button>
            </div>
            <canvas ref={canvasRef} style={{ display: "none" }} />
          </section>

          {/* Upload Section */}
          <section className="upload-section">
            <h2>Upload Image</h2>
            <input id="uploadInput" type="file" accept="image/*" onChange={handleImageUpload} disabled={loading} />
            {uploadedImage && (
              <div className="upload-preview">
                <img src={uploadedImage} alt="Uploaded Preview" />
              </div>
            )}
            <button onClick={submitUploadedImage} disabled={loading}>Submit Uploaded Image</button>
          </section>
        </div>

        {/* RIGHT SIDE */}
        <div className="right-panel">
          {/* Results Section */}
          <section className="result-section">
            <h2>Detected Emotion</h2>
            <p className="emotion-result">{emotion}</p>
            <h2>Now Playing</h2>
            {tracks.length > 0 ? (
              <div className="track-list">
                {tracks.map((track, index) => (
                  <div key={index} className="track-card">
                    
                    <div className="track-info">
                      <a href={track.external_url} target="_blank" rel="noopener noreferrer">
                        {track.name}
                      </a>
                      <p>{track.artist}</p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p>No tracks available</p>
            )}
            {loading && <p>⏳ Processing...</p>}
            {error && <p style={{ color: "red" }}>❌ {error}</p>}
          </section>
        </div>
      </main>
    </div>
  );
}

export default App;
