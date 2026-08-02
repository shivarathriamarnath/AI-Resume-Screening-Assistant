import Login from "./components/Login";
import { useState } from "react";

import ResultCard from "./components/ResultCard.jsx";
import { downloadReportPdf } from "./utils/pdfReport.js";


export default function App() {
  const [loggedIn, setLoggedIn] = useState(false);
  const [showSplash, setShowSplash] = useState(false);
  const [jobDescription, setJobDescription] = useState("");
  const [resumeText, setResumeText] = useState("");
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [results, setResults] = useState(null);



  const handleFileChange = (e) => {
    setFiles(Array.from(e.target.files));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setResults(null);

    if (!jobDescription.trim()) {
      setError("Please enter a job description.");
      return;
    }

    if (!resumeText.trim() && files.length === 0) {
      setError("Please upload at least one resume or paste resume text.");
      return;
    }

    const formData = new FormData();
    formData.append("job_description", jobDescription);
    formData.append("resume_text", resumeText);
    files.forEach((f) => formData.append("files", f));

    setLoading(true);

    try {
      const res = await fetch("/api/screen", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const errBody = await res.json().catch(() => ({}));
        throw new Error(errBody.detail || `Request failed (${res.status})`);
      }

      const data = await res.json();
      setResults(data.results);
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  };

    if (!loggedIn) {
      return (
        <Login
          onLogin={() => {
            setLoggedIn(true);
            setShowSplash(true);

            setTimeout(() => {
              setShowSplash(false);
            }, 3000);
          }}
        />
      );
    }


  if (showSplash) {
    return (
      <div className="splash-screen">
        <div className="splash-title">
          <h5>Welcome to</h5>

          <h2>AI RESUME SCREENING ASSISTANT</h2>

          <h6>AI Full Stack Assessment</h6>
        </div>
      </div>
    );
  }


  return (
    <div className="app">
      <header className="header">
        <h1>AI Resume Screening Assistant</h1>
        <p>Smart AI-Powered Resume Analysis</p>
        
      </header>

      <form className="form" onSubmit={handleSubmit}>
        <label className="label">Job Description</label>

        <textarea
          className="textarea"
          rows={6}
          placeholder="Enter the job description here..."
          value={jobDescription}
          onChange={(e) => setJobDescription(e.target.value)}
        />

        <label className="label">Upload Resume</label>

        <input
          className="file-input"
          type="file"
          accept=".pdf,.docx"
          multiple
          onChange={handleFileChange}
        />

        {files.length > 0 && (
          <p className="hint">
            {files.length} file(s) selected 
          </p>
        )}

        <div className="or-divider">OR</div>

        <textarea
          className="textarea"
          rows={6}
          placeholder="...Enter resume text manually"
          value={resumeText}
          onChange={(e) => setResumeText(e.target.value)}
        />

        {error && <div className="error">{error}</div>}

        <button className="submit-btn" type="submit" disabled={loading}>
          {loading ? (
            <>
              <span className="loader"></span>
              Analyzing...
            </>
          ) : (
            "Analyze Resume"
          )}
        </button>
      </form>

      {results && (
        <div className="results">
          <div className="results-header">
            <h2>
              Results{" "}
              {results.length > 1 &&
                `(${results.length} candidates, best match first)`}
            </h2>

            <button
              className="download-btn"
              onClick={() => downloadReportPdf(results)}
            >
              📄 Download Report (PDF)
            </button>
          </div>

          {results.map((r, idx) => (
            <ResultCard
              key={idx}
              filename={r.filename}
              data={r.result}
            />
          ))}
        </div>
      )}

<div className="logout-container">
  <button
    className="logout-btn"
    onClick={() => {
      setLoggedIn(false);
      setResults(null);
      setJobDescription("");
      setResumeText("");
      setFiles([]);
      setError("");
    }}
  >
    Logout
  </button>
</div>

    </div>
  );
}