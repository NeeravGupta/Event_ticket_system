import { useState } from "react";
import * as api from "../api.js";
import { formatDateTime, formatPrice } from "../format.js";
import { ErrorText, Modal, primaryButton, secondaryButton } from "./ui.jsx";

export default function BookDialog({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const change = (amount) =>
    setTickets((n) => Math.min(event.seats_available, Math.max(1, n + amount)));

  async function confirm() {
    setBusy(true);
    setError("");
    try {
      await api.bookEvent(event.id, tickets);
      onBooked(tickets);
    } catch (err) {
      setError(err.message); // e.g. "Only 3 seats available"
      setBusy(false);
    }
  }

  return (
    <Modal title={`Book: ${event.name}`} onClose={onClose}>
      <p className="text-sm text-slate-500">
        {event.venue} · {formatDateTime(event.starts_at)}
      </p>

      <div className="my-6 flex items-center justify-between rounded-2xl bg-slate-50 p-4">
        <span className="text-sm font-semibold text-slate-600">Tickets</span>
        <div className="flex items-center gap-4">
          <button
            onClick={() => change(-1)}
            disabled={tickets <= 1}
            aria-label="Fewer tickets"
            className="h-9 w-9 rounded-full border border-slate-200 bg-white text-lg font-bold shadow-sm hover:bg-slate-100 disabled:opacity-40"
          >
            −
          </button>
          <span className="w-6 text-center text-xl font-extrabold">{tickets}</span>
          <button
            onClick={() => change(1)}
            disabled={tickets >= event.seats_available}
            aria-label="More tickets"
            className="h-9 w-9 rounded-full border border-slate-200 bg-white text-lg font-bold shadow-sm hover:bg-slate-100 disabled:opacity-40"
          >
            +
          </button>
        </div>
      </div>

      <div className="mb-5 flex items-end justify-between">
        <span className="text-sm text-slate-500">
          {tickets} × {formatPrice(event.ticket_price)}
        </span>
        <span className="text-2xl font-extrabold text-slate-900">
          {formatPrice(tickets * event.ticket_price)}
        </span>
      </div>

      <div className="space-y-3">
        <ErrorText>{error}</ErrorText>
        <div className="flex gap-3">
          <button onClick={onClose} className={`${secondaryButton} flex-1`}>
            Cancel
          </button>
          <button onClick={confirm} disabled={busy} className={`${primaryButton} flex-1`}>
            {busy ? "Booking…" : "Confirm booking"}
          </button>
        </div>
      </div>
    </Modal>
  );
}
