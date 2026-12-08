"""Vehicle Rental Agent integrating RenTrip provider search and verification checks."""

from __future__ import annotations

from typing import Any

from agents.base_agent import BaseAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.rental_service import RentalService


class VehicleRentalAgent(BaseAgent):
    """Recommends destination vehicle rentals and connects to RenTrip."""

    name = "VehicleRentalAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        rental_service: RentalService,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.rental_service = rental_service

    def run(self, preferences: dict[str, Any], destination: str) -> dict[str, Any]:
        duration = max(1, int(preferences.get("rental_duration_days") or preferences.get("duration_days", 3)))
        pref_type = str(
            preferences.get("vehicle_category")
            or preferences.get("vehicle_type_preference")
            or "all"
        ).strip().lower()
        pickup_location = str(
            preferences.get("pickup_location") or preferences.get("rental_pickup_location") or ""
        ).strip()
        pickup_dt = str(
            preferences.get("pickup_datetime") or preferences.get("start_date") or ""
        ).strip()
        return_dt = str(
            preferences.get("return_datetime") or preferences.get("end_date") or ""
        ).strip()
        rental_budget = preferences.get("rental_budget")
        budget_max = float(rental_budget) if rental_budget not in (None, "", 0, "0") else None

        res = self.rental_service.search_rentals(
            city=destination,
            duration_days=duration,
            preferred_type=pref_type,
            pickup_location=pickup_location,
            pickup_datetime=pickup_dt,
            return_datetime=return_dt,
            budget_max=budget_max,
            travelers=int(preferences.get("travelers", 1)),
            special_requirements=str(preferences.get("rental_special_requirements", "")),
        )

        rentrip = res.get("rentrip") or {}
        advice = (
            res.get("note")
            or f"Carry a valid driving licence and ID; confirm deposit and availability on RenTrip for {destination}."
        )

        return {
            "agent": self.name,
            "status": res.get("status", "external_redirect_and_estimates"),
            "destination": destination,
            "is_verified_live": res.get("is_verified_live", False),
            "city_supported": rentrip.get("city_supported", False),
            "rentrip": rentrip,
            "verified_vehicles": res.get("verified_vehicles", []),
            "missing_configuration": res.get("missing_configuration", []),
            "options": res.get("options", []),
            "rental_advice": advice,
            "sources": [rentrip.get("official_url", "https://www.rentrip.in/")],
            "llm_enhanced": False,
            "llm_error": None,
        }
