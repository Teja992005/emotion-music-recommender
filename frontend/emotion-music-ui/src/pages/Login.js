import React, { useState, useEffect } from "react";
import { signInWithEmailAndPassword, sendPasswordResetEmail } from "firebase/auth";
import { auth } from "../firebase";
import { useNavigate, Link } from "react-router-dom";
import { useAuthState } from "react-firebase-hooks/auth";

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [showReset, setShowReset] = useState(false);
  const [resetEmail, setResetEmail] = useState("");
  const [resetMessage, setResetMessage] = useState("");

  const navigate = useNavigate();
  const [user] = useAuthState(auth);

  useEffect(() => {
    if (user) navigate("/"); // Redirect if already logged in
  }, [user, navigate]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await signInWithEmailAndPassword(auth, email, password);
      alert("✅ Logged in successfully!");
      navigate("/");
    } catch (err) {
      setError(err.message);
    }
  };

  const handlePasswordReset = async () => {
    setResetMessage("");
    try {
      await sendPasswordResetEmail(auth, resetEmail);
      setResetMessage("✅ Reset email sent! Check your inbox.");
    } catch (err) {
      setResetMessage(`❌ ${err.message}`);
    }
  };

  return (
    <div className="auth-container">
      <h2>Login</h2>
      <form onSubmit={handleLogin}>
        <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
        <button className="auth-btn" type="submit">Login</button>
        {error && <p className="auth-error">{error}</p>}
      </form>

      <div style={{ marginTop: "12px" }}>
        <Link to="/signup" className="auth-link">
          Don't have an account? Sign Up
        </Link>
        <button
          type="button"
          className="auth-link"
          onClick={() => setShowReset(true)}
          style={{ display: "block", marginTop: "10px", background: "none", border: "none", padding: "0", cursor: "pointer", color: "#00ffc6" }}
        >
          Forgot Password?
        </button>
      </div>

      {showReset && (
  <div className={`reset-modal ${showReset ? "show" : ""}`}>
    <div className="reset-content">
      <h3>Reset Password</h3>
      <input
        type="email"
        placeholder="Enter your email"
        value={resetEmail}
        onChange={(e) => setResetEmail(e.target.value)}
      />
      <button onClick={handlePasswordReset}>Send Reset Email</button>
      {resetMessage && <p className={`reset-message ${resetMessage.startsWith("✅") ? "success" : "error"}`}>{resetMessage}</p>}
      <button className="close-btn" onClick={() => setShowReset(false)}>Close</button>
    </div>
  </div>
)}
    </div>
  );
}

export default Login;
