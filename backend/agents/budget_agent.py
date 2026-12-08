"""Budget Planning Agent powered by deterministic BudgetService calculations."""

from __future__ import annotations

import json
from typing import Any

from agents.base_agent import BaseAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.budget_service import BudgetService


class BudgetPlanningAgent(BaseAgent):
    """Calculates itemized trip costs, optimizes within user budget constraints, and flags insufficiency."""

    name = "BudgetPlanningAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        budget_service: BudgetService | None = None,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.budget_service = budget_service or BudgetService()

    def run(
        self,
        preferences: dict[str, Any],
        transport_options: list[dict[str, Any]] | None = None,
        hotel_options: list[dict[str, Any]] | None = None,
        itinerary_days: list[dict[str, Any]] | None = None,
        events: list[dict[str, Any]] | None = None,
        rental_options: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        # All math, constraints, optimization, and feasibility checks run deterministically in Python
        computed = self.budget_service.calculate_and_optimize(
            preferences=preferences,
            transport_options=transport_options,
            hotel_options=hotel_options,
            itinerary_days=itinerary_days,
            events=events,
            rental_options=rental_options,
        )

        # Optionally invoke Groq only for qualitative tips when budget is exceeded or very tight
        llm_output = None
        llm_error = None
        group_budget = float(computed["effective_group_budget"])
        remaining = float(computed["remaining_budget"])
        if not computed["within_budget"] or remaining < group_budget * 0.08:
            llm_output, llm_error = self._run_llm_reasoning(
                system_prompt=(
                    "You are a Budget Planning Agent. Provide qualitative money-saving tips based on the "
                    "computed breakdown. NEVER change or invent any numbers or totals. Return JSON with "
                    "'qualitative_tips' (list of 2-3 concise strings)."
                ),
                user_prompt=json.dumps(
                    {
                        "within_budget": computed["within_budget"],
                        "status": computed["status_label"],
                        "minimum_feasible_budget": computed["minimum_feasible_budget"],
                        "optimizations_applied": computed["optimization_applied"],
                        "categories": {
                            k: v["amount"] for k, v in computed["mandatory_breakdown"].items()
                        },
                    },
                    ensure_ascii=False,
                ),
                required_keys=["qualitative_tips"],
            )

        if (
            llm_output
            and isinstance(llm_output.get("qualitative_tips"), list)
            and llm_output["qualitative_tips"]
        ):
            existing = list(computed.get("budget_friendly_alternatives") or [])
            for tip in llm_output["qualitative_tips"]:
                if isinstance(tip, str) and tip.strip() and tip not in existing:
                    existing.append(tip.strip())
            computed["budget_friendly_alternatives"] = existing

        return {
            "agent": self.name,
            "status": "completed",
            **computed,
            "llm_enhanced": llm_output is not None,
            "llm_error": llm_error,
        }
