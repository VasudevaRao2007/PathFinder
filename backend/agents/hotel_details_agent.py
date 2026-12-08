"""Hotel Details Agent."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.hotel_service import HotelService


class HotelDetailsAgent(BaseAgent):
    """Provides detailed property metadata, amenities, rooms, check-in/out, and verification flags."""

    name = "HotelDetailsAgent"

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
        category = preferences.get("accommodation_category", "standard")
        duration = max(1, int(preferences.get("duration_days", 3)))
        nights = max(1, duration - 1)
        res = hotel_data or self.hotel_service.search_hotels(city=destination, category=category, limit=5)
        hotels = [dict(h) for h in res.get("hotels", [])[:5]]
        for h in hotels:
            nightly = float(h.get("total_price_per_night_inr") or 0)
            h["total_stay_cost_inr"] = round(nightly * nights, 2)

        return {
            "agent": self.name,
            "status": res.get("status", "unavailable"),
            "destination": destination,
            "is_verified_live": res.get("is_verified_live", False),
            "missing_live_configuration": res.get("missing_live_configuration", []),
            "hotels": hotels,
            "note": (
                "Property details come from the modelled India Hotels dataset unless a live hotel API is configured."
            ),
        }
