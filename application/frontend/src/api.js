const API_BASE = "/api";

export function getStoredAuth() {
  try {
    const raw = localStorage.getItem("sbsm_auth");
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function setStoredAuth(data) {
  if (data) {
    localStorage.setItem("sbsm_auth", JSON.stringify(data));
  } else {
    localStorage.removeItem("sbsm_auth");
  }
}

export async function apiRequest(path, options = {}) {
  const auth = getStoredAuth();
  const headers = { ...(options.headers || {}) };
  if (auth?.access_token) {
    headers["Authorization"] = `Bearer ${auth.access_token}`;
  }
  if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}
