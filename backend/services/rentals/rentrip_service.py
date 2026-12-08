"""RenTrip (https://www.rentrip.in/) rental provider integration with honest external redirect fallback."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import requests

from config import Settings, get_settings
from services.rentals.rental_normalizer import normalize_provider_vehicle
from services.rentals.rental_provider import RentalProvider, RentalSearchQuery

logger = logging.getLogger("travel_planner.rentrip")

RENTRIP_OFFICIAL_URL = "https://www.rentrip.in/"

# Known Indian cities served by RenTrip (verified from RenTrip public platform coverage)
RENTRIP_KNOWN_CITIES = {
    "agartala",
    "agra",
    "ahmedabad",
    "ajmer",
    "amritsar",
    "aurangabad",
    "ayodhya",
    "bangalore",
    "bengaluru",
    "bhopal",
    "bhubaneswar",
    "chandigarh",
    "chennai",
    "coimbatore",
    "dehradun",
    "delhi",
    "new delhi",
    "dharamshala",
    "gangtok",
    "goa",
    "gurgaon",
    "gurugram",
    "guwahati",
    "haridwar",
    "hyderabad",
    "indore",
    "jaipur",
    "jaisalmer",
    "jammu",
    "jodhpur",
    "kanpur",
    "kochi",
    "kolkata",
    "kota",
    "leh",
    "lucknow",
    "ludhiana",
    "madurai",
    "manali",
    "mangalore",
    "mumbai",
    "mussoorie",
    "mysore",
    "mysuru",
    "nagpur",
    "nainital",
    "nashik",
    "noida",
    "ooty",
    "panaji",
    "patna",
    "pondicherry",
    "puducherry",
    "pune",
    "pushkar",
    "raipur",
    "rajkot",
    "ranchi",
    "rishikesh",
    "shimla",
    "shillong",
    "siliguri",
    "srinagar",
    "surat",
    "thiruvananthapuram",
    "tirupati",
    "udaipur",
    "ujjain",
    "vadodara",
    "varanasi",
    "vijayawada",
    "visakhapatnam",
}

RENTRIP_CATEGORIES = ["bike", "scooter", "car", "suv", "bicycle"]


class RenTripService(RentalProvider):
    """Integrates RenTrip via authorized partner API (if configured) or official external redirect."""

    provider_name = "RenTrip"
    official_url = RENTRIP_OFFICIAL_URL

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def is_api_configured(self) -> bool:
        """Return True only if authorized RenTrip partner API credentials and base URL are set."""
        return bool(self.settings.rentrip_api_key and self.settings.rentrip_api_base_url)

    def is_city_supported(self, city: str) -> bool:
        """Check whether city matches RenTrip's known Indian city network."""
        c_norm = (city or "").strip().lower()
        if not c_norm:
            return False
        return c_norm in RENTRIP_KNOWN_CITIES or any(known in c_norm for known in RENTRIP_KNOWN_CITIES)

    def search_vehicles(self, query: RentalSearchQuery) -> dict[str, Any]:
        """Query authorized RenTrip partner API if configured; otherwise return external booking redirect."""
        fetched_at = datetime.now(timezone.utc).isoformat()
        city_supported = self.is_city_supported(query.pickup_city)

        common_meta = {
            "provider": self.provider_name,
            "official_url": self.official_url,
            "pickup_city": query.pickup_city,
            "pickup_location": query.pickup_location,
            "pickup_datetime": query.pickup_datetime,
            "return_datetime": query.return_datetime,
            "duration_days": query.duration_days,
            "vehicle_category": query.vehicle_category,
            "city_supported": city_supported,
            "supported_categories": RENTRIP_CATEGORIES,
            "rental_requirements": [
                "Valid original Driving Licence (for motorized bikes, scooters, cars & SUVs; IDP for foreign nationals)",
                "Government-issued Photo ID (Aadhaar, Passport, Voter ID, or PAN)",
                "Minimum renter age typically 21+ (check vehicle rules on RenTrip)",
                "Refundable security deposit as per local RenTrip partner terms",
            ],
            "fetched_at": fetched_at,
        }

        # Official partner API path (only active when explicitly authorized & configured)
        if self.is_api_configured():
            try:
                endpoint = f"{self.settings.rentrip_api_base_url.rstrip('/')}/vehicles/search"
                resp = requests.get(
                    endpoint,
                    headers={
                        "Authorization": f"Bearer {self.settings.rentrip_api_key}",
                        "Accept": "application/json",
                    },
                    params={
                        "city": query.pickup_city,
                        "pickup_location": query.pickup_location,
                        "pickup_datetime": query.pickup_datetime,
                        "return_datetime": query.return_datetime,
                        "category": query.vehicle_category,
                        "budget_min": query.budget_min,
                        "budget_max": query.budget_max,
                    },
                    timeout=self.settings.external_api_timeout_seconds,
                )
                if resp.status_code == 200:
                    payload = resp.json()
                    raw_items = payload.get("vehicles") or payload.get("data") or []
                    vehicles = [
                        normalize_provider_vehicle(
                            item,
                            provider_name=self.provider_name,
                            duration_days=query.duration_days,
                            official_url=self.official_url,
                        )
                        for item in raw_items
                        if isinstance(item, dict)
                    ]
                    return {
                        **common_meta,
                        "integration_mode": "authorized_api",
                        "api_available": True,
                        "status": "available" if vehicles else "none_found",
                        "vehicles": vehicles,
                        "redirect_notice": (
                            f"Showing {len(vehicles)} verified listing(s) from RenTrip API."
                            if vehicles
                            else "No matching vehicles were returned by RenTrip for these dates."
                        ),
                    }
                logger.warning("RenTrip partner API returned HTTP %s", resp.status_code)
                api_error = f"RenTrip partner API returned HTTP {resp.status_code}."
            except requests.Timeout:
                api_error = "RenTrip partner API request timed out."
            except requests.RequestException:
                api_error = "Unable to reach RenTrip partner API."

            return {
                **common_meta,
                "integration_mode": "external_booking_redirect",
                "api_available": False,
                "status": "api_error_fallback",
                "api_error": api_error,
                "vehicles": [],
                "redirect_notice": (
                    "RenTrip live inventory could not be fetched. Use the official RenTrip website "
                    "to check vehicles and complete your booking directly."
                ),
            }

        # Standard honest fallback: RenTrip has no public self-service API
        return {
            **common_meta,
            "integration_mode": "external_booking_redirect",
            "api_available": False,
            "status": "external_redirect_only",
            "vehicles": [],
            "missing_configuration": [
                "No public RenTrip developer API is available (configure RENTRIP_API_KEY and RENTRIP_API_BASE_URL only if granted official B2B partner access)"
            ],
            "redirect_notice": (
                "RenTrip does not provide a public developer API for live inventory or in-app booking. "
                "Clicking 'Search on RenTrip' opens the official RenTrip website (https://www.rentrip.in/) "
                "where you can enter your destination, dates, and complete booking directly. "
                "PATH FINDER does not create or confirm RenTrip reservations."
            ),
        }
