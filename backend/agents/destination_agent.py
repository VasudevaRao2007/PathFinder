"""Destination Recommendation Agent."""

from __future__ import annotations

import json
from typing import Any

from agents.base_agent import BaseAgent, infer_season_from_date
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.travel_service import TravelService


class DestinationRecommendationAgent(BaseAgent):
    """Recommends destinations matching budget, duration, season, travel type, and interests."""

    name = "DestinationRecommendationAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        travel_service: TravelService,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.travel_service = travel_service

    def run(self, preferences: dict[str, Any]) -> dict[str, Any]:
        season = infer_season_from_date(preferences.get("start_date", ""))
        interests = preferences.get("interests", [])
        travel_type = preferences.get("travel_type", "leisure")
        duration = int(preferences.get("duration_days", 3))
        budget = float(preferences.get("budget", 15000))
        travelers = int(preferences.get("travelers", 1))
        origin = preferences.get("starting_location", "")
        accessibility = preferences.get("accessibility_needs", "")
        requested_dest = preferences.get("destination", "").strip()

        candidates = self.travel_service.get_candidate_destinations(
            interests=interests, travel_type=travel_type, limit=8
        )
        if requested_dest:
            matching = [c for c in candidates if requested_dest.lower() in c["city"].lower()]
            if not matching:
                attractions = self.travel_service.get_attractions_for_city(requested_dest, interests=interests)
                candidates = [
                    {
                        "city": requested_dest,
                        "state": attractions[0]["state"] if attractions else "",
                        "country": "India",
                        "attraction_count": len(attractions),
                        "top_attractions": [a["name"] for a in attractions[:5]],
                        "best_seasons": sorted({a.get("best_season", "") for a in attractions if a.get("best_season")}),
                        "avg_rating": round(
                            sum(float(a.get("rating") or 4.0) for a in attractions) / max(1, len(attractions)), 2
                        )
                        if attractions
                        else 4.2,
                        "estimated_hotel_per_night_inr": 2800,
                        "match_score": 100.0,
                    }
                ] + candidates[:4]

        rag_query = f"Destinations for {travel_type} trip in {season} with interests {', '.join(interests[:5])} {requested_dest}"
        retrieval = self._retrieve_context(rag_query, city=requested_dest or None, top_k=3)

        recommendations = []
        for c in candidates[:5]:
            est_daily_pp = max(2000, int(c["estimated_hotel_per_night_inr"] * 0.7 + 1500))
            est_total = est_daily_pp * duration * travelers
            reasons = [
                f"Matches {travel_type} travel style with {c['attraction_count']} catalogued attractions",
                f"Average attraction rating {c['avg_rating']}/5",
            ]
            if c.get("best_seasons"):
                reasons.append(f"Typical best season: {', '.join(c['best_seasons'])}")
            if accessibility:
                reasons.append(f"Review venue accessibility notes for: {accessibility}")
            recommendations.append(
                {
                    "city": c["city"],
                    "state": c["state"],
                    "country": c["country"],
                    "description": f"{c['city']} ({c['state']}) offers highlights such as {', '.join(c['top_attractions'][:3])}.",
                    "top_attractions": c["top_attractions"],
                    "estimated_expense_inr": est_total,
                    "price_type": "estimated",
                    "within_budget": est_total <= budget,
                    "recommendation_reasons": reasons,
                    "best_seasons": c.get("best_seasons", []),
                }
            )

        # Only invoke Groq LLM when destination was not explicitly chosen by the user
        llm_output = None
        llm_error = None
        if not requested_dest:
            compact_candidates = [
                {
                    "city": r["city"],
                    "state": r["state"],
                    "top_attractions": r["top_attractions"][:3],
                    "estimated_expense_inr": r["estimated_expense_inr"],
                    "within_budget": r["within_budget"],
                    "best_seasons": r["best_seasons"][:2],
                }
                for r in recommendations[:3]
            ]
            llm_output, llm_error = self._run_llm_reasoning(
                system_prompt=(
                    "You are a Destination Recommendation Agent. Pick the best city from candidates and enrich "
                    "concise descriptions/reasons. Return JSON with 'selected_destination' and 'recommendations' "
                    "(list of {city, description, recommendation_reasons})."
                ),
                user_prompt=json.dumps(
                    {
                        "origin": origin,
                        "season": season,
                        "duration_days": duration,
                        "budget": budget,
                        "travel_type": travel_type,
                        "interests": interests[:6],
                        "candidates": compact_candidates,
                        "context": retrieval["context_text"],
                    },
                    ensure_ascii=False,
                ),
                required_keys=["recommendations", "selected_destination"],
            )

        selected = requested_dest or (recommendations[0]["city"] if recommendations else "Jaipur")
        if llm_output and isinstance(llm_output.get("recommendations"), list):
            llm_by_city = {
                str(r.get("city", "")).lower(): r
                for r in llm_output["recommendations"]
                if isinstance(r, dict)
            }
            for rec in recommendations:
                enriched = llm_by_city.get(rec["city"].lower())
                if enriched:
                    if enriched.get("description"):
                        rec["description"] = enriched["description"]
                    if isinstance(enriched.get("recommendation_reasons"), list):
                        rec["recommendation_reasons"] = enriched["recommendation_reasons"]
                    if enriched.get("accessibility_notes"):
                        rec["accessibility_notes"] = enriched["accessibility_notes"]
            if not requested_dest and llm_output.get("selected_destination"):
                selected = str(llm_output["selected_destination"])

        return {
            "agent": self.name,
            "status": "completed",
            "season": season,
            "selected_destination": selected,
            "recommendations": recommendations,
            "sources": retrieval["sources"],
            "llm_enhanced": llm_output is not None,
            "llm_error": llm_error,
        }
