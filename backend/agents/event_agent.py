"""Event Discovery Agent (strictly date-filtered, never fabricating live events)."""

from __future__ import annotations

import json
from typing import Any

from agents.base_agent import BaseAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.event_service import EventService


class EventDiscoveryAgent(BaseAgent):
    """Discovers verified events falling within the user's travel dates."""

    name = "EventDiscoveryAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        event_service: EventService,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.event_service = event_service

    def run(self, preferences: dict[str, Any], destination: str) -> dict[str, Any]:
        start_date = preferences.get("start_date", "")
        end_date = preferences.get("end_date", "")
        interests = preferences.get("interests", [])

        ev_res = self.event_service.search_events(
            city=destination, start_date=start_date, end_date=end_date, categories=interests
        )
        # Double-check strict date boundary enforcement
        valid_events = [
            ev
            for ev in ev_res.get("events", [])
            if ev.get("date") and start_date <= str(ev["date"])[:10] <= end_date
        ]

        rag = self._retrieve_context(
            f"cultural festivals food shows seasonal events in {destination}",
            city=destination,
            top_k=3,
        )

        llm_output = None
        llm_error = None
        if valid_events:
            llm_output, llm_error = self._run_llm_reasoning(
                system_prompt=(
                    "You are an Event Discovery Agent. Organize the verified events occurring within the "
                    "travel dates. Do not fabricate event names, dates, or ticket prices. Return JSON with "
                    "key 'event_highlights' (string)."
                ),
                user_prompt=json.dumps(
                    {
                        "destination": destination,
                        "start_date": start_date,
                        "end_date": end_date,
                        "verified_events": valid_events,
                    },
                    ensure_ascii=False,
                ),
                required_keys=["event_highlights"],
            )

        return {
            "agent": self.name,
            "status": ev_res.get("status", "unavailable"),
            "destination": destination,
            "start_date": start_date,
            "end_date": end_date,
            "is_verified_live": ev_res.get("is_verified_live", False),
            "missing_configuration": ev_res.get("missing_configuration", []),
            "reason": ev_res.get("reason"),
            "events": valid_events,
            "event_highlights": (
                llm_output.get("event_highlights")
                if llm_output
                else (
                    f"Found {len(valid_events)} verified events between {start_date} and {end_date}."
                    if valid_events
                    else "No verified live event schedule API configured/matched for these exact dates."
                )
            ),
            "sources": rag["sources"],
            "llm_enhanced": llm_output is not None,
            "llm_error": llm_error,
        }
