"""Itinerary Planning Agent."""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Any

from agents.base_agent import BaseAgent
from agents.route_agent import cluster_attractions_nearest_neighbor
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.dataset_loader import haversine_km
from services.travel_service import TravelService


def _is_closed_on(attraction: dict[str, Any], weekday_name: str) -> bool:
    closed = str(attraction.get("closed_on", "")).strip().lower()
    if not closed or closed in {"none", "open all days", "daily"}:
        return False
    return weekday_name.lower() in closed


class ItineraryPlanningAgent(BaseAgent):
    """Generates non-overlapping, spatially ordered day-wise itineraries."""

    name = "ItineraryPlanningAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        travel_service: TravelService,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.travel_service = travel_service

    def run(
        self,
        preferences: dict[str, Any],
        destination: str,
        accommodation_summary: str = "",
        climate_alerts: list[dict[str, Any]] | None = None,
        events: list[dict[str, Any]] | None = None,
        prefer_low_cost_activities: bool = False,
        attractions: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        duration = max(1, int(preferences.get("duration_days", 3)))
        start_dt = datetime.strptime(preferences["start_date"], "%Y-%m-%d").date()
        interests = preferences.get("interests", [])
        nationality = preferences.get("nationality", "indian")
        travelers = max(1, int(preferences.get("travelers", 1)))
        group_budget = float(
            preferences.get("effective_group_budget") or preferences.get("budget", 15000)
        )
        per_person_daily = group_budget / (duration * travelers)
        low_cost_mode = prefer_low_cost_activities or per_person_daily < 3000

        raw_attractions = list(
            attractions
            or self.travel_service.get_attractions_for_city(
                city=destination, interests=interests, limit=max(16, duration * 5)
            )
        )
        if low_cost_mode:
            fee_key = "entry_fee_inr_indian" if nationality == "indian" else "entry_fee_inr_foreigner"
            sorted_by_fee = sorted(
                raw_attractions,
                key=lambda a: (float(a.get(fee_key) or 0), -float(a.get("rating") or 0)),
            )
            free_or_low = [a for a in sorted_by_fee if float(a.get(fee_key) or 0) <= 200]
            needed_spots = max(duration * 3, 6)
            if len(free_or_low) >= min(needed_spots, duration * 2):
                raw_attractions = free_or_low[:needed_spots]
            else:
                raw_attractions = sorted_by_fee[:needed_spots]

        ordered_attractions = cluster_attractions_nearest_neighbor(raw_attractions)

        alert_dates = {str(a.get("date", ""))[:10]: a for a in (climate_alerts or []) if a.get("date")}
        events_by_date: dict[str, list[dict[str, Any]]] = {}
        for ev in events or []:
            d_key = str(ev.get("date", ""))[:10]
            if d_key:
                events_by_date.setdefault(d_key, []).append(ev)

        used_ids: set[str] = set()
        days: list[dict[str, Any]] = []

        for day_idx in range(duration):
            curr_date = start_dt + timedelta(days=day_idx)
            date_iso = curr_date.isoformat()
            weekday_name = curr_date.strftime("%A")

            # Select up to 3 attractions open on this weekday without repeating
            day_spots: list[dict[str, Any]] = []
            for atr in ordered_attractions:
                aid = str(atr.get("attraction_id", atr.get("name")))
                if aid in used_ids:
                    continue
                if _is_closed_on(atr, weekday_name):
                    continue
                day_spots.append(atr)
                used_ids.add(aid)
                if len(day_spots) == 3:
                    break

            def to_slot(atr: dict[str, Any], start_time: str, travel_min: int) -> dict[str, Any]:
                fee = (
                    atr.get("entry_fee_inr_indian")
                    if nationality == "indian"
                    else atr.get("entry_fee_inr_foreigner")
                )
                return {
                    "activity": f"Visit {atr.get('name')}",
                    "category": atr.get("category", "Sightseeing"),
                    "start_time": start_time,
                    "estimated_duration_hours": atr.get("avg_visit_duration_hours", 2.0),
                    "travel_time_minutes_from_previous": travel_min,
                    "entry_fee_per_person_inr": fee or 0,
                    "opening_hours": f"{atr.get('opening_time', '09:00')}-{atr.get('closing_time', '17:30')}",
                    "notes": atr.get("description", ""),
                }

            morning = []
            afternoon = []
            evening = []

            if len(day_spots) >= 1:
                morning.append(to_slot(day_spots[0], "09:00", 20))
            else:
                morning.append(
                    {
                        "activity": f"Leisure neighborhood heritage walk in {destination}",
                        "category": "Local Exploration",
                        "start_time": "09:00",
                        "estimated_duration_hours": 2.0,
                        "travel_time_minutes_from_previous": 15,
                        "entry_fee_per_person_inr": 0,
                    }
                )

            if len(day_spots) >= 2:
                prev_a, curr_a = (day_spots[0], day_spots[1])
                travel_min = 25
                if prev_a.get("latitude") and curr_a.get("latitude"):
                    km = haversine_km(
                        float(prev_a["latitude"]),
                        float(prev_a["longitude"]),
                        float(curr_a["latitude"]),
                        float(curr_a["longitude"]),
                    )
                    travel_min = max(10, min(90, int(round(km * 3.0))))
                afternoon.append(to_slot(curr_a, "14:00", travel_min))
            else:
                afternoon.append(
                    {
                        "activity": f"Local museum / crafts bazaar exploration in {destination}",
                        "category": "Cultural",
                        "start_time": "14:00",
                        "estimated_duration_hours": 2.0,
                        "travel_time_minutes_from_previous": 20,
                        "entry_fee_per_person_inr": 0,
                    }
                )

            day_events = events_by_date.get(date_iso, [])
            if day_events:
                for ev in day_events[:2]:
                    evening.append(
                        {
                            "activity": f"Attend {ev.get('name')}",
                            "category": ev.get("category", "Event"),
                            "start_time": "18:30",
                            "estimated_duration_hours": 2.0,
                            "travel_time_minutes_from_previous": 20,
                            "venue": ev.get("venue", destination),
                            "entry_fee_per_person_inr": ev.get("price") or 0,
                        }
                    )
            elif len(day_spots) >= 3:
                evening.append(to_slot(day_spots[2], "17:30", 20))
            else:
                evening.append(
                    {
                        "activity": f"Evening promenade & local culinary market in {destination}",
                        "category": "Food & Leisure",
                        "start_time": "18:00",
                        "estimated_duration_hours": 2.0,
                        "travel_time_minutes_from_previous": 15,
                        "entry_fee_per_person_inr": 0,
                    }
                )

            weather_note = alert_dates.get(date_iso, {}).get("summary", "")
            attraction_fees = sum(
                float(slot.get("entry_fee_per_person_inr") or 0) * travelers
                for slot in (morning + afternoon + evening)
            )
            food_and_local_pp = 600 if low_cost_mode else 1000
            food_and_local = food_and_local_pp * travelers
            daily_cost = round(attraction_fees + food_and_local, 2)

            days.append(
                {
                    "day_number": day_idx + 1,
                    "date": date_iso,
                    "weekday": weekday_name,
                    "morning": morning,
                    "afternoon": afternoon,
                    "evening": evening,
                    "food_and_rest_breaks": [
                        {"time": "12:30-13:45", "type": "Lunch & midday rest"},
                        {"time": "16:30-17:15", "type": "Tea/coffee & hydration break"},
                        {"time": "20:15-21:30", "type": "Dinner"},
                    ],
                    "accommodation": accommodation_summary or f"Stay in {destination}",
                    "events": day_events,
                    "weather_note": weather_note,
                    "daily_estimated_cost_inr": daily_cost,
                }
            )

        rag = self._retrieve_context(f"day itinerary sightseeing {destination}", city=destination, top_k=2)
        compact_days = [
            {
                "day": d["day_number"],
                "date": d["date"],
                "weekday": d["weekday"],
                "activities": [
                    s.get("activity")
                    for s in (d["morning"] + d["afternoon"] + d["evening"])
                ],
                "weather_note": d.get("weather_note", ""),
            }
            for d in days
        ]
        llm_output, llm_error = self._run_llm_reasoning(
            system_prompt=(
                "You are an Itinerary Planning Agent. Review this day-wise schedule for pacing and local tips. "
                "Return JSON with 'pacing_review' (string) and 'local_tips' (up to 4 concise strings)."
            ),
            user_prompt=json.dumps(
                {"destination": destination, "days": compact_days, "context": rag["context_text"]},
                ensure_ascii=False,
            ),
            required_keys=["pacing_review"],
        )

        return {
            "agent": self.name,
            "status": "completed",
            "destination": destination,
            "duration_days": duration,
            "days": days,
            "pacing_review": (
                llm_output.get("pacing_review")
                if llm_output
                else f"Planned {duration}-day non-overlapping itinerary in {destination} respecting weekly closure days."
            ),
            "local_tips": llm_output.get("local_tips", []) if llm_output else [],
            "sources": rag["sources"],
            "llm_enhanced": llm_output is not None,
            "llm_error": llm_error,
        }
