"""Accommodation Recommendation Agent."""

from __future__ import annotations

import json
from typing import Any

from agents.base_agent import BaseAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.hotel_service import HotelService


class AccommodationRecommendationAgent(BaseAgent):
    """Recommends stays matching category, budget, travel type, accessibility, and proximity."""

    name = "AccommodationRecommendationAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        hotel_service: HotelService,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.hotel_service = hotel_service

    def run(
        self,
        preferences: dict[str, Any],
        destination: str,
        hotel_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        duration = max(1, int(preferences.get("duration_days", 3)))
        nights = max(1, duration - 1)
        budget = float(preferences.get("budget", 15000))
        category = preferences.get("accommodation_category", "standard")
        travel_type = preferences.get("travel_type", "leisure")
        # Allocate ~40% of budget to accommodation
        max_nightly = round((budget * 0.4) / nights, 2)

        hotel_res = hotel_data or self.hotel_service.search_hotels(
            city=destination, category=category, max_price_per_night=max_nightly, limit=6
        )
        hotels = [dict(h) for h in hotel_res.get("hotels", [])]
        for h in hotels:
            nightly = float(h.get("total_price_per_night_inr") or 0)
            h["total_stay_cost_inr"] = round(nightly * nights, 2)

        rag = self._retrieve_context(
            f"hotels accommodation {category} {travel_type} in {destination}",
            city=destination,
            category="accommodation",
            top_k=2,
        )
        llm_output = None
        llm_error = None
        if hotels:
            compact_hotels = [
                {
                    "name": h.get("name"),
                    "category": h.get("category"),
                    "price_per_night": h.get("total_price_per_night_inr"),
                    "rating": h.get("guest_rating"),
                }
                for h in hotels[:3]
            ]
            llm_output, llm_error = self._run_llm_reasoning(
                system_prompt=(
                    "You are an Accommodation Recommendation Agent. Summarize stay strategy concisely. "
                    "Return JSON with 'accommodation_strategy' (string) and 'recommended_areas' (list)."
                ),
                user_prompt=json.dumps(
                    {
                        "destination": destination,
                        "category": category,
                        "travel_type": travel_type,
                        "nights": nights,
                        "hotels": compact_hotels,
                        "context": rag["context_text"],
                    },
                    ensure_ascii=False,
                ),
                required_keys=["accommodation_strategy"],
            )

        return {
            "agent": self.name,
            "status": hotel_res.get("status", "unavailable"),
            "destination": destination,
            "category": category,
            "nights": nights,
            "recommendations": hotels,
            "accommodation_strategy": (
                llm_output.get("accommodation_strategy")
                if llm_output
                else f"Selected {category}-tier stays in {destination} near central landmarks."
            ),
            "recommended_areas": llm_output.get("recommended_areas", []) if llm_output else [],
            "sources": rag["sources"],
            "llm_enhanced": llm_output is not None,
            "llm_error": llm_error,
        }
