import { formatDateTime, formatPrice, hasStarted } from "../format.js";
import { CategoryBadge, primaryButton } from "./ui.jsx";

export default function EventCard({ event, onBook }) {
  const started = hasStarted(event.starts_at);
  const soldOut = event.seats_available === 0;
  const lowStock = !soldOut && event.seats_available <= 10;

  let label = "Book tickets";
  if (started) label = "Event started";
  else if (soldOut) label = "Sold out";

  return (
    <article className="flex flex-col rounded-3xl border border-slate-100 bg-white p-5 shadow-sm transition hover:-translate-y-1 hover:shadow-xl hover:shadow-indigo-100">
      <div className="flex items-center justify-between">
        <CategoryBadge category={event.category} />
        <span className="text-lg font-extrabold text-slate-900">
          {formatPrice(event.ticket_price)}
        </span>
      </div>

      <h3 className="mt-4 text-xl font-bold leading-snug text-slate-900">{event.name}</h3>

      <ul className="mt-3 space-y-1.5 text-sm text-slate-500">
        <li>📍 {event.venue}</li>
        <li>🗓️ {formatDateTime(event.starts_at)}</li>
        <li className={soldOut ? "font-semibold text-rose-600" : lowStock ? "font-semibold text-amber-600" : ""}>
          💺 {soldOut ? "No seats left" : `${event.seats_available} seats left`}
        </li>
      </ul>

      <button
        onClick={() => onBook(event)}
        disabled={started || soldOut}
        className={`${primaryButton} mt-5 w-full`}
      >
        {label}
      </button>
    </article>
  );
}
