import axios from "axios";

const getBaseURL = () => {
  if (import.meta.env.VITE_API_BASE_URL) {
    return import.meta.env.VITE_API_BASE_URL;
  }
  if (typeof window !== "undefined" && window.location) {
    return `http://${window.location.hostname}:8000`;
  }
  return "http://localhost:8000";
};

const api = axios.create({
  baseURL: getBaseURL(),
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
});

// Request interceptor – log setiap request
api.interceptors.request.use(
  (config) => {
    console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => Promise.reject(error),
);

// Response interceptor – tangkap error global
api.interceptors.response.use(
  (res) => res,
  (error) => {
    const msg =
      error.response?.data?.detail || error.message || "Terjadi kesalahan";
    console.error(`[API Error] ${error.response?.status} – ${msg}`);
    return Promise.reject({ status: error.response?.status, message: msg });
  },
);

export default api;
