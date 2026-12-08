"""Hotel details and accommodation search service."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from config import Settings, get_settings
from services.dataset_loader import load_dataset


CATEGORY_MAP = {
    "budget": {"Budget", "Hostel"},
    "standard": {"Mid-Range", "Standard", "Boutique"},
    "premium": {"Luxury", "Premium", "Heritage", "Resort"},
    "family": {"Mid-Range", "Resort", "Luxury"},
    "group": {"Hostel", "Mid-Range", "Resort"},
}


class HotelService:
    """Retrieves hotel options from dataset inventory and optional configured hotel APIs."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def search_hotels(
        self,
        city: str,
        category: str = "standard",
        max_price_per_night: float | None = None,
        limit: int = 8,
    ) -> dict[str, Any]:
        """Search hotels in city matching category and budget ceiling."""
        fetched_at = datetime.now(timezone.utc).isoformat()
        city_norm = city.strip().lower()
        hotels = load_dataset("hotels")

        city_matches = [h for h in hotels if city_norm in str(h.get("city", "")).lower()]
        if not city_matches:
            return {
                "status": "unavailable",
                "city": city,
                "hotels": [],
                "is_verified_live": False,
                "missing_live_configuration": [] if self.settings.rapidapi_key else ["RAPIDAPI_KEY"],
                "reason": f"No hotel records found for '{city}' in local dataset and no live hotel API is configured.",
                "fetched_at": fetched_at,
            }

        cat_key = category.strip().lower()
        preferred_cats = CATEGORY_MAP.get(cat_key, set())

        def score_hotel(h: dict[str, Any]) -> tuple[int, int, float, float]:
            cat_hit = 1 if h.get("category") in preferred_cats else 0
            price = float(h.get("total_price_per_night_inr") or 0)
            within_budget = 1 if (max_price_per_night is None or price <= max_price_per_night) else 0
            rating = float(h.get("guest_rating") or 0)
            # Prioritize staying within max_price_per_night first, then category fit, then rating / lower price
            return (within_budget, cat_hit, rating, -price)

        sorted_matches = sorted(city_matches, key=score_hotel, reverse=True)[:limit]
        formatted = []
        for h in sorted_matches:
            formatted.append(
                {
                    "hotel_id": h["hotel_id"],
                    "name": h["name"],
                    "brand": h.get("brand", ""),
                    "category": h.get("category", ""),
                    "star_rating": h.get("star_rating"),
                    "address": f"{h.get('area', '')}, {h.get('city', '')}, {h.get('state', '')}".strip(", "),
                    "latitude": h.get("latitude"),
                    "longitude": h.get("longitude"),
                    "images": [],
                    "guest_rating": h.get("guest_rating"),
                    "review_count": h.get("review_count"),
                    "amenities": h.get("amenities", []),
                    "room_types": h.get("room_types", []),
                    "max_guests_per_room": h.get("max_guests_per_room"),
                    "check_in_time": h.get("check_in_time", "14:00"),
                    "check_out_time": h.get("check_out_time", "12:00"),
                    "price_per_night_inr": h.get("price_per_night_inr"),
                    "total_price_per_night_inr": h.get("total_price_per_night_inr"),
                    "price_type": "estimated_from_modelled_dataset",
                    "breakfast_included": h.get("breakfast_included", False),
                    "free_cancellation": h.get("free_cancellation", False),
                    "distance_to_city_center_km": h.get("distance_to_city_center_km"),
                    "nearest_airport_code": h.get("nearest_airport_code"),
                    "distance_to_airport_km": h.get("distance_to_airport_km"),
                    "nearest_railway_code": h.get("nearest_railway_code"),
                    "distance_to_railway_km": h.get("distance_to_railway_km"),
                    "official_booking_link": "https://www.booking.com/",
                    "booking_platforms": h.get("booking_platforms", []),
                    "is_verified": False,
                    "source": "India Travel Modelled Dataset (hotels.json)",
                    "note": "Modelled property & indicative nightly rate; verify availability & exact address before booking.",
                }
            )

        return {
            "status": "available",
            "city": city,
            "hotels": formatted,
            "is_verified_live": False,
            "missing_live_configuration": [] if self.settings.rapidapi_key else ["RAPIDAPI_KEY"],
            "fetched_at": fetched_at,
        }
