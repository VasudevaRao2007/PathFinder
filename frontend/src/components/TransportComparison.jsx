import { CheckCircle2 } from "lucide-react";
import { formatCurrency, formatDurationMinutes, safeArray, safeText } from "../utils/formatters";
import TransportOptions from "./TransportOptions";

export default function TransportComparison({
  routeOptimization,
  transportation,
  currency = "INR",
}) {
  const comparisons = safeArray(routeOptimization?.mode_comparisons);

  if (!routeOptimization && !transportation) {
    return (
      <div className="card-surface p-6 text-sm text-slate-600">
        Transportation options are currently unavailable.
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {routeOptimization && typeof routeOptimization === "object" && (
        <div className="card-surface p-6">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-lg font-bold text-navy-900">Intercity Mode Comparison</h3>
              <p className="mt-1 text-sm text-slate-600">
                {safeText(routeOptimization.comparison_summary)}
              </p>
            </div>
            {routeOptimization.recommended_mode && (
              <span className="inline-flex items-center gap-1.5 rounded-full bg-tealbrand-50 px-3.5 py-1.5 text-xs font-bold uppercase text-tealbrand-700">
                <CheckCircle2 className="h-4 w-4" />
                Recommended: {safeText(routeOptimization.recommended_mode)}
              </span>
            )}
          </div>

          {comparisons.length > 0 && (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full min-w-[580px] text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                    <th className="py-2.5 pr-4">Mode</th>
                    <th className="py-2.5 pr-4">Provider</th>
                    <th className="py-2.5 pr-4">Est. Duration</th>
                    <th className="py-2.5 pr-4">Stops</th>
                    <th className="py-2.5 pr-4">Est. Cost / Person</th>
                    <th className="py-2.5">Preference Match</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {comparisons.map((m, idx) => (
                    <tr key={idx} className="hover:bg-slate-50">
                      <td className="py-3 pr-4 font-semibold capitalize text-navy-900">
                        {safeText(m?.mode)}
                      </td>
                      <td className="py-3 pr-4 text-slate-600">{safeText(m?.provider)}</td>
                      <td className="py-3 pr-4 text-slate-600">
                        {formatDurationMinutes(m?.estimated_duration_minutes)}
                      </td>
                      <td className="py-3 pr-4 text-slate-600">{m?.stops ?? 0}</td>
                      <td className="py-3 pr-4 font-semibold text-navy-900">
                        {formatCurrency(m?.estimated_cost_per_person_inr, currency)}
                      </td>
                      <td className="py-3">
                        {m?.preferred_by_user ? (
                          <span className="rounded-full bg-tealbrand-50 px-2.5 py-0.5 text-xs font-semibold text-tealbrand-700">
                            Matched
                          </span>
                        ) : (
                          <span className="text-xs text-slate-400">Alternative</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      <TransportOptions transportation={transportation} currency={currency} />
    </div>
  );
}
