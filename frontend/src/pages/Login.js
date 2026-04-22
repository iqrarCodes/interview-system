import { useState } from "react";
import API from "../services/api";
import { validateEmail } from "../utils/validation";
import "../styles/Login.css";

export default function Login() {
  const [data, setData] = useState({});
  const [msg, setMsg] = useState("");

  const handleChange = (e) => {
    setData({ ...data, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    // 🔴 Frontend Validation
    if (!data.email || !data.password) {
      return setMsg("All fields are required");
    }

    if (!validateEmail(data.email)) {
      return setMsg("Invalid email format");
    }

    if (data.password.length < 6) {
      return setMsg("Password too short");
    }

    try {
      const res = await API.post("/login", data);

      setMsg(res.data.message);

      // 💡 Save user session (simple version)
      localStorage.setItem("user", JSON.stringify(res.data.user));

      // 👉 Redirect to dashboard
      window.location.href = "/dashboard";

    } catch (err) {
      setMsg(err.response?.data?.message || "Login failed");
    }
  };

  return (
    <div className="login-body">
      <div className="login-box">
        <h2>Welcome Back</h2>

        <form onSubmit={handleSubmit}>
          <input
            name="email"
            placeholder="Email"
            onChange={handleChange}
          />

          <input
            name="password"
            type="password"
            placeholder="Password"
            onChange={handleChange}
          />

          <button>Login</button>
        </form>

        <p>{msg}</p>
      </div>
    </div>
  );
}