import { CheckCircle2, Compass, MapPin, Sparkles } from "lucide-react";
import { formatCurrency, safeArray, safeText } from "../utils/formatters";

export default function DestinationCard({ destination, isSelected = false, currency = "INR" }) {
  if (!destination || typeof destination !== "object") return null;

  const attractions = safeArray(destination.top_attractions || destination.attractions);
  const reasons = safeArray(destination.recommendation_reasons);
  const seasons = safeArray(destination.best_seasons);

  return (
    <div
      className={`card-surface flex flex-col justify-between p-5 transition ${
        isSelected ? "ring-2 ring-tealbrand-600" : ""
      }`}
    >
      <div>
        <div className="flex items-start justify-between gap-2">
          <div>
            <div className="flex items-center gap-2">
              <MapPin className="h-4 w-4 text-tealbrand-600" />
              <h3 className="text-lg font-bold text-navy-900">
                {safeText(destination.city, "Destination")}
              </h3>
            </div>
            <p className="mt-0.5 text-xs font-medium text-slate-500">
              {destination.state ? `${safeText(destination.state)}, ` : ""}
              {safeText(destination.country, "India")}
            </p>
          </div>
          {isSelected && (
            <span className="inline-flex items-center gap-1 rounded-full bg-tealbrand-50 px-2.5 py-1 text-[11px] font-semibold text-tealbrand-700">
              <CheckCircle2 className="h-3.5 w-3.5" />
              Selected
            </span>
          )}
        </div>

        <p className="mt-3 text-sm leading-relaxed text-slate-600">
          {safeText(destination.description, "Curated destination recommendation.")}
        </p>

        {attractions.length > 0 && (
          <div className="mt-4">
            <p className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
              Key Attractions
            </p>
            <div className="mt-1.5 flex flex-wrap gap-1.5">
              {attractions.slice(0, 5).map((atr, idx) => (
                <span
                  key={`${safeText(atr)}-${idx}`}
                  className="rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-medium text-navy-800"
                >
                  {safeText(atr)}
                </span>
              ))}
            </div>
          </div>
        )}

        {reasons.length > 0 && (
          <div className="mt-4">
            <p className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
              Why Recommended
            </p>
            <ul className="mt-1.5 space-y-1 text-xs text-slate-600">
              {reasons.slice(0, 3).map((reason, idx) => (
                <li key={idx} className="flex items-start gap-1.5">
                  <Sparkles className="mt-0.5 h-3.5 w-3.5 shrink-0 text-warm-500" />
                  <span>{safeText(reason)}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-3">
        <div>
          <span className="block text-[11px] uppercase text-slate-400">
            Estimated Expense ({safeText(destination.price_type, "estimated")})
          </span>
          <span className="text-sm font-bold text-navy-900">
            {formatCurrency(destination.estimated_expense_inr, currency)}
          </span>
        </div>
        {seasons.length > 0 && (
          <span className="inline-flex items-center gap-1 rounded-lg bg-navy-50 px-2.5 py-1 text-xs font-medium text-navy-800">
            <Compass className="h-3.5 w-3.5 text-tealbrand-600" />
            {safeText(seasons[0])}
          </span>
        )}
      </div>
    </div>
  );
}
