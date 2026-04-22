import axios from "axios";

const API = axios.create({
  baseURL: "http://localhost:5000/api",
  timeout: 60000,
});

export const analyzeInterview = (data) => API.post("/analyze", data);

export default API;