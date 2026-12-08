"""Climate and Weather Analysis Agent."""

from __future__ import annotations

import json
from typing import Any

from agents.base_agent import BaseAgent, infer_season_from_date
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.weather_service import WeatherService


class ClimateAgent(BaseAgent):
    """Analyzes live forecasts and seasonal climate risks to propose indoor alternatives."""

    name = "ClimateAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        weather_service: WeatherService,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.weather_service = weather_service

    def run(self, preferences: dict[str, Any], destination: str) -> dict[str, Any]:
        start_date = preferences.get("start_date", "")
        end_date = preferences.get("end_date", "")
        season = infer_season_from_date(start_date)

        forecast = self.weather_service.get_forecast(
            city=destination, start_date=start_date, end_date=end_date
        )
        daily = forecast.get("daily_forecasts", [])
        alerts: list[dict[str, Any]] = []
        indoor_alternatives: list[str] = []

        for day in daily:
            precip = float(day.get("precipitation_mm") or 0)
            tmax = day.get("temp_max_c")
            tmin = day.get("temp_min_c")
            wind = float(day.get("wind_max_kmh") or 0)
            cond = str(day.get("condition", "")).lower()

            if precip >= 15 or "thunderstorm" in cond or "heavy rain" in cond:
                alerts.append(
                    {
                        "date": day.get("date"),
                        "severity": "warning",
                        "location": destination,
                        "title": f"Rain/Storm Alert on {day.get('date')}",
                        "summary": f"{day.get('condition')} with ~{precip} mm precipitation.",
                        "source_url": forecast.get("source_url", ""),
                    }
                )
            elif tmax is not None and float(tmax) >= 38:
                alerts.append(
                    {
                        "date": day.get("date"),
                        "severity": "advisory",
                        "location": destination,
                        "title": f"High Heat Advisory on {day.get('date')}",
                        "summary": f"Peak temperature {tmax}C; schedule outdoor sightseeing early morning/evening.",
                        "source_url": forecast.get("source_url", ""),
                    }
                )
            elif tmin is not None and float(tmin) <= 4 or "snow" in cond:
                alerts.append(
                    {
                        "date": day.get("date"),
                        "severity": "advisory",
                        "location": destination,
                        "title": f"Cold/Snow Advisory on {day.get('date')}",
                        "summary": f"Minimum {tmin}C ({day.get('condition')}); carry thermal layers and check road access.",
                        "source_url": forecast.get("source_url", ""),
                    }
                )
            if wind >= 45:
                alerts.append(
                    {
                        "date": day.get("date"),
                        "severity": "advisory",
                        "location": destination,
                        "title": f"Strong Winds on {day.get('date')}",
                        "summary": f"Wind gusts up to {wind} km/h.",
                        "source_url": forecast.get("source_url", ""),
                    }
                )

        if alerts or season in {"monsoon", "summer"}:
            indoor_alternatives = [
                f"Museums, heritage galleries, and indoor cultural centers in {destination}",
                "Covered local bazaars, handicraft emporiums, and culinary/craft workshops",
                "Midday rest / indoor dining breaks during peak heat or heavy showers",
            ]

        rag = self._retrieve_context(
            f"{season} weather climate rain heat snow travel advisory {destination}",
            top_k=2,
        )
        llm_output = None
        llm_error = None
        # Call Groq only when live forecast data or weather alerts exist
        if forecast.get("status") == "available" or alerts:
            llm_output, llm_error = self._run_llm_reasoning(
                system_prompt=(
                    "You are a Climate Agent. Analyze the seasonal context and live weather forecast concisely. "
                    "Do not invent forecast numbers. Return JSON with 'climate_summary', "
                    "'itinerary_adjustments' (list), and 'packing_tips' (list)."
                ),
                user_prompt=json.dumps(
                    {
                        "destination": destination,
                        "season": season,
                        "daily_forecasts": daily[:5],
                        "detected_alerts": alerts,
                        "context": rag["context_text"],
                    },
                    ensure_ascii=False,
                ),
                required_keys=["climate_summary", "itinerary_adjustments"],
            )

        return {
            "agent": self.name,
            "status": "completed",
            "destination": destination,
            "season": season,
            "forecast_status": forecast.get("status"),
            "forecast": forecast,
            "alerts": alerts,
            "indoor_alternatives": indoor_alternatives,
            "climate_summary": (
                llm_output.get("climate_summary")
                if llm_output
                else f"Seasonal profile for {destination} during {season} ({forecast.get('status')} live forecast)."
            ),
            "itinerary_adjustments": (
                llm_output.get("itinerary_adjustments", [])
                if llm_output
                else (
                    ["Shift outdoor visits to morning/late afternoon and use indoor alternatives during peak weather."]
                    if alerts
                    else ["Standard seasonal itinerary pacing is suitable."]
                )
            ),
            "packing_tips": llm_output.get("packing_tips", []) if llm_output else [],
            "sources": rag["sources"],
            "llm_enhanced": llm_output is not None,
            "llm_error": llm_error,
        }
