import { useState } from "react";
import * as api from "../api.js";
import { toLocalInput } from "../format.js";
import { CATEGORIES, ErrorText, Field, Modal, inputClass, primaryButton, secondaryButton } from "./ui.jsx";

// Used for both "Add event" (event is null) and "Edit event".
export default function EventForm({ event, onClose, onSaved }) {
  const editing = Boolean(event);
  const [form, setForm] = useState({
    event_code: event?.event_code ?? "",
    name: event?.name ?? "",
    venue: event?.venue ?? "",
    category: event?.category ?? CATEGORIES[0],
    starts_at: event ? toLocalInput(event.starts_at) : "",
    ticket_price: event?.ticket_price ?? "",
    seats_available: "",
  });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    const payload = {
      event_code: form.event_code,
      name: form.name,
      venue: form.venue,
      category: form.category,
      starts_at: new Date(form.starts_at).toISOString(), // includes the time zone
      ticket_price: Number(form.ticket_price),
    };
    try {
      if (editing) await api.updateEvent(event.id, payload);
      else await api.createEvent({ ...payload, seats_available: Number(form.seats_available) });
      onSaved(editing ? "Event updated." : "Event created.");
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <Modal title={editing ? "Edit event" : "Add event"} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        <Field label="Event code">
          <input required className={inputClass} value={form.event_code} onChange={set("event_code")} placeholder="CON-001" />
        </Field>
        <Field label="Name">
          <input required className={inputClass} value={form.name} onChange={set("name")} />
        </Field>
        <Field label="Venue">
          <input required className={inputClass} value={form.venue} onChange={set("venue")} />
        </Field>
        <div className="grid grid-cols-2 gap-3">
          <Field label="Category">
            <select className={inputClass} value={form.category} onChange={set("category")}>
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Price (₹)">
            <input required type="number" min="0" className={inputClass} value={form.ticket_price} onChange={set("ticket_price")} />
          </Field>
        </div>
        <Field label="Date and time">
          <input required type="datetime-local" className={inputClass} value={form.starts_at} onChange={set("starts_at")} />
        </Field>
        {editing ? (
          <p className="rounded-xl bg-slate-50 p-3 text-xs text-slate-500">
            Seats are changed with the “Add seats” button, so a booking made while you edit
            can never be overwritten.
          </p>
        ) : (
          <Field label="Seats available">
            <input required type="number" min="0" className={inputClass} value={form.seats_available} onChange={set("seats_available")} />
          </Field>
        )}

        <ErrorText>{error}</ErrorText>
        <div className="flex gap-3">
          <button type="button" onClick={onClose} className={`${secondaryButton} flex-1`}>
            Cancel
          </button>
          <button disabled={busy} className={`${primaryButton} flex-1`}>
            {busy ? "Saving…" : "Save"}
          </button>
        </div>
      </form>
    </Modal>
  );
}
