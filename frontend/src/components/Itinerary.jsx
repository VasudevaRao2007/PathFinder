import { BedDouble, Calendar, Clock, Coffee, MapPin, Sun, Sunset, Sunrise } from "lucide-react";
import { formatCurrency, formatDate, safeArray, safeText } from "../utils/formatters";

function TimeSlotList({ title, icon: Icon, badgeClass, items }) {
  const list = safeArray(items);
  if (list.length === 0) return null;
  return (
    <div className="rounded-xl border border-slate-100 bg-slate-50/70 p-4">
      <div className="mb-3 flex items-center gap-2">
        <span className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold ${badgeClass}`}>
          <Icon className="h-3.5 w-3.5" />
          {title}
        </span>
      </div>
      <div className="space-y-3">
        {list.map((slot, idx) => {
          if (!slot || typeof slot !== "object") {
            return (
              <div key={idx} className="rounded-xl bg-white p-3.5 text-xs text-slate-700 shadow-sm">
                {safeText(slot)}
              </div>
            );
          }
          return (
            <div key={idx} className="rounded-xl bg-white p-3.5 shadow-sm ring-1 ring-slate-200/70">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-sm font-bold text-navy-900">
                    {safeText(slot.activity, "Scheduled Activity")}
                  </p>
                  <p className="mt-0.5 text-xs text-slate-500">
                    {safeText(slot.category, "Sightseeing")}{" "}
                    {slot.opening_hours ? `• Hours: ${safeText(slot.opening_hours)}` : ""}
                  </p>
                </div>
                {slot.start_time && (
                  <span className="rounded-lg bg-navy-50 px-2.5 py-1 text-xs font-semibold text-navy-800">
                    {safeText(slot.start_time)}
                  </span>
                )}
              </div>
              <div className="mt-2 flex flex-wrap gap-3 text-xs text-slate-600">
                {slot.estimated_duration_hours !== undefined && slot.estimated_duration_hours !== null && (
                  <span className="inline-flex items-center gap-1">
                    <Clock className="h-3.5 w-3.5 text-tealbrand-600" />
                    Duration: {safeText(slot.estimated_duration_hours)}h
                  </span>
                )}
                {slot.travel_time_minutes_from_previous !== undefined &&
                  slot.travel_time_minutes_from_previous !== null && (
                    <span>Travel: ~{safeText(slot.travel_time_minutes_from_previous)} min</span>
                  )}
                {slot.entry_fee_per_person_inr !== undefined &&
                  slot.entry_fee_per_person_inr !== null && (
                    <span>
                      Entry fee (est.): {formatCurrency(slot.entry_fee_per_person_inr)}/person
                    </span>
                  )}
              </div>
              {slot.notes && <p className="mt-2 text-xs text-slate-500">{safeText(slot.notes)}</p>}
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default function Itinerary({ itinerary, currency = "INR" }) {
  if (!itinerary || typeof itinerary !== "object") {
    return (
      <div className="card-surface p-6 text-sm text-slate-600">
        Itinerary information is currently unavailable.
      </div>
    );
  }

  const days = safeArray(itinerary.days);
  if (days.length === 0) {
    return (
      <div className="card-surface p-6 text-sm text-slate-600">
        {safeText(itinerary.error) || "No day-wise itinerary items were returned by the backend."}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {itinerary.pacing_review && (
        <div className="rounded-2xl border border-tealbrand-100 bg-tealbrand-50/70 p-4 text-sm text-navy-900">
          <strong className="font-semibold text-tealbrand-700">Pacing Review: </strong>
          {safeText(itinerary.pacing_review)}
        </div>
      )}

      <div className="relative space-y-6 border-l-2 border-tealbrand-500/40 pl-5 sm:pl-7">
        {days.map((day, idx) => {
          const dayNum = day?.day_number ?? idx + 1;
          const breaks = safeArray(day?.food_and_rest_breaks);
          return (
            <div key={`${dayNum}-${day?.date || idx}`} className="relative">
              <span className="absolute -left-[29px] top-6 flex h-5 w-5 items-center justify-center rounded-full bg-tealbrand-600 text-[10px] font-bold text-white ring-4 ring-slate-50 sm:-left-[37px]">
                {dayNum}
              </span>

              <div className="card-surface p-5 sm:p-6">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
                  <div>
                    <div className="flex items-center gap-2">
                      <Calendar className="h-4 w-4 text-tealbrand-600" />
                      <h3 className="text-lg font-bold text-navy-900">
                        Day {dayNum} — {safeText(day?.weekday)}
                      </h3>
                    </div>
                    <p className="mt-0.5 text-xs text-slate-500">{formatDate(day?.date)}</p>
                  </div>

                  <div className="text-right">
                    <span className="block text-[11px] uppercase text-slate-400">
                      Daily Est. Budget
                    </span>
                    <span className="text-base font-bold text-navy-900">
                      {formatCurrency(day?.daily_estimated_cost_inr, currency)}
                    </span>
                  </div>
                </div>

                {day?.weather_note && (
                  <div className="mt-3 rounded-xl border border-amber-200 bg-amber-50 px-3.5 py-2 text-xs text-amber-900">
                    Weather note: {safeText(day.weather_note)}
                  </div>
                )}

                <div className="mt-4 grid gap-4 lg:grid-cols-3">
                  <TimeSlotList
                    title="Morning"
                    icon={Sunrise}
                    badgeClass="bg-amber-100 text-amber-800"
                    items={day?.morning}
                  />
                  <TimeSlotList
                    title="Afternoon"
                    icon={Sun}
                    badgeClass="bg-sky-100 text-sky-800"
                    items={day?.afternoon}
                  />
                  <TimeSlotList
                    title="Evening"
                    icon={Sunset}
                    badgeClass="bg-indigo-100 text-indigo-800"
                    items={day?.evening}
                  />
                </div>

                <div className="mt-4 grid gap-3 border-t border-slate-100 pt-4 sm:grid-cols-2">
                  <div className="flex items-start gap-2.5 text-xs text-slate-600">
                    <Coffee className="mt-0.5 h-4 w-4 shrink-0 text-warm-500" />
                    <div>
                      <span className="font-semibold text-navy-900">Food & Rest Breaks: </span>
                      {breaks
                        .map((b) =>
                          typeof b === "object"
                            ? `${safeText(b?.type)} (${safeText(b?.time)})`
                            : safeText(b)
                        )
                        .filter(Boolean)
                        .join(" • ") || "Scheduled breaks"}
                    </div>
                  </div>
                  <div className="flex items-start gap-2.5 text-xs text-slate-600">
                    <BedDouble className="mt-0.5 h-4 w-4 shrink-0 text-tealbrand-600" />
                    <div>
                      <span className="font-semibold text-navy-900">Accommodation: </span>
                      <span className="inline-flex items-center gap-1">
                        <MapPin className="h-3 w-3 text-slate-400" />
                        {safeText(day?.accommodation, "As selected")}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
