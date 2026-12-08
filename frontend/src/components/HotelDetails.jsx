import { Clock, ExternalLink, MapPin, X } from "lucide-react";
import { formatCurrency, safeArray, safeText } from "../utils/formatters";

export default function HotelDetails({ hotel, currency = "INR", onClose }) {
  if (!hotel || typeof hotel !== "object") return null;
  const roomTypes = safeArray(hotel.room_types);
  const amenities = safeArray(hotel.amenities);

  return (
    <div className="card-surface border-tealbrand-500/40 p-6">
      <div className="flex items-start justify-between gap-4">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-tealbrand-600">
            Hotel Details
          </span>
          <h3 className="mt-1 text-xl font-bold text-navy-900">{safeText(hotel.name, "Hotel")}</h3>
          <p className="mt-1 flex items-center gap-1 text-sm text-slate-600">
            <MapPin className="h-4 w-4 text-tealbrand-600" />
            {safeText(hotel.address)}
          </p>
        </div>
        {onClose && (
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
            aria-label="Close hotel details"
          >
            <X className="h-5 w-5" />
          </button>
        )}
      </div>

      <div className="mt-4 grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl bg-slate-50 p-3.5 text-xs">
          <span className="block text-slate-400">Check-in / Check-out</span>
          <span className="mt-1 inline-flex items-center gap-1 font-semibold text-navy-900">
            <Clock className="h-3.5 w-3.5 text-tealbrand-600" />
            {safeText(hotel.check_in_time, "14:00")} / {safeText(hotel.check_out_time, "12:00")}
          </span>
        </div>
        <div className="rounded-xl bg-slate-50 p-3.5 text-xs">
          <span className="block text-slate-400">Transit Proximity</span>
          <span className="mt-1 block font-semibold text-navy-900">
            Airport ({safeText(hotel.nearest_airport_code, "N/A")}):{" "}
            {hotel.distance_to_airport_km ?? "—"} km • Rail (
            {safeText(hotel.nearest_railway_code, "N/A")}): {hotel.distance_to_railway_km ?? "—"} km
          </span>
        </div>
        <div className="rounded-xl bg-slate-50 p-3.5 text-xs">
          <span className="block text-slate-400">Room Types</span>
          <span className="mt-1 block font-semibold text-navy-900">
            {roomTypes.map((r) => safeText(r)).join(", ") || "Standard"} (Max{" "}
            {hotel.max_guests_per_room || 2} guests)
          </span>
        </div>
      </div>

      {amenities.length > 0 && (
        <div className="mt-4">
          <p className="text-xs font-bold uppercase text-slate-500">Amenities</p>
          <div className="mt-2 flex flex-wrap gap-2">
            {amenities.map((a, idx) => (
              <span
                key={`${safeText(a)}-${idx}`}
                className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs text-slate-700"
              >
                {safeText(a)}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-4">
        <div className="text-sm">
          <span className="text-slate-500">Estimated nightly rate: </span>
          <strong className="text-navy-900">
            {formatCurrency(
              hotel.total_price_per_night_inr ?? hotel.price_per_night_inr,
              currency
            )}
          </strong>
          {hotel.note && <p className="mt-0.5 text-xs text-slate-500">{safeText(hotel.note)}</p>}
        </div>
        {hotel.official_booking_link && (
          <a
            href={safeText(hotel.official_booking_link)}
            target="_blank"
            rel="noreferrer"
            className="btn-primary"
          >
            Open Booking Portal
            <ExternalLink className="h-4 w-4" />
          </a>
        )}
      </div>
    </div>
  );
}
