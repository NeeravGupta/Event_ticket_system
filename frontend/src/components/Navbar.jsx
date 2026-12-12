const linkClass = (active) =>
  `rounded-lg px-3 py-2 text-sm font-semibold transition ${
    active ? "bg-indigo-50 text-indigo-700" : "text-slate-600 hover:text-slate-900"
  }`;

export default function Navbar({ user, page, setPage, onLogout }) {
  return (
    <header className="sticky top-0 z-40 border-b border-slate-200/70 bg-white/80 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-3">
        <button
          onClick={() => setPage("events")}
          className="bg-gradient-to-r from-indigo-600 to-violet-600 bg-clip-text text-2xl font-extrabold tracking-tight text-transparent"
        >
          🎟️ Evently
        </button>

        <nav className="flex items-center gap-1">
          <button className={linkClass(page === "events")} onClick={() => setPage("events")}>
            Events
          </button>
          <button className={linkClass(page === "bookings")} onClick={() => setPage("bookings")}>
            My Bookings
          </button>
          {user.role === "admin" && (
            <button className={linkClass(page === "admin")} onClick={() => setPage("admin")}>
              Admin
            </button>
          )}
        </nav>

        <div className="flex items-center gap-3">
          <span className="hidden text-sm text-slate-500 sm:block">{user.email}</span>
          <button
            onClick={onLogout}
            className="rounded-lg border border-slate-200 px-3 py-1.5 text-sm font-semibold text-slate-600 hover:bg-slate-50"
          >
            Log out
          </button>
        </div>
      </div>
    </header>
  );
}
