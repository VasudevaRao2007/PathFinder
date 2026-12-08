"""Transportation availability service (optional Amadeus API + modelled India transport dataset)."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import requests

from config import Settings, get_settings
from services.dataset_loader import load_dataset

logger = logging.getLogger("travel_planner.transport_service")

OFFICIAL_BOOKING_LINKS = {
    "flight": "https://www.airindia.com/",
    "train": "https://www.irctc.co.in/",
    "bus": "https://www.redbus.in/",
}


class TransportService:
    """Searches transportation options without live tracking or fabricated live schedules."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def _query_amadeus_flights(
        self, origin_code: str, dest_code: str, departure_date: str, adults: int
    ) -> list[dict[str, Any]]:
        if not (self.settings.amadeus_client_id and self.settings.amadeus_client_secret):
            return []
        try:
            tok_resp = requests.post(
                "https://test.api.amadeus.com/v1/security/oauth2/token",
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.settings.amadeus_client_id,
                    "client_secret": self.settings.amadeus_client_secret,
                },
                timeout=self.settings.external_api_timeout_seconds,
            )
            if tok_resp.status_code != 200:
                return []
            access_token = tok_resp.json().get("access_token")
            if not access_token:
                return []

            search_resp = requests.get(
                "https://test.api.amadeus.com/v2/shopping/flight-offers",
                headers={"Authorization": f"Bearer {access_token}"},
                params={
                    "originLocationCode": origin_code,
                    "destinationLocationCode": dest_code,
                    "departureDate": departure_date,
                    "adults": adults,
                    "max": 5,
                },
                timeout=self.settings.external_api_timeout_seconds,
            )
            if search_resp.status_code != 200:
                return []
            offers = []
            for offer in search_resp.json().get("data", []):
                itineraries = offer.get("itineraries") or []
                first_itin = itineraries[0] if itineraries else {}
                segments = first_itin.get("segments") or []
                dep = segments[0].get("departure", {}) if segments else {}
                arr = segments[-1].get("arrival", {}) if segments else {}
                offers.append(
                    {
                        "mode": "flight",
                        "provider": ", ".join(offer.get("validatingAirlineCodes") or ["Airline"]),
                        "departure_location": dep.get("iataCode", origin_code),
                        "arrival_location": arr.get("iataCode", dest_code),
                        "departure_time": dep.get("at", ""),
                        "arrival_time": arr.get("at", ""),
                        "duration_raw": first_itin.get("duration", ""),
                        "stops": max(0, len(segments) - 1),
                        "estimated_price": float(offer.get("price", {}).get("total", 0)),
                        "currency": offer.get("price", {}).get("currency", "EUR"),
                        "verified_availability": True,
                        "availability_status": "verified_live_offer",
                        "booking_link": OFFICIAL_BOOKING_LINKS["flight"],
                        "source": "Amadeus Flight Offers API",
                    }
                )
            return offers
        except requests.RequestException as exc:
            logger.info("Amadeus API unavailable: %s", type(exc).__name__)
            return []

    def search_transport(
        self,
        origin: str,
        destination: str,
        travel_date: str = "",
        travelers: int = 1,
        modes: list[str] | None = None,
    ) -> dict[str, Any]:
        """Search flights, trains, and buses between origin and destination."""
        fetched_at = datetime.now(timezone.utc).isoformat()
        orig_norm = origin.strip().lower()
        dest_norm = destination.strip().lower()
        allowed_modes = {m.lower() for m in modes} if modes else {"flight", "train", "bus"}

        options: list[dict[str, Any]] = []

        # Dataset flights
        flights = load_dataset("flights")
        if "flight" in allowed_modes:
            matched_flights = [
                f
                for f in flights
                if orig_norm in str(f.get("source_city", "")).lower()
                and dest_norm in str(f.get("destination_city", "")).lower()
            ]
            # Fallback: flights arriving at destination if exact city pair not in 500-row sample
            if not matched_flights:
                matched_flights = [
                    f for f in flights if dest_norm in str(f.get("destination_city", "")).lower()
                ][:3]
            for f in matched_flights[:5]:
                exact_route = orig_norm in str(f.get("source_city", "")).lower()
                options.append(
                    {
                        "mode": "flight",
                        "provider": f"{f['airline']} ({f['flight_number']})",
                        "departure_location": f"{f['source_city']} ({f['source_airport_code']})",
                        "arrival_location": f"{f['destination_city']} ({f['destination_airport_code']})",
                        "departure_time": f.get("departure_time", ""),
                        "arrival_time": f.get("arrival_time", ""),
                        "duration_minutes": f.get("duration_min"),
                        "stops": f.get("stops", 0),
                        "estimated_price_inr": f.get("total_fare_inr"),
                        "price_type": "estimated_from_modelled_dataset",
                        "verified_availability": False,
                        "availability_status": "indicative_dataset_route" if exact_route else "indicative_destination_benchmark",
                        "booking_link": OFFICIAL_BOOKING_LINKS["flight"],
                        "booking_platforms": f.get("booking_platforms", []),
                        "source": "India Travel Modelled Dataset (flights.json)",
                        "note": "Indicative fare/schedule from modelled dataset; verify live availability before booking.",
                    }
                )

            # Attempt live Amadeus lookup if IATA codes are available and credentials configured
            if matched_flights and self.settings.amadeus_client_id and travel_date:
                src_iata = matched_flights[0].get("source_airport_code", "")
                dst_iata = matched_flights[0].get("destination_airport_code", "")
                if src_iata and dst_iata:
                    live_offers = self._query_amadeus_flights(src_iata, dst_iata, travel_date, travelers)
                    options = live_offers + options

        # Dataset trains
        if "train" in allowed_modes:
            trains = load_dataset("trains")
            matched_trains = [
                t
                for t in trains
                if orig_norm in str(t.get("source_city", "")).lower()
                and dest_norm in str(t.get("destination_city", "")).lower()
            ]
            if not matched_trains:
                matched_trains = [
                    t for t in trains if dest_norm in str(t.get("destination_city", "")).lower()
                ][:3]
            for t in matched_trains[:5]:
                exact_route = orig_norm in str(t.get("source_city", "")).lower()
                options.append(
                    {
                        "mode": "train",
                        "provider": f"Indian Railways - {t['train_name']} ({t['train_number']})",
                        "departure_location": f"{t['source_city']} ({t['source_station_code']})",
                        "arrival_location": f"{t['destination_city']} ({t['destination_station_code']})",
                        "departure_time": t.get("departure_time", ""),
                        "arrival_time": t.get("arrival_time", ""),
                        "duration_minutes": int(round(float(t.get("duration_hours", 0)) * 60)),
                        "stops": t.get("halts", 0),
                        "estimated_price_inr": t.get("starting_fare_inr"),
                        "classes_available": t.get("classes_available", []),
                        "price_type": "estimated_from_modelled_dataset",
                        "verified_availability": False,
                        "availability_status": "indicative_dataset_route" if exact_route else "indicative_destination_benchmark",
                        "booking_link": OFFICIAL_BOOKING_LINKS["train"],
                        "booking_platforms": t.get("booking_platforms", []),
                        "source": "India Travel Modelled Dataset (trains.json)",
                        "note": "Verify real-time seat availability and schedule on IRCTC.",
                    }
                )

        # Dataset buses
        if "bus" in allowed_modes:
            buses = load_dataset("buses")
            matched_buses = [
                b
                for b in buses
                if orig_norm in str(b.get("source_city", "")).lower()
                and dest_norm in str(b.get("destination_city", "")).lower()
            ]
            if not matched_buses:
                matched_buses = [
                    b for b in buses if dest_norm in str(b.get("destination_city", "")).lower()
                ][:3]
            for b in matched_buses[:5]:
                exact_route = orig_norm in str(b.get("source_city", "")).lower()
                options.append(
                    {
                        "mode": "bus",
                        "provider": f"{b['operator']} ({b['bus_type']})",
                        "departure_location": f"{b['source_city']} - {b['boarding_point']}",
                        "arrival_location": f"{b['destination_city']} - {b['dropping_point']}",
                        "departure_time": b.get("departure_time", ""),
                        "arrival_time": b.get("arrival_time", ""),
                        "duration_minutes": int(round(float(b.get("duration_hours", 0)) * 60)),
                        "stops": 0,
                        "estimated_price_inr": b.get("fare_inr"),
                        "price_type": "estimated_from_modelled_dataset",
                        "verified_availability": False,
                        "availability_status": "indicative_dataset_route" if exact_route else "indicative_destination_benchmark",
                        "booking_link": OFFICIAL_BOOKING_LINKS["bus"],
                        "booking_platforms": b.get("booking_platforms", []),
                        "source": "India Travel Modelled Dataset (buses.json)",
                        "note": "Indicative fare/schedule from modelled dataset; live tracking is intentionally disabled.",
                    }
                )

        live_api_configured = bool(self.settings.amadeus_client_id and self.settings.amadeus_client_secret)
        return {
            "status": "available" if options else "unavailable",
            "origin": origin,
            "destination": destination,
            "live_tracking_supported": False,
            "live_api_configured": live_api_configured,
            "missing_live_configuration": [] if live_api_configured else ["AMADEUS_CLIENT_ID", "AMADEUS_CLIENT_SECRET"],
            "options": options,
            "fetched_at": fetched_at,
        }
