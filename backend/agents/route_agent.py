"""Route Optimization Agent."""

from __future__ import annotations

import json
from typing import Any

from agents.base_agent import BaseAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.dataset_loader import haversine_km
from services.transport_service import TransportService
from services.travel_service import TravelService


def cluster_attractions_nearest_neighbor(attractions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Order attractions using a greedy nearest-neighbor TSP heuristic to minimize intra-city backtracking."""
    with_coords = [
        a for a in attractions if isinstance(a.get("latitude"), (int, float)) and isinstance(a.get("longitude"), (int, float))
    ]
    without_coords = [a for a in attractions if a not in with_coords]
    if len(with_coords) <= 2:
        return with_coords + without_coords

    remaining = list(with_coords)
    ordered = [remaining.pop(0)]
    while remaining:
        curr = ordered[-1]
        nearest_idx = min(
            range(len(remaining)),
            key=lambda i: haversine_km(
                float(curr["latitude"]),
                float(curr["longitude"]),
                float(remaining[i]["latitude"]),
                float(remaining[i]["longitude"]),
            ),
        )
        ordered.append(remaining.pop(nearest_idx))
    return ordered + without_coords


class RouteOptimizationAgent(BaseAgent):
    """Compares intercity transport modes and optimizes intra-city attraction routing."""

    name = "RouteOptimizationAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        transport_service: TransportService,
        travel_service: TravelService,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.transport_service = transport_service
        self.travel_service = travel_service

    def run(
        self,
        preferences: dict[str, Any],
        destination: str,
        attractions: list[dict[str, Any]] | None = None,
        transport_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        origin = preferences["starting_location"]
        travel_date = preferences["start_date"]
        travelers = int(preferences.get("travelers", 1))
        pref_modes = preferences.get("transport_preferences") or []

        route_metrics = self.travel_service.estimate_route_distance_and_time(origin, destination)
        resolved_transport = transport_data or self.transport_service.search_transport(
            origin=origin, destination=destination, travel_date=travel_date, travelers=travelers
        )
        options = resolved_transport.get("options", [])

        # Add road / car / taxi comparison based on distance estimate
        dist_km = route_metrics.get("distance_km")
        drive_hrs = route_metrics.get("estimated_drive_hours")
        mode_comparisons: list[dict[str, Any]] = []
        for mode in ("flight", "train", "bus"):
            mode_opts = [o for o in options if o.get("mode") == mode]
            if mode_opts:
                best = min(mode_opts, key=lambda x: float(x.get("estimated_price_inr") or 999999))
                mode_comparisons.append(
                    {
                        "mode": mode,
                        "provider": best.get("provider"),
                        "estimated_duration_minutes": best.get("duration_minutes"),
                        "estimated_cost_per_person_inr": best.get("estimated_price_inr"),
                        "stops": best.get("stops", 0),
                        "convenience_score": 9 if mode == "flight" else (8 if mode == "train" else 6),
                        "preferred_by_user": mode in pref_modes,
                        "price_type": best.get("price_type", "estimated"),
                    }
                )

        if dist_km is not None and drive_hrs is not None:
            est_car_cost = round(dist_km * 14)
            mode_comparisons.append(
                {
                    "mode": "car_or_taxi",
                    "provider": "Private Car / Intercity Taxi (Estimated)",
                    "estimated_duration_minutes": int(round(drive_hrs * 60)),
                    "estimated_cost_per_person_inr": round(est_car_cost / max(1, travelers)),
                    "distance_km": dist_km,
                    "stops": 0,
                    "convenience_score": 8 if dist_km <= 450 else 5,
                    "preferred_by_user": "car" in pref_modes or "taxi" in pref_modes,
                    "price_type": "estimated_per_km_rate",
                }
            )

        def rank_key(m: dict[str, Any]) -> tuple[int, float]:
            pref_bonus = 1 if m.get("preferred_by_user") else 0
            dur = float(m.get("estimated_duration_minutes") or 9999)
            cost = float(m.get("estimated_cost_per_person_inr") or 99999)
            return (-pref_bonus, dur * 0.4 + cost * 0.05)

        ranked_modes = sorted(mode_comparisons, key=rank_key)
        ordered_attractions = cluster_attractions_nearest_neighbor(
            attractions or self.travel_service.get_attractions_for_city(destination, limit=12)
        )

        rag = self._retrieve_context(f"intercity transport routes {origin} to {destination}", top_k=2)
        llm_output, llm_error = self._run_llm_reasoning(
            system_prompt=(
                "You are a Route Optimization Agent. Compare available transport modes concisely. "
                "Return JSON with 'recommended_mode', 'comparison_summary', and 'transfer_tips' (list)."
            ),
            user_prompt=json.dumps(
                {
                    "origin": origin,
                    "destination": destination,
                    "distance_km": route_metrics.get("distance_km"),
                    "mode_comparisons": ranked_modes[:4],
                    "user_transport_preferences": pref_modes,
                    "context": rag["context_text"],
                },
                ensure_ascii=False,
            ),
            required_keys=["recommended_mode", "comparison_summary"],
        )

        recommended_mode = (
            llm_output["recommended_mode"]
            if llm_output
            else (ranked_modes[0]["mode"] if ranked_modes else "train")
        )
        return {
            "agent": self.name,
            "status": "completed",
            "origin": origin,
            "destination": destination,
            "route_distance": route_metrics,
            "mode_comparisons": ranked_modes,
            "recommended_mode": recommended_mode,
            "comparison_summary": (
                llm_output.get("comparison_summary")
                if llm_output
                else f"Evaluated {len(ranked_modes)} transport modes between {origin} and {destination}."
            ),
            "transfer_tips": llm_output.get("transfer_tips", []) if llm_output else [],
            "optimized_attraction_order": [
                {
                    "name": a.get("name"),
                    "category": a.get("category"),
                    "latitude": a.get("latitude"),
                    "longitude": a.get("longitude"),
                }
                for a in ordered_attractions
            ],
            "sources": rag["sources"],
            "llm_enhanced": llm_output is not None,
            "llm_error": llm_error,
        }
