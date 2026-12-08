import { Check, MapPin, Navigation, X } from "lucide-react";
import { formatCurrency, safeArray, safeText } from "../utils/formatters";

export default function RouteExplorer({
  routeExploration,
  acceptedStopovers = {},
  onToggleStopover,
  currency = "INR",
}) {
  if (!routeExploration || typeof routeExploration !== "object") {
    return (
      <div className="card-surface p-6 text-sm text-slate-600">
        Route exploration data are currently unavailable.
      </div>
    );
  }

  const stopovers = safeArray(routeExploration.optional_stopovers);

  return (
    <div className="space-y-4">
      <div className="rounded-2xl border border-slate-200 bg-white p-5">
        <div className="flex items-start gap-3">
          <Navigation className="mt-0.5 h-5 w-5 shrink-0 text-tealbrand-600" />
          <div>
            <h3 className="text-base font-bold text-navy-900">Corridor Stopovers & Exploration</h3>
            <p className="mt-1 text-sm text-slate-600">
              {safeText(routeExploration.stopover_advice)}
            </p>
          </div>
        </div>
      </div>

      {stopovers.length === 0 ? (
        <div className="card-surface p-6 text-sm text-slate-600">
          No intermediate low-detour stopovers were identified for this route.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {stopovers.map((stop, idx) => {
            const city = safeText(stop?.city, `Stopover ${idx + 1}`);
            const state = acceptedStopovers[city];
            return (
              <div
                key={city}
                className={`card-surface flex flex-col justify-between p-5 ${
                  state === true
                    ? "ring-2 ring-emerald-500"
                    : state === false
                    ? "opacity-70"
                    : ""
                }`}
              >
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h4 className="flex items-center gap-1.5 text-base font-bold text-navy-900">
                        <MapPin className="h-4 w-4 text-tealbrand-600" />
                        {city}
                        {stop?.state ? `, ${safeText(stop.state)}` : ""}
                      </h4>
                      <p className="mt-1 text-sm font-medium text-tealbrand-700">
                        Highlight: {safeText(stop?.highlight_attraction, "Landmark")} (
                        {safeText(stop?.category, "Sightseeing")})
                      </p>
                    </div>
                    {stop?.interest_aligned && (
                      <span className="rounded-full bg-tealbrand-50 px-2.5 py-0.5 text-[11px] font-semibold text-tealbrand-700">
                        Matches Interests
                      </span>
                    )}
                  </div>

                  <div className="mt-3 grid grid-cols-3 gap-2 rounded-xl bg-slate-50 p-3 text-xs">
                    <div>
                      <span className="block text-slate-400">Extra Distance</span>
                      <span className="font-semibold text-navy-900">
                        +{stop?.extra_distance_km ?? 0} km
                      </span>
                    </div>
                    <div>
                      <span className="block text-slate-400">Extra Time</span>
                      <span className="font-semibold text-navy-900">
                        +{stop?.estimated_extra_time_hours ?? 0} hrs
                      </span>
                    </div>
                    <div>
                      <span className="block text-slate-400">Est. Extra Cost</span>
                      <span className="font-semibold text-navy-900">
                        {formatCurrency(stop?.estimated_extra_budget_inr, currency)}
                      </span>
                    </div>
                  </div>
                </div>

                {onToggleStopover && (
                  <div className="mt-4 flex items-center gap-2 border-t border-slate-100 pt-3">
                    <button
                      type="button"
                      onClick={() => onToggleStopover(city, true)}
                      className={`inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl border px-3 py-2 text-xs font-semibold transition ${
                        state === true
                          ? "border-emerald-600 bg-emerald-600 text-white"
                          : "border-slate-300 bg-white text-slate-700 hover:bg-emerald-50"
                      }`}
                    >
                      <Check className="h-3.5 w-3.5" />
                      Accept Stopover
                    </button>
                    <button
                      type="button"
                      onClick={() => onToggleStopover(city, false)}
                      className={`inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl border px-3 py-2 text-xs font-semibold transition ${
                        state === false
                          ? "border-slate-600 bg-slate-600 text-white"
                          : "border-slate-300 bg-white text-slate-700 hover:bg-slate-100"
                      }`}
                    >
                      <X className="h-3.5 w-3.5" />
                      Skip
                    </button>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
