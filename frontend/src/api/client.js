import axios from "axios";

const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({ baseURL: BASE });

export async function searchQuery(query, topK = 5) {
  const { data } = await api.post("/search", { query, top_k: topK });
  return data;
}

export async function fetchStats() {
  const { data } = await api.get("/stats");
  return data;
}
