import { Link } from "react-router-dom";
import { Clock, History } from "lucide-react";
import { formatDateTime } from "../utils/formatters";

export default function TravelHistory({ history = [] }) {
  return (
    <div id="history" className="card-surface p-6">
      <div className="flex items-center gap-2">
        <History className="h-5 w-5 text-tealbrand-600" />
        <h2 className="text-lg font-bold text-navy-900">Account Travel History & Audit Log</h2>
      </div>

      {history.length === 0 ? (
        <p className="mt-4 text-sm text-slate-500">No activity recorded yet.</p>
      ) : (
        <div className="mt-4 divide-y divide-slate-100">
          {history.map((item) => (
            <div key={item.history_id} className="flex flex-col justify-between gap-2 py-3 sm:flex-row sm:items-center">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="rounded-md bg-navy-50 px-2 py-0.5 text-[10px] font-bold uppercase text-navy-800">
                    {item.action?.replace(/_/g, " ")}
                  </span>
                  <span className="text-sm font-medium text-navy-900">{item.summary}</span>
                </div>
                <p className="mt-1 flex items-center gap-1 text-xs text-slate-500">
                  <Clock className="h-3 w-3" />
                  {formatDateTime(item.created_at)}
                </p>
              </div>
              {item.trip_id && (
                <Link to={`/trips/${item.trip_id}`} className="text-xs font-semibold text-tealbrand-600 hover:underline">
                  Open Trip →
                </Link>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
