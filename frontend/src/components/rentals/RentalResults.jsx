import { Car, ShieldCheck } from "lucide-react";
import { formatCurrency, safeArray, safeText } from "../../utils/formatters";
import ErrorBoundary from "../ErrorBoundary";
import RenTripCard from "./RenTripCard";

export default function RentalResults({
  initialData,
  preferences,
  currency = "INR",
}) {
  const rentalData = initialData || null;
  const options = safeArray(rentalData?.options);
  const destinationLabel = safeText(
    rentalData?.destination || preferences?.destination,
    "Your Destination"
  );
  const isSkipped = !rentalData || rentalData.status === "skipped";

  return (
    <ErrorBoundary title="Rental vehicles section failed to render">
      <div className="space-y-6">
        {/* Existing AI Vehicle Rental Agent Section */}
        {isSkipped ? (
          <div className="card-surface p-6 text-center">
            <Car className="mx-auto h-10 w-10 text-slate-300" />
            <h3 className="mt-3 text-base font-bold text-[#123B78]">
              AI Vehicle Rental Recommendations
            </h3>
            <p className="mt-1 text-sm text-slate-600">
              {safeText(
                rentalData?.reason,
                "Vehicle rental was not selected in your trip preferences."
              )}
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h3 className="text-lg font-bold text-[#123B78]">
                  Vehicle Rentals — {destinationLabel}
                </h3>
                <p className="text-xs text-slate-600">
                  AI Vehicle Rental Agent guidance and external rental provider options.
                </p>
              </div>
              <span className="rounded-full bg-[#0878D1]/10 px-3 py-1 text-xs font-semibold text-[#0878D1]">
                Indicative Agent Estimates
              </span>
            </div>

            {options.length > 0 && (
              <div className="grid gap-4 md:grid-cols-2">
                {options.map((opt, idx) => (
                  <div
                    key={`${opt.category || opt.vehicle_type}-${idx}`}
                    className="card-surface flex flex-col justify-between p-5"
                  >
                    <div>
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <h4 className="text-base font-bold text-[#123B78]">
                            {safeText(opt.vehicle_type, "Rental Vehicle")}
                          </h4>
                          <p className="mt-0.5 text-xs text-slate-500">
                            {safeText(opt.duration_days, 1)} day(s) •{" "}
                            {safeText(opt.vehicles_count, 1)} vehicle(s)
                          </p>
                        </div>
                        <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-semibold text-slate-600">
                          Indicative estimate
                        </span>
                      </div>

                      {safeText(opt.notes) && (
                        <p className="mt-2.5 text-xs leading-relaxed text-slate-600">
                          {safeText(opt.notes)}
                        </p>
                      )}
                    </div>

                    <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs">
                      <span className="text-slate-600">
                        Est. {formatCurrency(opt.daily_rate_estimate, currency)} / day
                      </span>
                      <span className="font-bold text-[#123B78]">
                        ~{formatCurrency(opt.estimated_total, currency)} total
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {safeText(rentalData?.rental_advice) && (
              <div className="card-surface flex items-start gap-3 p-4 text-xs text-slate-700">
                <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-[#0878D1]" />
                <p className="leading-relaxed">{safeText(rentalData.rental_advice)}</p>
              </div>
            )}
          </div>
        )}

        {/* Dedicated External Rental Provider Section: RenTrip */}
        <RenTripCard />
      </div>
    </ErrorBoundary>
  );
}
