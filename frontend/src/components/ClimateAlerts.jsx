import { AlertTriangle, CloudRain, ShieldAlert, Sun, Thermometer } from "lucide-react";
import { formatDate, formatDateTime, safeArray, safeText } from "../utils/formatters";

export default function ClimateAlerts({ climate }) {
  if (!climate || typeof climate !== "object") {
    return (
      <div className="card-surface p-6 text-sm text-slate-600">
        Weather and climate data are currently unavailable.
      </div>
    );
  }

  const forecast = climate.forecast && typeof climate.forecast === "object" ? climate.forecast : {};
  const daily = safeArray(forecast.daily_forecasts);
  const alerts = safeArray(climate.alerts);
  const indoor = safeArray(climate.indoor_alternatives);
  const adjustments = safeArray(climate.itinerary_adjustments);

  return (
    <div className="space-y-6">
      <div className="card-surface p-6">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <span className="text-xs font-bold uppercase tracking-wider text-tealbrand-600">
              Season: {safeText(climate.season, "—")}
            </span>
            <h3 className="mt-1 text-lg font-bold text-navy-900">Weather & Climate Intelligence</h3>
            <p className="mt-1 text-sm text-slate-600">{safeText(climate.climate_summary)}</p>
          </div>
          <span
            className={`rounded-full px-3 py-1 text-xs font-semibold ${
              forecast.status === "available"
                ? "bg-emerald-100 text-emerald-800"
                : "bg-amber-100 text-amber-800"
            }`}
          >
            Live Forecast: {safeText(forecast.status, "unavailable")}
          </span>
        </div>

        {forecast.status !== "available" && (
          <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-900">
            <strong>Live weather unavailable:</strong>{" "}
            {safeText(forecast.reason, "Weather API unreachable.")}
          </div>
        )}

        {forecast.fetched_at && (
          <p className="mt-3 text-[11px] text-slate-400">
            Provider: {safeText(forecast.provider, "None")} • Checked:{" "}
            {formatDateTime(forecast.fetched_at)}
          </p>
        )}
      </div>

      {alerts.length > 0 && (
        <div className="space-y-3">
          {alerts.map((al, idx) => (
            <div
              key={idx}
              className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-amber-950"
            >
              <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
              <div className="text-sm">
                <p className="font-bold">{safeText(al?.title, "Weather Alert")}</p>
                <p className="mt-0.5 text-xs">{safeText(al?.summary)}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {daily.length > 0 && (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {daily.slice(0, 8).map((d, idx) => (
            <div key={d?.date || idx} className="card-surface p-4 text-xs">
              <p className="font-bold text-navy-900">{formatDate(d?.date)}</p>
              <p className="mt-1 flex items-center gap-1.5 text-slate-600">
                {Number(d?.precipitation_mm || 0) > 2 ? (
                  <CloudRain className="h-4 w-4 text-sky-600" />
                ) : (
                  <Sun className="h-4 w-4 text-amber-500" />
                )}
                {safeText(d?.condition, "—")}
              </p>
              <p className="mt-2 flex items-center gap-1 font-semibold text-navy-900">
                <Thermometer className="h-3.5 w-3.5 text-warm-500" />
                {d?.temp_min_c ?? "—"}°C – {d?.temp_max_c ?? "—"}°C
              </p>
              {d?.precipitation_mm !== undefined && d?.precipitation_mm !== null && (
                <p className="mt-1 text-slate-500">Rain: {safeText(d.precipitation_mm)} mm</p>
              )}
            </div>
          ))}
        </div>
      )}

      {(adjustments.length > 0 || indoor.length > 0) && (
        <div className="grid gap-4 md:grid-cols-2">
          {adjustments.length > 0 && (
            <div className="card-surface p-5">
              <h4 className="flex items-center gap-2 text-sm font-bold text-navy-900">
                <ShieldAlert className="h-4 w-4 text-tealbrand-600" />
                Suggested Itinerary Adjustments
              </h4>
              <ul className="mt-2.5 list-disc space-y-1.5 pl-5 text-xs text-slate-600">
                {adjustments.map((item, idx) => (
                  <li key={idx}>{safeText(item)}</li>
                ))}
              </ul>
            </div>
          )}
          {indoor.length > 0 && (
            <div className="card-surface p-5">
              <h4 className="text-sm font-bold text-navy-900">Indoor Alternatives</h4>
              <ul className="mt-2.5 list-disc space-y-1.5 pl-5 text-xs text-slate-600">
                {indoor.map((item, idx) => (
                  <li key={idx}>{safeText(item)}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
