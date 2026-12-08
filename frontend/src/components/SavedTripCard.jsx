import { Link } from "react-router-dom";
import { Calendar, Copy, Eye, MapPin, Trash2, Users } from "lucide-react";
import { formatCurrency, formatDate, formatDateTime } from "../utils/formatters";

export default function SavedTripCard({
  trip,
  onDuplicate,
  onRequestDelete,
  duplicatingId = null,
}) {
  if (!trip) return null;

  return (
    <div className="card-surface flex flex-col justify-between p-5 transition hover:shadow-md">
      <div>
        <div className="flex items-start justify-between gap-2">
          <span className="rounded-full bg-tealbrand-50 px-2.5 py-0.5 text-[11px] font-semibold uppercase text-tealbrand-700">
            {trip.status || "active"}
          </span>
          <span className="text-[11px] text-slate-400">
            Updated {formatDateTime(trip.updated_at)}
          </span>
        </div>

        <Link
          to={`/trips/${trip.trip_id}`}
          className="mt-2.5 block text-lg font-bold text-navy-900 hover:text-tealbrand-600"
        >
          {trip.title}
        </Link>

        <div className="mt-2 space-y-1.5 text-xs text-slate-600">
          <p className="flex items-center gap-1.5">
            <MapPin className="h-3.5 w-3.5 text-tealbrand-600" />
            {trip.starting_location} → {trip.destination_city}
          </p>
          <p className="flex items-center gap-1.5">
            <Calendar className="h-3.5 w-3.5 text-tealbrand-600" />
            {formatDate(trip.start_date)} – {formatDate(trip.end_date)} ({trip.duration_days} days)
          </p>
          <p className="flex items-center gap-1.5">
            <Users className="h-3.5 w-3.5 text-tealbrand-600" />
            {trip.travelers_count} traveler(s) • Budget:{" "}
            <strong className="text-navy-900">
              {formatCurrency(trip.budget_total, trip.currency)}
            </strong>
          </p>
        </div>

        <p className="mt-3 text-[11px] text-slate-400">
          Created: {formatDateTime(trip.created_at)}
        </p>
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-slate-100 pt-3">
        <Link to={`/trips/${trip.trip_id}`} className="btn-primary flex-1 py-2 text-xs">
          <Eye className="h-3.5 w-3.5" />
          View Plan
        </Link>
        <button
          type="button"
          onClick={() => onDuplicate(trip)}
          disabled={duplicatingId === trip.trip_id}
          className="btn-outline py-2 text-xs"
          title="Duplicate trip"
        >
          <Copy className="h-3.5 w-3.5" />
          {duplicatingId === trip.trip_id ? "Copying..." : "Duplicate"}
        </button>
        <button
          type="button"
          onClick={() => onRequestDelete(trip)}
          className="inline-flex items-center justify-center rounded-xl border border-red-200 bg-white p-2 text-red-600 transition hover:bg-red-50"
          title="Delete trip"
          aria-label={`Delete ${trip.title}`}
        >
          <Trash2 className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}
