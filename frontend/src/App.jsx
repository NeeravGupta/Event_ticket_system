import { useEffect, useState } from "react";
import * as api from "./api.js";
import AdminPage from "./components/AdminPage.jsx";
import AuthPage from "./components/AuthPage.jsx";
import BookingsPage from "./components/BookingsPage.jsx";
import EventsPage from "./components/EventsPage.jsx";
import Navbar from "./components/Navbar.jsx";

export default function App() {
  const [user, setUser] = useState(null); // null means logged out
  const [checking, setChecking] = useState(Boolean(api.getToken()));
  const [page, setPage] = useState("events"); // "events" | "bookings" | "admin"
  const [toast, setToast] = useState(null);

  function notify(message, type = "success") {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3500);
  }

  function logout() {
    api.setToken(null);
    setUser(null);
    setPage("events");
  }

  // On first load, if a token is saved, find out who it belongs to.
  useEffect(() => {
    api.setUnauthorizedHandler(logout); // expired token -> back to login
    if (!api.getToken()) return;
    api
      .me()
      .then(setUser)
      .catch(() => api.setToken(null))
      .finally(() => setChecking(false));
  }, []);

  if (checking) {
    return <p className="py-32 text-center text-slate-400">Loading…</p>;
  }
  if (!user) {
    return <AuthPage onLoggedIn={setUser} />;
  }

  return (
    <>
      <Navbar user={user} page={page} setPage={setPage} onLogout={logout} />
      <main className="mx-auto max-w-6xl px-4 py-8">
        {page === "events" && <EventsPage notify={notify} />}
        {page === "bookings" && <BookingsPage notify={notify} />}
        {page === "admin" && user.role === "admin" && <AdminPage notify={notify} />}
      </main>

      {toast && (
        <div
          role="status"
          className={`fixed bottom-6 left-1/2 z-[60] -translate-x-1/2 rounded-2xl px-5 py-3 text-sm font-semibold text-white shadow-2xl ${
            toast.type === "error" ? "bg-rose-600" : "bg-slate-900"
          }`}
        >
          {toast.message}
        </div>
      )}
    </>
  );
}
