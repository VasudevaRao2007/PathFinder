"""Weather data service using Open-Meteo (keyless) and optional OpenWeatherMap API."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

import requests

from config import Settings, get_settings

logger = logging.getLogger("travel_planner.weather_service")

WMO_WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


class WeatherService:
    """Fetches real weather forecasts and alerts from reliable external weather providers."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def _geocode_open_meteo(self, city: str) -> dict[str, Any] | None:
        resp = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "en", "format": "json"},
            timeout=self.settings.external_api_timeout_seconds,
        )
        resp.raise_for_status()
        results = resp.json().get("results") or []
        return results[0] if results else None

    def get_forecast(self, city: str, start_date: str = "", end_date: str = "") -> dict[str, Any]:
        """Fetch live forecast via Open-Meteo (or OpenWeatherMap fallback); return clear unavailable status on error."""
        fetched_at = datetime.now(timezone.utc).isoformat()
        if not city or not city.strip():
            return {
                "status": "unavailable",
                "location": city,
                "reason": "Destination city is required for weather lookup.",
                "daily_forecasts": [],
                "fetched_at": fetched_at,
            }

        # Primary: Open-Meteo (free, official meteorological data, no key required)
        try:
            geo = self._geocode_open_meteo(city.strip())
            if geo:
                params: dict[str, Any] = {
                    "latitude": geo["latitude"],
                    "longitude": geo["longitude"],
                    "daily": "weathercode,temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max",
                    "timezone": "auto",
                }
                if start_date and end_date:
                    params["start_date"] = start_date
                    params["end_date"] = end_date
                resp = requests.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params=params,
                    timeout=self.settings.external_api_timeout_seconds,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    daily = data.get("daily") or {}
                    dates = daily.get("time") or []
                    forecasts = []
                    for i, d_str in enumerate(dates):
                        code = (daily.get("weathercode") or [None])[i]
                        forecasts.append(
                            {
                                "date": d_str,
                                "condition": WMO_WEATHER_CODES.get(code, f"WMO code {code}"),
                                "weather_code": code,
                                "temp_max_c": (daily.get("temperature_2m_max") or [None])[i],
                                "temp_min_c": (daily.get("temperature_2m_min") or [None])[i],
                                "precipitation_mm": (daily.get("precipitation_sum") or [None])[i],
                                "wind_max_kmh": (daily.get("windspeed_10m_max") or [None])[i],
                            }
                        )
                    return {
                        "status": "available",
                        "is_verified_live": True,
                        "provider": "Open-Meteo",
                        "source_url": "https://api.open-meteo.com/v1/forecast",
                        "location": f"{geo.get('name', city)}, {geo.get('country', '')}".strip(", "),
                        "latitude": geo["latitude"],
                        "longitude": geo["longitude"],
                        "daily_forecasts": forecasts,
                        "fetched_at": fetched_at,
                    }
        except requests.RequestException as exc:
            logger.info("Open-Meteo unavailable for %s: %s", city, type(exc).__name__)

        # Optional secondary: OpenWeatherMap if API key configured
        if self.settings.openweather_api_key:
            try:
                resp = requests.get(
                    "https://api.openweathermap.org/data/2.5/forecast",
                    params={
                        "q": city.strip(),
                        "appid": self.settings.openweather_api_key,
                        "units": "metric",
                    },
                    timeout=self.settings.external_api_timeout_seconds,
                )
                if resp.status_code == 200:
                    raw = resp.json()
                    forecasts = [
                        {
                            "date": item.get("dt_txt", ""),
                            "condition": (item.get("weather") or [{}])[0].get("description", ""),
                            "temp_max_c": item.get("main", {}).get("temp_max"),
                            "temp_min_c": item.get("main", {}).get("temp_min"),
                            "wind_max_kmh": round(float(item.get("wind", {}).get("speed", 0)) * 3.6, 1),
                        }
                        for item in (raw.get("list") or [])[:16]
                    ]
                    return {
                        "status": "available",
                        "is_verified_live": True,
                        "provider": "OpenWeatherMap",
                        "source_url": "https://api.openweathermap.org/data/2.5/forecast",
                        "location": city,
                        "daily_forecasts": forecasts,
                        "fetched_at": fetched_at,
                    }
            except requests.RequestException as exc:
                logger.info("OpenWeatherMap unavailable for %s: %s", city, type(exc).__name__)

        return {
            "status": "unavailable",
            "is_verified_live": False,
            "provider": None,
            "location": city,
            "daily_forecasts": [],
            "reason": (
                "Live weather API is currently unreachable or dates are outside the 16-day forecast window. "
                "Configure OPENWEATHER_API_KEY or ensure outbound access to api.open-meteo.com."
            ),
            "fetched_at": fetched_at,
        }
