"""Transport Availability Agent (without live tracking)."""

from __future__ import annotations

import json
from typing import Any

from agents.base_agent import BaseAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.transport_service import TransportService


class TransportAvailabilityAgent(BaseAgent):
    """Compares scheduled transport options and clearly flags indicative vs verified availability."""

    name = "TransportAvailabilityAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        transport_service: TransportService,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.transport_service = transport_service

    def run(
        self,
        preferences: dict[str, Any],
        destination: str,
        transport_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        origin = preferences["starting_location"]
        start_date = preferences["start_date"]
        travelers = int(preferences.get("travelers", 1))
        modes = preferences.get("transport_preferences") or None
        allowed = {m for m in (modes or []) if m in {"flight", "train", "bus"}}

        if transport_data is not None:
            raw_options = transport_data.get("options", [])
            filtered_options = (
                [o for o in raw_options if o.get("mode") in allowed] if allowed else raw_options
            )
            search_res = {
                **transport_data,
                "options": filtered_options,
                "status": "available" if filtered_options else "unavailable",
            }
        else:
            search_res = self.transport_service.search_transport(
                origin=origin,
                destination=destination,
                travel_date=start_date,
                travelers=travelers,
                modes=list(allowed) if allowed else None,
            )

        options = search_res.get("options", [])
        guidance = (
            f"Found {len(options)} transport option(s) between {origin} and {destination}. "
            "Verify real-time schedules and seat availability on official booking portals (IRCTC, airline websites, redBus)."
            if options
            else f"No scheduled transport options matched {origin} to {destination}."
        )

        return {
            "agent": self.name,
            "status": search_res.get("status", "unavailable"),
            "origin": origin,
            "destination": destination,
            "live_tracking_supported": False,
            "live_api_configured": search_res.get("live_api_configured", False),
            "missing_live_configuration": search_res.get("missing_live_configuration", []),
            "options": options,
            "booking_guidance": guidance,
            "llm_enhanced": False,
            "llm_error": None,
        }
