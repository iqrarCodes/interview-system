import "../styles/Dashboard.css";
import { useEffect, useState } from "react";

export default function Dashboard() {
  const [user, setUser] = useState(null);
  const [field, setField] = useState("");

  useEffect(() => {
    const storedUser = localStorage.getItem("user");
    if (storedUser) {
      setUser(JSON.parse(storedUser));
    }

    const savedField = localStorage.getItem("field");
    if (savedField) {
      setField(savedField);
    }
  }, []);

  const saveField = async () => {
    if (!field) return alert("Please select a field");

    localStorage.setItem("field", field);

    try {
      await fetch("http://localhost:5000/api/save-field", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          user_id: user?.id,
          field: field
        })
      });

      alert("Field saved successfully!");
    } catch (err) {
      console.log(err);
      alert("Error saving field");
    }
  };

  return (
    <div className="dashboard-body">
      <div className="dashboard-header">
        <h1>AI Interview System</h1>
        <p>Welcome, {user?.name || "User"} 👋</p>
      </div>

      <div className="dashboard-grid">

        {/* 🎯 FIELD SELECTOR */}
        <div className="card">
          <h2>🎯 Select Field</h2>

          <select
            value={field}
            onChange={(e) => setField(e.target.value)}
          >
            <option value="">Select Field</option>
            <option value="web">Web Development</option>
            <option value="ai">AI / ML</option>
            <option value="data">Data Science</option>
            <option value="cyber">Cyber Security</option>
          </select>

          <button onClick={saveField}>
            Save Preference
          </button>
        </div>

        {/* 🎤 START INTERVIEW */}
        <div className="card highlight">
          <h2>🎤 Start Interview</h2>
          <p>Begin AI-powered interview session</p>

          <button
            onClick={() => window.location.href = "/interview"}
          >
            Start Now
          </button>
        </div>

        {/* 👤 PROFILE */}
        <div className="card">
          <h2>👤 Profile</h2>
          <p>Name: {user?.name}</p>
          <p>Email: {user?.email}</p>
        </div>

        {/* 📊 RESULTS */}
        <div className="card">
          <h2>📊 Results</h2>
          <button
            onClick={() => window.location.href = "/result"}
          >
            View Results
          </button>
        </div>

      </div>
    </div>
  );
}