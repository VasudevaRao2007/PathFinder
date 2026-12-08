import { AlertCircle, Ticket } from "lucide-react";
import { safeArray, safeText } from "../utils/formatters";
import EventCard from "./EventCard";

export default function DestinationEvents({ eventsData, currency = "INR" }) {
  if (!eventsData || typeof eventsData !== "object") {
    return (
      <div className="card-surface p-6 text-sm text-slate-600">
        Destination event information is currently unavailable.
      </div>
    );
  }

  const events = safeArray(eventsData.events);

  return (
    <div className="space-y-4">
      <div className="card-surface p-6">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h3 className="flex items-center gap-2 text-lg font-bold text-navy-900">
              <Ticket className="h-5 w-5 text-tealbrand-600" />
              Destination Events ({safeText(eventsData.start_date)} to {safeText(eventsData.end_date)})
            </h3>
            <p className="mt-1 text-sm text-slate-600">{safeText(eventsData.event_highlights)}</p>
          </div>
          <span
            className={`rounded-full px-3 py-1 text-xs font-semibold ${
              eventsData.is_verified_live
                ? "bg-emerald-100 text-emerald-800"
                : "bg-amber-100 text-amber-800"
            }`}
          >
            {safeText(eventsData.status, "unavailable")}
          </span>
        </div>

        {eventsData.status === "unavailable" && (
          <div className="mt-4 flex items-start gap-2.5 rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs text-amber-900">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
            <div>
              <p className="font-semibold">Live event provider unconfigured</p>
              <p className="mt-0.5">{safeText(eventsData.reason)}</p>
            </div>
          </div>
        )}
      </div>

      {events.length > 0 && (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {events.map((ev, idx) => (
            <EventCard key={idx} event={ev} currency={currency} />
          ))}
        </div>
      )}
    </div>
  );
}
