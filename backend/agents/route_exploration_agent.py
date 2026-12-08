"""Route Exploration Agent for scenic, historical, and cultural stopovers."""

from __future__ import annotations

import json
from typing import Any

from agents.base_agent import BaseAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.dataset_loader import get_city_coordinates, haversine_km, load_dataset


class RouteExplorationAgent(BaseAgent):
    """Identifies optional scenic, historical, and famous stopovers along a travel corridor."""

    name = "RouteExplorationAgent"

    def __init__(self, groq_client: GroqClient, rag_pipeline: RAGPipeline) -> None:
        super().__init__(groq_client, rag_pipeline)

    def run(self, preferences: dict[str, Any], destination: str) -> dict[str, Any]:
        origin = preferences["starting_location"]
        interests = {i.lower() for i in preferences.get("interests", [])}
        c1 = get_city_coordinates(origin)
        c2 = get_city_coordinates(destination)
        attractions = load_dataset("attractions")

        stopovers: list[dict[str, Any]] = []
        if c1 and c2:
            direct_km = haversine_km(c1[0], c1[1], c2[0], c2[1])
            seen_cities: set[str] = {origin.lower(), destination.lower()}
            for a in attractions:
                city = str(a.get("city", "")).strip()
                if not city or city.lower() in seen_cities:
                    continue
                lat, lon = a.get("latitude"), a.get("longitude")
                if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
                    continue
                via_km = haversine_km(c1[0], c1[1], float(lat), float(lon)) + haversine_km(
                    float(lat), float(lon), c2[0], c2[1]
                )
                detour_km = round(via_km - direct_km, 1)
                if detour_km <= max(120.0, direct_km * 0.25):
                    seen_cities.add(city.lower())
                    tags = {str(t).lower() for t in a.get("tags", [])}
                    interest_match = bool(interests & tags) or any(
                        i in str(a.get("category", "")).lower() for i in interests
                    )
                    stopovers.append(
                        {
                            "city": city,
                            "state": a.get("state", ""),
                            "highlight_attraction": a.get("name"),
                            "category": a.get("category"),
                            "extra_distance_km": max(0.0, detour_km),
                            "estimated_extra_time_hours": round(max(0.5, detour_km / 50.0 + 2.0), 1),
                            "estimated_extra_budget_inr": 800 + int(a.get("entry_fee_inr_indian") or 0),
                            "interest_aligned": interest_match,
                            "optional": True,
                            "rating": a.get("rating"),
                        }
                    )

        stopovers = sorted(
            stopovers,
            key=lambda s: (1 if s["interest_aligned"] else 0, float(s.get("rating") or 0), -s["extra_distance_km"]),
            reverse=True,
        )[:5]

        rag = self._retrieve_context(f"scenic historical stopovers between {origin} and {destination}", top_k=2)
        llm_output = None
        llm_error = None
        if stopovers:
            llm_output, llm_error = self._run_llm_reasoning(
                system_prompt=(
                    "You are a Route Exploration Agent. Give concise stopover advice based on the candidates. "
                    "Return JSON with 'stopover_advice' (string) and 'recommended_stopovers' (list)."
                ),
                user_prompt=json.dumps(
                    {
                        "origin": origin,
                        "destination": destination,
                        "interests": list(interests)[:5],
                        "candidate_stopovers": [
                            {
                                "city": s["city"],
                                "highlight": s["highlight_attraction"],
                                "extra_km": s["extra_distance_km"],
                            }
                            for s in stopovers[:4]
                        ],
                    },
                    ensure_ascii=False,
                ),
                required_keys=["stopover_advice"],
            )

        return {
            "agent": self.name,
            "status": "completed",
            "origin": origin,
            "destination": destination,
            "optional_stopovers": stopovers,
            "stopover_advice": (
                llm_output.get("stopover_advice")
                if llm_output
                else (
                    f"Identified {len(stopovers)} optional corridor stopovers with minimal detour."
                    if stopovers
                    else "Direct travel recommended; no low-detour intermediate stopovers identified in dataset."
                )
            ),
            "sources": rag["sources"],
            "llm_enhanced": llm_output is not None,
            "llm_error": llm_error,
        }
