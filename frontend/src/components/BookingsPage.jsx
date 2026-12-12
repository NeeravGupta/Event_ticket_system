import { useCallback, useEffect, useState } from "react";
import * as api from "../api.js";
import { formatDateTime, formatPrice } from "../format.js";
import { ErrorText } from "./ui.jsx";

export default function BookingsPage({ notify }) {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      setBookings(await api.myBookings());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function cancel(booking) {
    if (!window.confirm(`Cancel your booking for ${booking.event_name}?`)) return;
    try {
      await api.cancelBooking(booking.id);
      notify("Booking cancelled. Your tickets were released.");
    } catch (err) {
      notify(err.message, "error");
    }
    load();
  }

  return (
    <div>
      <h1 className="mb-6 text-3xl font-extrabold tracking-tight">My Bookings</h1>
      <ErrorText>{error}</ErrorText>

      {loading ? (
        <p className="py-16 text-center text-slate-400">Loading your bookings…</p>
      ) : bookings.length === 0 ? (
        <div className="rounded-3xl border border-dashed border-slate-300 py-16 text-center">
          <p className="text-4xl">🎫</p>
          <p className="mt-3 font-semibold text-slate-700">You have no bookings yet</p>
          <p className="text-sm text-slate-400">Head to Events and book your first tickets.</p>
        </div>
      ) : (
        <ul className="space-y-4">
          {bookings.map((b) => (
            <li
              key={b.id}
              className="flex flex-col gap-4 rounded-3xl border border-slate-100 bg-white p-5 shadow-sm sm:flex-row sm:items-center sm:justify-between"
            >
              <div>
                <div className="flex items-center gap-3">
                  <h3 className="text-lg font-bold">{b.event_name}</h3>
                  <span
                    className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${
                      b.status === "confirmed"
                        ? "bg-emerald-100 text-emerald-700"
                        : "bg-slate-100 text-slate-500"
                    }`}
                  >
                    {b.status}
                  </span>
                </div>
                <p className="mt-1 text-sm text-slate-500">
                  🗓️ {formatDateTime(b.event_starts_at)} · {b.tickets} ticket
                  {b.tickets > 1 ? "s" : ""} · <strong>{formatPrice(b.total_price)}</strong>
                </p>
                <p className="text-xs text-slate-400">Booked on {formatDateTime(b.booked_at)}</p>
              </div>

              {b.can_cancel && (
                <button
                  onClick={() => cancel(b)}
                  className="rounded-xl border border-rose-200 px-4 py-2 text-sm font-semibold text-rose-600 transition hover:bg-rose-50"
                >
                  Cancel booking
                </button>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
