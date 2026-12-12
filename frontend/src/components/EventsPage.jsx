import { useCallback, useEffect, useState } from "react";
import * as api from "../api.js";
import BookDialog from "./BookDialog.jsx";
import EventCard from "./EventCard.jsx";
import { CATEGORIES, ErrorText, Field, inputClass, primaryButton, secondaryButton } from "./ui.jsx";

const NO_FILTERS = {
  name: "",
  venue: "",
  category: "",
  date_from: "",
  date_to: "",
  min_price: "",
  max_price: "",
};

export default function EventsPage({ notify }) {
  const [draft, setDraft] = useState(NO_FILTERS); // what is typed in the form
  const [applied, setApplied] = useState(NO_FILTERS); // what was last searched
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [booking, setBooking] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setEvents(await api.searchEvents(applied));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [applied]);

  useEffect(() => {
    load();
  }, [load]);

  const set = (key) => (e) => setDraft({ ...draft, [key]: e.target.value });

  function search(e) {
    e.preventDefault();
    setApplied(draft);
  }

  function reset() {
    setDraft(NO_FILTERS);
    setApplied(NO_FILTERS);
  }

  function booked(tickets) {
    setBooking(null);
    notify(`Booked ${tickets} ticket${tickets > 1 ? "s" : ""}! See My Bookings.`);
    load(); // seat counts changed
  }

  return (
    <div>
      <section className="mb-8 rounded-3xl bg-gradient-to-br from-indigo-600 via-violet-600 to-fuchsia-600 p-8 text-white shadow-xl shadow-indigo-200 sm:p-10">
        <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">
          Find your next live experience
        </h1>
        <p className="mt-2 max-w-xl text-indigo-100">
          Browse upcoming events, filter by what you like, and book in seconds.
        </p>
      </section>

      <form
        onSubmit={search}
        className="mb-8 grid gap-4 rounded-3xl border border-slate-100 bg-white p-5 shadow-sm sm:grid-cols-2 lg:grid-cols-4"
      >
        <Field label="Name">
          <input className={inputClass} value={draft.name} onChange={set("name")} placeholder="e.g. Concert" />
        </Field>
        <Field label="Venue">
          <input className={inputClass} value={draft.venue} onChange={set("venue")} placeholder="e.g. City Hall" />
        </Field>
        <Field label="Category">
          <select className={inputClass} value={draft.category} onChange={set("category")}>
            <option value="">All categories</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c} className="capitalize">
                {c}
              </option>
            ))}
          </select>
        </Field>
        <div className="grid grid-cols-2 gap-3">
          <Field label="Min ₹">
            <input type="number" min="0" className={inputClass} value={draft.min_price} onChange={set("min_price")} />
          </Field>
          <Field label="Max ₹">
            <input type="number" min="0" className={inputClass} value={draft.max_price} onChange={set("max_price")} />
          </Field>
        </div>
        <Field label="From date">
          <input type="date" className={inputClass} value={draft.date_from} onChange={set("date_from")} />
        </Field>
        <Field label="To date">
          <input type="date" className={inputClass} value={draft.date_to} onChange={set("date_to")} />
        </Field>
        <div className="flex items-end gap-3 sm:col-span-2">
          <button className={`${primaryButton} flex-1`}>Search</button>
          <button type="button" onClick={reset} className={`${secondaryButton} flex-1`}>
            Reset
          </button>
        </div>
      </form>

      <ErrorText>{error}</ErrorText>

      {loading ? (
        <p className="py-16 text-center text-slate-400">Loading events…</p>
      ) : events.length === 0 ? (
        <div className="rounded-3xl border border-dashed border-slate-300 py-16 text-center">
          <p className="text-4xl">🔍</p>
          <p className="mt-3 font-semibold text-slate-700">No upcoming events found</p>
          <p className="text-sm text-slate-400">Try changing or resetting your filters.</p>
        </div>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((event) => (
            <EventCard key={event.id} event={event} onBook={setBooking} />
          ))}
        </div>
      )}

      {booking && (
        <BookDialog event={booking} onClose={() => setBooking(null)} onBooked={booked} />
      )}
    </div>
  );
}
