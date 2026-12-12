// All communication with the backend lives in this one file.

const TOKEN_KEY = "token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (token) =>
  token ? localStorage.setItem(TOKEN_KEY, token) : localStorage.removeItem(TOKEN_KEY);

// App.jsx registers a function here that logs the user out.
let onUnauthorized = () => {};
export const setUnauthorizedHandler = (handler) => {
  onUnauthorized = handler;
};

// Turn the backend's error body into a readable sentence.
function readError(data) {
  if (!data || !data.detail) return "Something went wrong. Please try again.";
  if (typeof data.detail === "string") return data.detail;
  // FastAPI validation errors arrive as a list: [{ loc: [...], msg: "..." }]
  return data.detail
    .map((e) => `${e.loc.slice(1).join(".")}: ${e.msg}`)
    .join("; ");
}

async function request(path, { method = "GET", body, params } = {}) {
  const query = new URLSearchParams(
    Object.entries(params || {}).filter(([, value]) => value !== "" && value != null)
  ).toString();

  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (getToken()) headers.Authorization = `Bearer ${getToken()}`;

  const response = await fetch(`/api${path}${query ? `?${query}` : ""}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (response.status === 401 && getToken()) onUnauthorized(); // token expired
  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);
  if (!response.ok) throw new Error(readError(data));
  return data;
}

// ---- auth
export const register = (email, password) =>
  request("/auth/register", { method: "POST", body: { email, password } });
export const login = async (email, password) => {
  const data = await request("/auth/login", { method: "POST", body: { email, password } });
  setToken(data.access_token);
};
export const me = () => request("/auth/me");

// ---- events
export function searchEvents(filters = {}) {
  const hasFilter = Object.values(filters).some((value) => value !== "");
  return hasFilter
    ? request("/events/search", { params: filters })
    : request("/events");
}
export const createEvent = (event) => request("/events", { method: "POST", body: event });
export const updateEvent = (id, event) =>
  request(`/events/${id}`, { method: "PUT", body: event });
export const deleteEvent = (id) => request(`/events/${id}`, { method: "DELETE" });
export const addSeats = (id, seats) =>
  request(`/events/${id}/add-seats`, { method: "POST", body: { seats } });

// ---- bookings
export const bookEvent = (id, tickets) =>
  request(`/events/${id}/book`, { method: "POST", body: { tickets } });
export const myBookings = () => request("/bookings/me");
export const cancelBooking = (id) => request(`/bookings/${id}/cancel`, { method: "POST" });
