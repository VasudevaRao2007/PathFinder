import { AlertTriangle, CheckCircle2, Wallet } from "lucide-react";
import { formatCurrency, safeText } from "../utils/formatters";

export default function BudgetCard({ budget }) {
  if (!budget || typeof budget !== "object") return null;

  const currency = safeText(budget.currency, "INR");
  const within = budget.within_budget !== false && Number(budget.remaining_budget) >= 0;
  const groupBudget = budget.effective_group_budget ?? budget.user_budget;
  const totalGroup = budget.total_group_cost ?? budget.total_estimated_budget;
  const perPerson = budget.per_person_cost ?? budget.cost_per_person;
  const daily = budget.daily_cost ?? budget.daily_budget;

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <div className="card-surface p-5">
        <div className="flex items-center justify-between text-xs font-semibold uppercase text-slate-500">
          <span>Total Group Cost</span>
          <Wallet className="h-4 w-4 text-tealbrand-600" />
        </div>
        <p className="mt-2 text-2xl font-bold text-navy-900">
          {formatCurrency(totalGroup, currency)}
        </p>
        <p className="mt-1 text-xs text-slate-500">
          Group budget limit: {formatCurrency(groupBudget, currency)} (
          {budget.budget_scope === "per_person" ? "per-person × group" : "group default"})
        </p>
      </div>

      <div className="card-surface p-5">
        <span className="text-xs font-semibold uppercase text-slate-500">Per-Person Cost</span>
        <p className="mt-2 text-2xl font-bold text-navy-900">
          {formatCurrency(perPerson, currency)}
        </p>
        <p className="mt-1 text-xs text-slate-500">
          Mandatory: {formatCurrency(budget.total_mandatory_cost ?? totalGroup, currency)} •
          Optional: {formatCurrency(budget.total_optional_cost ?? 0, currency)}
        </p>
      </div>

      <div className="card-surface p-5">
        <span className="text-xs font-semibold uppercase text-slate-500">Daily Cost</span>
        <p className="mt-2 text-2xl font-bold text-navy-900">
          {formatCurrency(daily, currency)}
        </p>
        <p className="mt-1 text-xs text-slate-500">
          Min feasible est.: {formatCurrency(budget.minimum_feasible_budget, currency)}
        </p>
      </div>

      <div
        className={`card-surface p-5 ${
          within ? "border-emerald-200 bg-emerald-50/40" : "border-red-200 bg-red-50/50"
        }`}
      >
        <div className="flex items-center justify-between text-xs font-semibold uppercase text-slate-600">
          <span>Remaining Budget</span>
          {within ? (
            <CheckCircle2 className="h-4 w-4 text-emerald-600" />
          ) : (
            <AlertTriangle className="h-4 w-4 text-red-600" />
          )}
        </div>
        <p className={`mt-2 text-2xl font-bold ${within ? "text-emerald-700" : "text-red-700"}`}>
          {formatCurrency(budget.remaining_budget, currency)}
        </p>
        <p className={`mt-1 text-xs font-semibold ${within ? "text-emerald-700" : "text-red-700"}`}>
          Status: {safeText(budget.status_label, within ? "Within budget" : "Exceeds budget")}
        </p>
      </div>
    </div>
  );
}
