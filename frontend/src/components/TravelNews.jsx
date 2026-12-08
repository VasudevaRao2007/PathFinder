import { AlertCircle, ExternalLink, Newspaper } from "lucide-react";
import { safeArray, safeText } from "../utils/formatters";

export default function TravelNews({ newsImpact }) {
  if (!newsImpact || typeof newsImpact !== "object") {
    return (
      <div className="card-surface p-6 text-sm text-slate-600">
        Travel news data are currently unavailable.
      </div>
    );
  }

  const alerts = safeArray(newsImpact.alerts);

  return (
    <div className="space-y-4">
      <div className="card-surface p-6">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h3 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <Newspaper className="h-5 w-5 text-tealbrand-600" />
              Travel News & Disruption Impact
            </h3>
            <p className="mt-1 text-sm text-slate-600">{safeText(newsImpact.impact_summary)}</p>
          </div>
          <span
            className={`rounded-full px-3 py-1 text-xs font-semibold ${
              newsImpact.status === "available"
                ? "bg-emerald-100 text-emerald-800"
                : "bg-amber-100 text-amber-800"
            }`}
          >
            {newsImpact.status === "available"
              ? `Live Feed (${safeText(newsImpact.provider)})`
              : "Live News Unavailable"}
          </span>
        </div>

        {newsImpact.status !== "available" && (
          <div className="mt-4 flex items-start gap-2.5 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-900">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
            <div>
              <p className="font-semibold">No live news retrieved</p>
              <p className="mt-0.5">{safeText(newsImpact.reason)}</p>
            </div>
          </div>
        )}
      </div>

      {alerts.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2">
          {alerts.map((item, idx) => (
            <div key={idx} className="card-surface flex flex-col justify-between p-5">
              <div>
                <div className="flex items-center justify-between gap-2">
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold uppercase ${
                      item?.severity === "warning"
                        ? "bg-red-100 text-red-800"
                        : "bg-slate-100 text-slate-700"
                    }`}
                  >
                    {safeText(item?.category, "travel news").replace(/_/g, " ")}
                  </span>
                  <span className="text-[11px] text-slate-400">
                    {safeText(item?.published_at, "Recent")}
                  </span>
                </div>
                <h4 className="mt-2 text-sm font-bold text-navy-900">
                  {safeText(item?.title, "Travel Update")}
                </h4>
                {item?.summary && item.summary !== item.title && (
                  <p className="mt-1.5 text-xs text-slate-600">{safeText(item.summary)}</p>
                )}
              </div>

              <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs">
                <span className="text-slate-500">
                  Location: <strong>{safeText(item?.affected_location)}</strong>
                </span>
                {item?.source_url && (
                  <a
                    href={safeText(item.source_url)}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 font-semibold text-tealbrand-600 hover:underline"
                  >
                    {safeText(item?.source_name, "Source")}
                    <ExternalLink className="h-3 w-3" />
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
