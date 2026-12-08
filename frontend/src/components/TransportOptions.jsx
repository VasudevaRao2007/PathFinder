import { useState } from "react";
import { Bus, ExternalLink, Plane, Train } from "lucide-react";
import { formatCurrency, formatDurationMinutes, safeArray, safeText } from "../utils/formatters";
import TransportSelector from "./TransportSelector";

function ModeIcon({ mode }) {
  if (mode === "flight") return <Plane className="h-4 w-4 text-tealbrand-600" />;
  if (mode === "train") return <Train className="h-4 w-4 text-navy-700" />;
  return <Bus className="h-4 w-4 text-warm-500" />;
}

export default function TransportOptions({ transportation, currency = "INR" }) {
  const [modeFilter, setModeFilter] = useState("all");
  if (!transportation || typeof transportation !== "object") return null;

  const options = safeArray(transportation.options);
  const modes = Array.from(new Set(options.map((o) => safeText(o?.mode)).filter(Boolean)));
  const filtered =
    modeFilter === "all" ? options : options.filter((o) => o?.mode === modeFilter);

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <TransportSelector
          selectedMode={modeFilter}
          onSelectMode={setModeFilter}
          availableModes={modes}
        />
        <span className="rounded-lg bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
          Live tracking: Disabled by design •{" "}
          {transportation.live_api_configured
            ? "Live API enabled"
            : "Dataset estimates (verify before booking)"}
        </span>
      </div>

      {filtered.length === 0 ? (
        <div className="card-surface p-6 text-sm text-slate-600">
          No scheduled transport options matched this route/filter in the backend.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {filtered.map((opt, idx) => (
            <div key={idx} className="card-surface flex flex-col justify-between p-5">
              <div>
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <ModeIcon mode={opt?.mode} />
                    <span className="text-xs font-bold uppercase text-slate-500">
                      {safeText(opt?.mode, "transport")}
                    </span>
                  </div>
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                      opt?.verified_availability
                        ? "bg-emerald-100 text-emerald-800"
                        : "bg-amber-100 text-amber-800"
                    }`}
                  >
                    {opt?.verified_availability ? "Verified Live" : "Estimated / Unverified"}
                  </span>
                </div>

                <h4 className="mt-2 text-base font-bold text-navy-900">
                  {safeText(opt?.provider, "Transport Provider")}
                </h4>
                <p className="mt-1 text-xs text-slate-600">
                  {safeText(opt?.departure_location, "—")} → {safeText(opt?.arrival_location, "—")}
                </p>

                <div className="mt-3 grid grid-cols-3 gap-2 rounded-xl bg-slate-50 p-3 text-xs">
                  <div>
                    <span className="block text-slate-400">Departure</span>
                    <span className="font-semibold text-navy-900">
                      {safeText(opt?.departure_time, "—")}
                    </span>
                  </div>
                  <div>
                    <span className="block text-slate-400">Arrival</span>
                    <span className="font-semibold text-navy-900">
                      {safeText(opt?.arrival_time, "—")}
                    </span>
                  </div>
                  <div>
                    <span className="block text-slate-400">Duration / Stops</span>
                    <span className="font-semibold text-navy-900">
                      {opt?.duration_raw
                        ? safeText(opt.duration_raw)
                        : formatDurationMinutes(opt?.duration_minutes)}{" "}
                      • {opt?.stops ?? 0} stop(s)
                    </span>
                  </div>
                </div>

                {opt?.note && (
                  <p className="mt-2 text-[11px] text-slate-500">{safeText(opt.note)}</p>
                )}
              </div>

              <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3">
                <div>
                  <span className="block text-[11px] text-slate-400">Est. Fare</span>
                  <span className="text-base font-bold text-navy-900">
                    {formatCurrency(
                      opt?.estimated_price_inr ?? opt?.estimated_price,
                      safeText(opt?.currency, currency)
                    )}
                  </span>
                </div>
                {opt?.booking_link && (
                  <a
                    href={safeText(opt.booking_link)}
                    target="_blank"
                    rel="noreferrer"
                    className="btn-outline py-1.5 text-xs"
                  >
                    Official Portal
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
