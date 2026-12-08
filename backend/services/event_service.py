"""Event discovery service (Ticketmaster / Eventbrite APIs + date-validated local experiences)."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import requests

from config import Settings, get_settings

logger = logging.getLogger("travel_planner.event_service")


class EventService:
    """Discovers live events strictly within user travel dates without fabricating events."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def search_events(
        self,
        city: str,
        start_date: str,
        end_date: str,
        categories: list[str] | None = None,
    ) -> dict[str, Any]:
        """Query configured event APIs strictly between start_date and end_date."""
        fetched_at = datetime.now(timezone.utc).isoformat()
        events: list[dict[str, Any]] = []
        providers_checked: list[str] = []

        if self.settings.ticketmaster_api_key:
            providers_checked.append("Ticketmaster")
            try:
                resp = requests.get(
                    "https://app.ticketmaster.com/discovery/v2/events.json",
                    params={
                        "apikey": self.settings.ticketmaster_api_key,
                        "city": city,
                        "startDateTime": f"{start_date}T00:00:00Z",
                        "endDateTime": f"{end_date}T23:59:59Z",
                        "size": 10,
                    },
                    timeout=self.settings.external_api_timeout_seconds,
                )
                if resp.status_code == 200:
                    embedded = resp.json().get("_embedded", {})
                    for ev in embedded.get("events", []):
                        dates = ev.get("dates", {}).get("start", {})
                        ev_date = dates.get("localDate", "")
                        if ev_date and start_date <= ev_date <= end_date:
                            venues = ev.get("_embedded", {}).get("venues", [{}])
                            price_ranges = ev.get("priceRanges", [{}])
                            events.append(
                                {
                                    "name": ev.get("name", ""),
                                    "category": ((ev.get("classifications") or [{}])[0].get("segment") or {}).get("name", "Event"),
                                    "venue": venues[0].get("name", "") if venues else "",
                                    "date": ev_date,
                                    "price": price_ranges[0].get("min") if price_ranges else None,
                                    "currency": price_ranges[0].get("currency", "") if price_ranges else "",
                                    "official_link": ev.get("url", ""),
                                    "is_verified": True,
                                    "source": "Ticketmaster Discovery API",
                                }
                            )
            except requests.RequestException as exc:
                logger.info("Ticketmaster API unavailable: %s", type(exc).__name__)

        if self.settings.eventbrite_token:
            providers_checked.append("Eventbrite")
            try:
                resp = requests.get(
                    "https://www.eventbriteapi.com/v3/events/search/",
                    headers={"Authorization": f"Bearer {self.settings.eventbrite_token}"},
                    params={
                        "location.address": city,
                        "start_date.range_start": f"{start_date}T00:00:00Z",
                        "start_date.range_end": f"{end_date}T23:59:59Z",
                    },
                    timeout=self.settings.external_api_timeout_seconds,
                )
                if resp.status_code == 200:
                    for ev in (resp.json().get("events") or [])[:10]:
                        ev_date = (ev.get("start", {}).get("local") or "")[:10]
                        if ev_date and start_date <= ev_date <= end_date:
                            events.append(
                                {
                                    "name": (ev.get("name") or {}).get("text", ""),
                                    "category": "Local Event",
                                    "venue": city,
                                    "date": ev_date,
                                    "price": None,
                                    "official_link": ev.get("url", ""),
                                    "is_verified": True,
                                    "source": "Eventbrite API",
                                }
                            )
            except requests.RequestException as exc:
                logger.info("Eventbrite API unavailable: %s", type(exc).__name__)

        if not providers_checked:
            return {
                "status": "unavailable",
                "city": city,
                "start_date": start_date,
                "end_date": end_date,
                "events": [],
                "is_verified_live": False,
                "missing_configuration": ["TICKETMASTER_API_KEY", "EVENTBRITE_TOKEN"],
                "reason": (
                    "No live event provider API key is configured (TICKETMASTER_API_KEY or EVENTBRITE_TOKEN). "
                    "No events were fabricated."
                ),
                "fetched_at": fetched_at,
            }

        return {
            "status": "available" if events else "none_found",
            "city": city,
            "start_date": start_date,
            "end_date": end_date,
            "providers_checked": providers_checked,
            "events": events,
            "is_verified_live": True,
            "fetched_at": fetched_at,
        }
