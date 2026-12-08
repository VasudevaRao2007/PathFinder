"""Core travel data service: attractions, destination profiles, and OSRM/Haversine routing."""

from __future__ import annotations

import logging
from typing import Any

import requests

from config import Settings, get_settings
from services.dataset_loader import get_city_coordinates, haversine_km, load_dataset

logger = logging.getLogger("travel_planner.travel_service")


class TravelService:
    """Provides destination, attraction, and route-distance computations."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def get_attractions_for_city(
        self, city: str, interests: list[str] | None = None, limit: int = 12
    ) -> list[dict[str, Any]]:
        """Return attractions in a city ranked by interest alignment and rating."""
        c_norm = city.strip().lower()
        interest_set = {i.strip().lower() for i in (interests or []) if i.strip()}
        attractions = load_dataset("attractions")
        city_items = [a for a in attractions if c_norm in str(a.get("city", "")).lower()]

        def score(item: dict[str, Any]) -> tuple[int, float]:
            tags = {str(t).lower() for t in item.get("tags", [])}
            cat = str(item.get("category", "")).lower()
            desc = str(item.get("description", "")).lower()
            hits = sum(1 for intr in interest_set if intr in tags or intr in cat or intr in desc)
            return (hits, float(item.get("rating") or 0))

        return sorted(city_items, key=score, reverse=True)[:limit]

    def get_candidate_destinations(
        self,
        interests: list[str] | None = None,
        travel_type: str = "leisure",
        limit: int = 8,
    ) -> list[dict[str, Any]]:
        """Aggregate cities from datasets with attractions, hotels, and indicative costs."""
        attractions = load_dataset("attractions")
        hotels = load_dataset("hotels")
        interest_set = {i.strip().lower() for i in (interests or []) if i.strip()}

        by_city: dict[str, dict[str, Any]] = {}
        for a in attractions:
            city = str(a.get("city", "")).strip()
            if not city:
                continue
            entry = by_city.setdefault(
                city,
                {
                    "city": city,
                    "state": a.get("state", ""),
                    "attractions": [],
                    "categories": set(),
                    "tags": set(),
                    "best_seasons": set(),
                    "avg_rating": 0.0,
                    "interest_score": 0,
                },
            )
            entry["attractions"].append(a)
            entry["categories"].add(str(a.get("category", "")).lower())
            for t in a.get("tags", []):
                entry["tags"].add(str(t).lower())
            if a.get("best_season"):
                entry["best_seasons"].add(str(a["best_season"]))

        hotel_prices: dict[str, list[float]] = {}
        for h in hotels:
            c = str(h.get("city", "")).strip()
            if c and h.get("total_price_per_night_inr"):
                hotel_prices.setdefault(c, []).append(float(h["total_price_per_night_inr"]))

        candidates = []
        for city, info in by_city.items():
            items = sorted(info["attractions"], key=lambda x: float(x.get("rating") or 0), reverse=True)
            avg_rating = round(
                sum(float(x.get("rating") or 0) for x in items) / max(1, len(items)), 2
            )
            hits = sum(
                1
                for intr in interest_set
                if intr in info["tags"] or any(intr in cat for cat in info["categories"])
            )
            if travel_type in {"family", "family-friendly"}:
                hits += sum(1 for x in items if x.get("family_friendly"))
            prices = hotel_prices.get(city, [])
            avg_hotel = round(sum(prices) / len(prices)) if prices else 2800

            candidates.append(
                {
                    "city": city,
                    "state": info["state"],
                    "country": "India",
                    "attraction_count": len(items),
                    "top_attractions": [x["name"] for x in items[:5]],
                    "best_seasons": sorted(info["best_seasons"]),
                    "avg_rating": avg_rating,
                    "estimated_hotel_per_night_inr": avg_hotel,
                    "match_score": hits * 10 + avg_rating + min(len(items), 10) * 0.5,
                }
            )

        return sorted(candidates, key=lambda c: c["match_score"], reverse=True)[:limit]

    def estimate_route_distance_and_time(
        self, origin_city: str, dest_city: str
    ) -> dict[str, Any]:
        """Compute route distance/drive time via OSRM public API if reachable, else Haversine estimate."""
        c1 = get_city_coordinates(origin_city)
        c2 = get_city_coordinates(dest_city)
        if not c1 or not c2:
            return {
                "distance_km": None,
                "estimated_drive_hours": None,
                "source": "unavailable",
                "note": "Coordinates not found in local dataset for one or both cities.",
            }

        try:
            url = f"https://router.project-osrm.org/route/v1/driving/{c1[1]},{c1[0]};{c2[1]},{c2[0]}"
            resp = requests.get(
                url,
                params={"overview": "false"},
                timeout=min(3, self.settings.external_api_timeout_seconds),
            )
            if resp.status_code == 200:
                routes = resp.json().get("routes") or []
                if routes:
                    dist_km = round(float(routes[0]["distance"]) / 1000.0, 1)
                    dur_hrs = round(float(routes[0]["duration"]) / 3600.0, 2)
                    return {
                        "distance_km": dist_km,
                        "estimated_drive_hours": dur_hrs,
                        "source": "OSRM Driving Route API",
                        "is_verified": True,
                    }
        except requests.RequestException:
            pass

        air_km = haversine_km(c1[0], c1[1], c2[0], c2[1])
        road_est_km = round(air_km * 1.25, 1)
        drive_hrs = round(road_est_km / 52.0, 2)
        return {
            "distance_km": road_est_km,
            "straight_line_km": air_km,
            "estimated_drive_hours": drive_hrs,
            "source": "Haversine road-factor estimate (offline fallback)",
            "is_verified": False,
        }
