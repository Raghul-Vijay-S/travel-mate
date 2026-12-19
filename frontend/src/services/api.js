const API_BASE = '/api';

export function getAuthToken() {
  return localStorage.getItem('tm_token') || '';
}

export function setAuthSession(token, user) {
  if (token) {
    localStorage.setItem('tm_token', token);
    localStorage.setItem('tm_user', JSON.stringify(user));
  } else {
    localStorage.removeItem('tm_token');
    localStorage.removeItem('tm_user');
  }
}

export function getStoredUser() {
  try {
    return JSON.parse(localStorage.getItem('tm_user') || 'null');
  } catch {
    return null;
  }
}

async function request(path, options = {}) {
  const token = getAuthToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      msg = err.detail || msg;
    } catch {
      /* ignore */
    }
    throw new Error(msg);
  }
  return res.json();
}

export const api = {
  health: () => request('/health'),
  register: (payload) => request('/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (payload) => request('/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  getDestinations: (params = {}) => {
    const q = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') q.append(k, v);
    });
    const qs = q.toString();
    return request(`/destinations${qs ? `?${qs}` : ''}`);
  },
  getDestinationDetail: (name) => request(`/destinations/${encodeURIComponent(name)}`),
  sendChat: (payload) => request('/chat', { method: 'POST', body: JSON.stringify(payload) }),
  getChatHistory: (sessionId = 'default') =>
    request(`/chat/history?session_id=${encodeURIComponent(sessionId)}`),
  generatePlan: (payload) => request('/plan', { method: 'POST', body: JSON.stringify(payload) }),
  calculateBudget: (payload) => request('/budget', { method: 'POST', body: JSON.stringify(payload) }),
  getWeather: (city) => request(`/weather/${encodeURIComponent(city)}`),
  getMaps: (destination) => request(`/maps/${encodeURIComponent(destination)}`),
  listTrips: () => request('/trips'),
  saveTrip: (trip) => request('/trips', { method: 'POST', body: JSON.stringify({ trip }) }),
  updateTrip: (tripId, updates) =>
    request(`/trips/${tripId}`, { method: 'PUT', body: JSON.stringify(updates) }),
  deleteTrip: (tripId) => request(`/trips/${tripId}`, { method: 'DELETE' }),
};
