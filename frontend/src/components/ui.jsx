// Small building blocks shared by several screens.

export const inputClass =
  "w-full rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm shadow-sm " +
  "outline-none transition focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100";

export const primaryButton =
  "rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-4 py-2.5 text-sm " +
  "font-semibold text-white shadow-md shadow-indigo-200 transition hover:brightness-110 " +
  "disabled:cursor-not-allowed disabled:opacity-50 disabled:shadow-none";

export const secondaryButton =
  "rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold " +
  "text-slate-700 shadow-sm transition hover:bg-slate-50 disabled:opacity-50";

export function Field({ label, children }) {
  return (
    <label className="block">
      <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-500">
        {label}
      </span>
      {children}
    </label>
  );
}

export function ErrorText({ children }) {
  if (!children) return null;
  return (
    <p className="rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700">
      {children}
    </p>
  );
}

export function Modal({ title, onClose, children }) {
  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-slate-900/50 p-4 backdrop-blur-sm sm:items-center"
      onClick={onClose}
    >
      <div
        className="max-h-[90vh] w-full max-w-md overflow-y-auto rounded-3xl bg-white p-6 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-5 flex items-start justify-between gap-4">
          <h2 className="text-xl font-bold text-slate-900">{title}</h2>
          <button
            onClick={onClose}
            aria-label="Close"
            className="rounded-full p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            ✕
          </button>
        </div>
        {children}
      </div>
    </div>
  );
}

export const CATEGORIES = ["concert", "conference", "sports", "theatre"];

const BADGE_COLORS = {
  concert: "bg-violet-100 text-violet-700",
  conference: "bg-sky-100 text-sky-700",
  sports: "bg-emerald-100 text-emerald-700",
  theatre: "bg-rose-100 text-rose-700",
};

export function CategoryBadge({ category }) {
  const color = BADGE_COLORS[category.toLowerCase()] || "bg-slate-100 text-slate-700";
  return (
    <span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${color}`}>
      {category}
    </span>
  );
}
