import { useEffect, useState } from "react";
import "../styles/Result.css";

export default function Result() {
  const [result, setResult] = useState(null);

  useEffect(() => {
    const data = localStorage.getItem("result");
    if (data) {
      setResult(JSON.parse(data));
    }
  }, []);

  if (!result) {
    return <h2>Loading results...</h2>;
  }

  return (
    <div className="result-body">
      <div className="result-card">
        <h1>AI Interview Result</h1>
        
        <div className="score-box">
          <h2>{result.score}</h2>
          <p>Final Score</p>
        </div>

        <div className="breakdown">
          <div>🎤 Voice: {result.voice}</div>
          <div>😊 Emotion: {result.emotion}</div>
          <div>👁️ Eye Contact: {result.face}%</div>
          <div>🧠 Answer Quality: {result.answer}</div>
        </div>

        <div className="feedback">
          <h3>AI Feedback</h3>
          <p>{result.feedback}</p>
        </div>

        <button onClick={() => window.location.href = "/dashboard"}>
          Back to Dashboard
        </button>
      </div>
    </div>
  );
}