import { AlertTriangle, CheckCircle2, Info, Lightbulb, Sparkles } from "lucide-react";
import { formatCurrency, safeArray, safeText } from "../utils/formatters";
import BudgetCard from "./BudgetCard";

const MANDATORY_LABELS = {
  transportation: "Intercity Transportation",
  accommodation: "Accommodation",
  food: "Food & Dining",
  local_transportation: "Local Transportation",
  activities_sightseeing: "Activities & Sightseeing",
  miscellaneous: "Miscellaneous Essentials",
};

const OPTIONAL_LABELS = {
  vehicle_rental: "Destination Vehicle Rental",
  event_tickets: "Event Tickets",
  emergency_contingency: "Emergency Contingency (5%)",
};

function BreakdownRows({ entries, labels, total, currency }) {
  return (
    <div className="space-y-4">
      {entries.map(([key, info]) => {
        const amount = Number(info?.amount || 0);
        const pct = Math.min(100, Math.max(0, Math.round((amount / Math.max(1, total)) * 100)));
        const status = safeText(info?.price_status, "estimated");
        const isVerified = status === "verified";

        return (
          <div key={key} className="space-y-1.5">
            <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
              <div className="flex flex-wrap items-center gap-2">
                <span className="font-semibold text-navy-900">{labels[key] || key}</span>
                <span
                  className={`rounded-full px-2 py-0.5 text-[10px] font-bold uppercase ${
                    isVerified
                      ? "bg-emerald-100 text-emerald-800"
                      : "bg-amber-100 text-amber-800"
                  }`}
                >
                  {status.replace(/_/g, " ")}
                </span>
              </div>
              <span className="font-bold text-navy-900">
                {formatCurrency(amount, currency)} ({pct}%)
              </span>
            </div>
            <div className="h-2 w-full overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-tealbrand-600 transition-all"
                style={{ width: `${pct}%` }}
              />
            </div>
            {(info?.basis || info?.source) && (
              <p className="text-[11px] text-slate-500">
                {safeText(info?.basis)}
                {info?.source ? ` • Source: ${safeText(info.source)}` : ""}
              </p>
            )}
          </div>
        );
      })}
    </div>
  );
}

export default function BudgetBreakdown({ budget }) {
  if (!budget || typeof budget !== "object") {
    return (
      <div className="card-surface p-6 text-sm text-slate-600">
        Budget breakdown is currently unavailable.
      </div>
    );
  }

  const currency = safeText(budget.currency, "INR");
  const total = Math.max(1, Number(budget.total_estimated_budget || 1));

  const mandatoryObj =
    budget.mandatory_breakdown && typeof budget.mandatory_breakdown === "object"
      ? budget.mandatory_breakdown
      : budget.category_breakdown && typeof budget.category_breakdown === "object"
      ? budget.category_breakdown
      : {};
  const optionalObj =
    budget.optional_breakdown && typeof budget.optional_breakdown === "object"
      ? budget.optional_breakdown
      : {};

  const mandatoryEntries = Object.entries(mandatoryObj);
  const optionalEntries = Object.entries(optionalObj);
  const optimizations = safeArray(budget.optimization_applied);
  const alternatives = safeArray(budget.budget_friendly_alternatives);
  const insuff =
    budget.insufficiency_analysis && typeof budget.insufficiency_analysis === "object"
      ? budget.insufficiency_analysis
      : null;

  return (
    <div className="space-y-6">
      <BudgetCard budget={budget} />

      {/* Insufficient / Unrealistic Budget Warning */}
      {insuff && (
        <div
          className="rounded-2xl border border-red-200 bg-red-50 p-5 text-red-950"
          role="alert"
        >
          <div className="flex items-start gap-3">
            <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-red-600" />
            <div className="flex-1 space-y-2 text-sm">
              <h3 className="font-bold text-red-900">
                Budget Insufficient — Minimum Feasible Estimate:{" "}
                {formatCurrency(insuff.minimum_feasible_budget, currency)}
              </h3>
              <p className="text-xs leading-relaxed text-red-800">
                {safeText(insuff.why_insufficient)}
              </p>
              {safeArray(insuff.primary_cost_drivers).length > 0 && (
                <div className="text-xs">
                  <strong className="text-red-900">Primary cost drivers: </strong>
                  {safeArray(insuff.primary_cost_drivers)
                    .map((d) => safeText(d))
                    .join(" • ")}
                </div>
              )}
              {safeArray(insuff.practical_reductions).length > 0 && (
                <ul className="list-disc space-y-1 pl-5 text-xs text-red-800">
                  {safeArray(insuff.practical_reductions).map((item, idx) => (
                    <li key={idx}>{safeText(item)}</li>
                  ))}
                </ul>
              )}
              {insuff.recommended_action && (
                <p className="pt-1 text-xs font-bold text-red-900">
                  Recommended action: {safeText(insuff.recommended_action)}
                </p>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Constraint Optimizations Applied */}
      {optimizations.length > 0 && (
        <div className="rounded-2xl border border-emerald-200 bg-emerald-50/70 p-4 text-xs text-emerald-950">
          <p className="flex items-center gap-1.5 font-bold text-emerald-900">
            <Sparkles className="h-4 w-4 text-emerald-600" />
            Automatic Budget Constraint Optimizations Applied
          </p>
          <ul className="mt-2 list-disc space-y-1 pl-5">
            {optimizations.map((opt, idx) => (
              <li key={idx}>{safeText(opt)}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="card-surface p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-lg font-bold text-navy-900">Mandatory Trip Expenses</h3>
            {budget.budget_scope_note && (
              <p className="mt-0.5 text-xs text-slate-500">{safeText(budget.budget_scope_note)}</p>
            )}
          </div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
            <Info className="h-3.5 w-3.5 text-tealbrand-600" />
            Deterministic Python Calculation
          </span>
        </div>

        <p className="mt-2 text-sm font-medium text-navy-800">{safeText(budget.budget_summary)}</p>

        <div className="mt-5">
          <BreakdownRows
            entries={mandatoryEntries}
            labels={MANDATORY_LABELS}
            total={total}
            currency={currency}
          />
        </div>

        {optionalEntries.length > 0 && (
          <div className="mt-7 border-t border-slate-100 pt-5">
            <h4 className="mb-4 text-base font-bold text-navy-900">
              Optional & Contingency Expenses
            </h4>
            <BreakdownRows
              entries={optionalEntries}
              labels={OPTIONAL_LABELS}
              total={total}
              currency={currency}
            />
          </div>
        )}

        {budget.verification_summary && (
          <p className="mt-5 flex items-center gap-1.5 rounded-xl bg-slate-50 p-3 text-xs text-slate-600">
            <CheckCircle2 className="h-4 w-4 shrink-0 text-tealbrand-600" />
            {safeText(budget.verification_summary)}
          </p>
        )}

        {alternatives.length > 0 && !insuff && (
          <div className="mt-5 rounded-xl border border-amber-200 bg-amber-50/70 p-4">
            <h4 className="flex items-center gap-1.5 text-sm font-bold text-amber-900">
              <Lightbulb className="h-4 w-4 text-warm-600" />
              Cost-Saving Suggestions
            </h4>
            <ul className="mt-2 list-disc space-y-1 pl-5 text-xs text-amber-900">
              {alternatives.map((alt, idx) => (
                <li key={idx}>{safeText(alt)}</li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
