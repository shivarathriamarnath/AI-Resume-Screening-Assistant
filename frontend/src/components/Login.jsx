import { useState } from "react";

export default function Login({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleLogin = () => {
    if (email === "demo" && password === "demo123") {
      onLogin();
    } else {
      alert("Invalid Email or Password");
    }
  };

  return (
    <div className="login-page">
      <div className="login-card">

        <h1>AI Resume Screening Assistant</h1>
        <p>Please login to continue</p>

        <input
          type="text"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button onClick={handleLogin}>
          Login
        </button>

{/*
        <div className="login-info">
          Demo Login<br/>
          Email: <b>demo</b><br/>
          Password: <b>demo123</b>
        </div>
*/}
      </div>
    </div>
  );
}