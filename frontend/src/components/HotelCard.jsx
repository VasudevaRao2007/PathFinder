import { Check, ExternalLink, MapPin, Star } from "lucide-react";
import { formatCurrency, safeArray, safeText } from "../utils/formatters";

export default function HotelCard({
  hotel,
  currency = "INR",
  selectedForCompare = false,
  onToggleCompare = null,
  onViewDetails = null,
}) {
  if (!hotel || typeof hotel !== "object") return null;
  const amenities = safeArray(hotel.amenities);

  return (
    <div
      className={`card-surface flex flex-col justify-between p-5 transition ${
        selectedForCompare ? "ring-2 ring-tealbrand-600" : ""
      }`}
    >
      <div>
        <div className="flex items-start justify-between gap-2">
          <div>
            <span className="inline-block rounded-lg bg-navy-50 px-2.5 py-0.5 text-[11px] font-semibold text-navy-800">
              {safeText(hotel.category, "Stay")} •{" "}
              {hotel.star_rating ? `${safeText(hotel.star_rating)}★` : ""}
            </span>
            <h4 className="mt-2 text-base font-bold text-navy-900">
              {safeText(hotel.name, "Hotel")}
            </h4>
            <p className="mt-0.5 flex items-center gap-1 text-xs text-slate-500">
              <MapPin className="h-3.5 w-3.5 text-tealbrand-600" />
              {safeText(hotel.address, "Location details unavailable")}
            </p>
          </div>

          <span
            className={`shrink-0 rounded-full px-2.5 py-0.5 text-[10px] font-bold uppercase ${
              hotel.is_verified
                ? "bg-emerald-100 text-emerald-800"
                : "bg-amber-100 text-amber-800"
            }`}
          >
            {hotel.is_verified ? "Verified" : "Modelled Est."}
          </span>
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-3 text-xs text-slate-600">
          {hotel.guest_rating && (
            <span className="inline-flex items-center gap-1 font-semibold text-navy-900">
              <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
              {safeText(hotel.guest_rating)}/5
              {hotel.review_count ? ` (${safeText(hotel.review_count)} reviews)` : ""}
            </span>
          )}
          {hotel.distance_to_city_center_km !== undefined &&
            hotel.distance_to_city_center_km !== null && (
              <span>{safeText(hotel.distance_to_city_center_km)} km from center</span>
            )}
        </div>

        {amenities.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5">
            {amenities.slice(0, 5).map((am, idx) => (
              <span
                key={`${safeText(am)}-${idx}`}
                className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] text-slate-700"
              >
                {safeText(am)}
              </span>
            ))}
          </div>
        )}
      </div>

      <div className="mt-4 space-y-3 border-t border-slate-100 pt-3">
        <div className="flex items-end justify-between">
          <div>
            <span className="block text-[11px] text-slate-400">Est. per night</span>
            <span className="text-lg font-bold text-navy-900">
              {formatCurrency(
                hotel.total_price_per_night_inr ?? hotel.price_per_night_inr,
                currency
              )}
            </span>
          </div>
          {hotel.total_stay_cost_inr && (
            <span className="text-xs font-medium text-slate-500">
              Stay total: {formatCurrency(hotel.total_stay_cost_inr, currency)}
            </span>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {onToggleCompare && (
            <button
              type="button"
              onClick={() => onToggleCompare(hotel)}
              className={`inline-flex items-center gap-1 rounded-xl border px-3 py-1.5 text-xs font-semibold transition ${
                selectedForCompare
                  ? "border-tealbrand-600 bg-tealbrand-50 text-tealbrand-700"
                  : "border-slate-300 bg-white text-slate-700 hover:bg-slate-50"
              }`}
            >
              {selectedForCompare && <Check className="h-3.5 w-3.5" />}
              {selectedForCompare ? "Comparing" : "Compare"}
            </button>
          )}
          {onViewDetails && (
            <button
              type="button"
              onClick={() => onViewDetails(hotel)}
              className="btn-outline py-1.5 text-xs"
            >
              Details
            </button>
          )}
          {hotel.official_booking_link && (
            <a
              href={safeText(hotel.official_booking_link)}
              target="_blank"
              rel="noreferrer"
              className="btn-primary ml-auto py-1.5 text-xs"
            >
              Book
              <ExternalLink className="h-3.5 w-3.5" />
            </a>
          )}
        </div>
      </div>
    </div>
  );
}
