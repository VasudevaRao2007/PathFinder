"""Vehicle rental lookup service integrating RenTrip and indicative market estimates."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from config import Settings, get_settings
from services.rentals.rental_provider import RentalSearchQuery
from services.rentals.rentrip_service import RenTripService

# Indicative market ranges (strictly marked unverified; Honda/Activa removed per request)
INDICATIVE_RENTAL_RATES_INR = {
    "bicycle": {"daily_min": 150, "daily_max": 350, "example": "City Geared / Hybrid Bicycle"},
    "scooter": {"daily_min": 350, "daily_max": 600, "example": "Gearless City Scooter"},
    "bike": {"daily_min": 500, "daily_max": 1200, "example": "Commuter / Classic Motorcycle"},
    "motorcycle": {"daily_min": 800, "daily_max": 1600, "example": "Touring / Cruiser Motorcycle"},
    "car": {"daily_min": 1800, "daily_max": 3200, "example": "Compact Hatchback / Sedan (Self-Drive)"},
    "suv": {"daily_min": 2800, "daily_max": 5200, "example": "Self-Drive SUV / 7-Seater"},
    "electric_vehicle": {"daily_min": 1500, "daily_max": 3000, "example": "Electric Two-Wheeler / Compact EV"},
}


class RentalService:
    """Provides RenTrip integration plus indicative market ranges when live API is unavailable."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.rentrip = RenTripService(self.settings)

    def search_rentals(
        self,
        city: str,
        duration_days: int = 1,
        preferred_type: str = "",
        pickup_location: str = "",
        pickup_datetime: str = "",
        return_datetime: str = "",
        budget_min: float | None = None,
        budget_max: float | None = None,
        travelers: int = 1,
        special_requirements: str = "",
    ) -> dict[str, Any]:
        """Search RenTrip (API if authorized, else external redirect) and market range estimates."""
        fetched_at = datetime.now(timezone.utc).isoformat()
        cat = (preferred_type or "all").strip().lower()
        query = RentalSearchQuery(
            pickup_city=city.strip(),
            pickup_location=pickup_location.strip(),
            pickup_datetime=pickup_datetime.strip(),
            return_datetime=return_datetime.strip(),
            duration_days=max(1, duration_days),
            vehicle_category=cat,
            budget_min=budget_min,
            budget_max=budget_max,
            travelers=max(1, travelers),
            special_requirements=special_requirements.strip(),
        )
        rentrip_result = self.rentrip.search_vehicles(query)
        verified_vehicles = rentrip_result.get("vehicles") or []

        target_types = (
            [cat]
            if cat in INDICATIVE_RENTAL_RATES_INR
            else ["bike", "scooter", "car", "suv", "bicycle"]
        )

        options: list[dict[str, Any]] = []
        if verified_vehicles:
            # Use verified RenTrip listings when authorized API returns real vehicles
            options = [
                {
                    "provider": v["provider"],
                    "vehicle_name": v["vehicle_name"],
                    "vehicle_type": v["vehicle_type"],
                    "image_url": v["image_url"],
                    "estimated_daily_cost_inr": v["daily_price_inr"],
                    "estimated_cost_inr": v["total_price_inr"],
                    "price_type": "verified_provider_price",
                    "duration_days": v["duration_days"],
                    "pickup_location": v["pickup_location"] or f"{city} (RenTrip Partner Hub)",
                    "pickup_coordinates": v.get("pickup_coordinates"),
                    "deposit_requirement": v["deposit_requirement"],
                    "availability_status": v["availability_status"],
                    "is_verified": True,
                    "booking_link": v["booking_link"],
                }
                for v in verified_vehicles
            ]
        else:
            for vtype in target_types:
                rate = INDICATIVE_RENTAL_RATES_INR[vtype]
                avg_daily = round((rate["daily_min"] + rate["daily_max"]) / 2)
                total_est = avg_daily * max(1, duration_days)
                if budget_max is not None and total_est > budget_max * 1.25:
                    continue
                if budget_min is not None and total_est < budget_min * 0.5:
                    continue
                options.append(
                    {
                        "provider": "Indicative Market Range (Check RenTrip for Live Rates)",
                        "vehicle_type": vtype,
                        "example_model": rate["example"],
                        "estimated_daily_cost_inr": avg_daily,
                        "estimated_cost_inr": total_est,
                        "price_type": "estimated_market_range",
                        "duration_days": max(1, duration_days),
                        "pickup_location": pickup_location or f"{city} City Centre / Railway Station / Airport",
                        "deposit_requirement": "Unverified — confirm refundable security deposit and ID requirements directly on RenTrip.",
                        "availability_status": "unverified",
                        "is_verified": False,
                        "booking_link": rentrip_result["official_url"],
                    }
                )

        return {
            "status": "available" if verified_vehicles else "external_redirect_and_estimates",
            "city": city,
            "is_verified_live": bool(verified_vehicles),
            "rentrip": rentrip_result,
            "verified_vehicles": verified_vehicles,
            "missing_configuration": rentrip_result.get("missing_configuration", []),
            "note": rentrip_result.get("redirect_notice"),
            "options": options,
            "fetched_at": fetched_at,
        }
