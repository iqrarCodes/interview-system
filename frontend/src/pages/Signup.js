import { useState } from "react";
import API from "../services/api";
import { validateEmail, validatePassword } from "../utils/validation";
import "../styles/Signup.css";
import { useNavigate } from "react-router-dom";   // ← Added this

export default function Signup() {
  const [data, setData] = useState({});
  const [msg, setMsg] = useState("");
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();   // ← Added this

  const handleChange = (e) => {
    setData({ ...data, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!data.name || !data.email || !data.password) {
      return setMsg("All fields are required");
    }
    if (!validateEmail(data.email)) {
      return setMsg("Invalid email format");
    }
    if (!validatePassword(data.password)) {
      return setMsg("Password must be at least 6 characters");
    }

    setLoading(true);
    setMsg("");

    try {
      const res = await API.post("/signup", data);
      
      setMsg(res.data.message || "Account created successfully!");
      
      // ✅ Auto redirect to login after 1.5 seconds
      setTimeout(() => {
        navigate("/login");
      }, 1500);

    } catch (err) {
      setMsg(err.response?.data?.message || "Error creating account. Try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="signup-body">
      <div className="signup-box">
        <h2>Create Account</h2>
        <form onSubmit={handleSubmit}>
          <input 
            name="name" 
            placeholder="Full Name" 
            onChange={handleChange} 
            required 
          />
          <input 
            name="email" 
            type="email"
            placeholder="Email Address" 
            onChange={handleChange} 
            required 
          />
          <input 
            name="password" 
            type="password" 
            placeholder="Password (min 6 chars)" 
            onChange={handleChange} 
            required 
          />
          <button type="submit" disabled={loading}>
            {loading ? "Creating Account..." : "Sign Up"}
          </button>
        </form>
        <p style={{ color: msg.includes("success") ? "green" : "red" }}>
          {msg}
        </p>

        <p style={{ marginTop: "15px" }}>
          Already have an account?{" "}
          <span 
            onClick={() => navigate("/login")} 
            style={{ color: "#667eea", cursor: "pointer", fontWeight: "bold" }}
          >
            Login here
          </span>
        </p>
      </div>
    </div>
  );
}