import { Calendar, ExternalLink, MapPin, Ticket } from "lucide-react";
import { formatCurrency, formatDate, safeText } from "../utils/formatters";

export default function EventCard({ event, currency = "INR" }) {
  if (!event || typeof event !== "object") return null;

  return (
    <div className="card-surface flex flex-col justify-between p-5">
      <div>
        <div className="flex items-center justify-between gap-2">
          <span className="inline-flex items-center gap-1 rounded-lg bg-tealbrand-50 px-2.5 py-1 text-[11px] font-semibold text-tealbrand-700">
            <Ticket className="h-3 w-3" />
            {safeText(event.category, "Event")}
          </span>
          <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-bold uppercase text-emerald-800">
            {event.is_verified ? "Verified" : "Scheduled"}
          </span>
        </div>

        <h4 className="mt-2.5 text-base font-bold text-navy-900">
          {safeText(event.name, "Local Event")}
        </h4>
        <div className="mt-2 space-y-1 text-xs text-slate-600">
          <p className="flex items-center gap-1.5">
            <Calendar className="h-3.5 w-3.5 text-tealbrand-600" />
            {formatDate(event.date)}
          </p>
          <p className="flex items-center gap-1.5">
            <MapPin className="h-3.5 w-3.5 text-tealbrand-600" />
            {safeText(event.venue, "Venue TBA")}
          </p>
        </div>
      </div>

      <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
        <span className="text-sm font-bold text-navy-900">
          {event.price
            ? formatCurrency(event.price, safeText(event.currency, currency))
            : "See official link"}
        </span>
        {event.official_link && (
          <a
            href={safeText(event.official_link)}
            target="_blank"
            rel="noreferrer"
            className="btn-outline py-1.5 text-xs"
          >
            Official Link
            <ExternalLink className="h-3.5 w-3.5" />
          </a>
        )}
      </div>
    </div>
  );
}
