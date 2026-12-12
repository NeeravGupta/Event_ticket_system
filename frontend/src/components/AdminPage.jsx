import { useCallback, useEffect, useState } from "react";
import * as api from "../api.js";
import { formatDateTime, formatPrice } from "../format.js";
import EventForm from "./EventForm.jsx";
import { CategoryBadge, ErrorText, Field, Modal, inputClass, primaryButton, secondaryButton } from "./ui.jsx";

const smallButton =
  "rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-semibold transition hover:bg-slate-50";

export default function AdminPage({ notify }) {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [form, setForm] = useState(null); // null = closed, {} = add, event = edit
  const [seatsFor, setSeatsFor] = useState(null);

  const load = useCallback(async () => {
    try {
      setEvents(await api.searchEvents());
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  function saved(message) {
    setForm(null);
    setSeatsFor(null);
    notify(message);
    load();
  }

  async function remove(event) {
    if (!window.confirm(`Delete "${event.name}"? This cannot be undone.`)) return;
    try {
      await api.deleteEvent(event.id);
      notify("Event deleted.");
      load();
    } catch (err) {
      notify(err.message, "error"); // e.g. the event already has bookings
    }
  }

  return (
    <div>
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight">Manage events</h1>
          <p className="text-sm text-slate-500">Upcoming events only.</p>
        </div>
        <button onClick={() => setForm({})} className={primaryButton}>
          + Add event
        </button>
      </div>

      <ErrorText>{error}</ErrorText>

      {loading ? (
        <p className="py-16 text-center text-slate-400">Loading…</p>
      ) : events.length === 0 ? (
        <p className="rounded-3xl border border-dashed border-slate-300 py-16 text-center text-slate-400">
          No upcoming events yet. Add the first one.
        </p>
      ) : (
        <div className="overflow-x-auto rounded-3xl border border-slate-100 bg-white shadow-sm">
          <table className="w-full min-w-[720px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-5 py-3">Event</th>
                <th className="px-5 py-3">When</th>
                <th className="px-5 py-3">Price</th>
                <th className="px-5 py-3">Seats</th>
                <th className="px-5 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {events.map((event) => (
                <tr key={event.id}>
                  <td className="px-5 py-4">
                    <p className="font-bold text-slate-900">{event.name}</p>
                    <p className="text-xs text-slate-400">
                      {event.event_code} · {event.venue}
                    </p>
                    <div className="mt-1.5">
                      <CategoryBadge category={event.category} />
                    </div>
                  </td>
                  <td className="px-5 py-4 text-slate-600">{formatDateTime(event.starts_at)}</td>
                  <td className="px-5 py-4 font-semibold">{formatPrice(event.ticket_price)}</td>
                  <td className="px-5 py-4 font-semibold">{event.seats_available}</td>
                  <td className="px-5 py-4">
                    <div className="flex justify-end gap-2">
                      <button onClick={() => setSeatsFor(event)} className={`${smallButton} text-indigo-600`}>
                        Add seats
                      </button>
                      <button onClick={() => setForm(event)} className={`${smallButton} text-slate-700`}>
                        Edit
                      </button>
                      <button onClick={() => remove(event)} className={`${smallButton} text-rose-600`}>
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {form && (
        <EventForm event={form.id ? form : null} onClose={() => setForm(null)} onSaved={saved} />
      )}
      {seatsFor && (
        <AddSeatsDialog event={seatsFor} onClose={() => setSeatsFor(null)} onSaved={saved} />
      )}
    </div>
  );
}

function AddSeatsDialog({ event, onClose, onSaved }) {
  const [seats, setSeats] = useState("");
  const [error, setError] = useState("");

  async function submit(e) {
    e.preventDefault();
    setError("");
    try {
      await api.addSeats(event.id, Number(seats));
      onSaved(`Added ${seats} seats.`);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <Modal title={`Add seats: ${event.name}`} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        <p className="text-sm text-slate-500">Currently {event.seats_available} seats available.</p>
        <Field label="Seats to add">
          <input required type="number" min="1" step="1" className={inputClass} value={seats} onChange={(e) => setSeats(e.target.value)} />
        </Field>
        <ErrorText>{error}</ErrorText>
        <div className="flex gap-3">
          <button type="button" onClick={onClose} className={`${secondaryButton} flex-1`}>
            Cancel
          </button>
          <button className={`${primaryButton} flex-1`}>Add seats</button>
        </div>
      </form>
    </Modal>
  );
}
