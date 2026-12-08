"""Central Coordinator Agent orchestrating two-phase, concurrent multi-agent travel planning."""

from __future__ import annotations

import json
import logging
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from typing import Any, Callable

from agents.accommodation_agent import AccommodationRecommendationAgent
from agents.base_agent import BaseAgent
from agents.budget_agent import BudgetPlanningAgent
from agents.climate_agent import ClimateAgent
from agents.destination_agent import DestinationRecommendationAgent
from agents.event_agent import EventDiscoveryAgent
from agents.hotel_details_agent import HotelDetailsAgent
from agents.itinerary_agent import ItineraryPlanningAgent
from agents.news_impact_agent import NewsImpactAgent
from agents.route_agent import RouteOptimizationAgent
from agents.route_exploration_agent import RouteExplorationAgent
from agents.transport_agent import TransportAvailabilityAgent
from agents.vehicle_rental_agent import VehicleRentalAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from saved_trips import SavedTripsService
from services.event_service import EventService
from services.hotel_service import HotelService
from services.news_service import NewsService
from services.rental_service import RentalService
from services.transport_service import TransportService
from services.travel_service import TravelService
from services.weather_service import WeatherService
from validators import validate_travel_preferences

logger = logging.getLogger("travel_planner.coordinator")


class CoordinatorAgent(BaseAgent):
    """Multi-agent orchestrator that runs Phase 1 essential planning and concurrent Phase 2 enrichment."""

    name = "CoordinatorAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        travel_service: TravelService | None = None,
        weather_service: WeatherService | None = None,
        news_service: NewsService | None = None,
        transport_service: TransportService | None = None,
        hotel_service: HotelService | None = None,
        event_service: EventService | None = None,
        rental_service: RentalService | None = None,
        saved_trips_service: SavedTripsService | None = None,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.travel_service = travel_service or TravelService()
        self.weather_service = weather_service or WeatherService()
        self.news_service = news_service or NewsService()
        self.transport_service = transport_service or TransportService()
        self.hotel_service = hotel_service or HotelService()
        self.event_service = event_service or EventService()
        self.rental_service = rental_service or RentalService()
        self.saved_trips_service = saved_trips_service

        # Initialize all 12 specialized agents
        self.destination_agent = DestinationRecommendationAgent(groq_client, rag_pipeline, self.travel_service)
        self.route_agent = RouteOptimizationAgent(groq_client, rag_pipeline, self.transport_service, self.travel_service)
        self.route_exploration_agent = RouteExplorationAgent(groq_client, rag_pipeline)
        self.transport_agent = TransportAvailabilityAgent(groq_client, rag_pipeline, self.transport_service)
        self.accommodation_agent = AccommodationRecommendationAgent(groq_client, rag_pipeline, self.hotel_service)
        self.hotel_details_agent = HotelDetailsAgent(groq_client, rag_pipeline, self.hotel_service)
        self.vehicle_rental_agent = VehicleRentalAgent(groq_client, rag_pipeline, self.rental_service)
        self.climate_agent = ClimateAgent(groq_client, rag_pipeline, self.weather_service)
        self.news_agent = NewsImpactAgent(groq_client, rag_pipeline, self.news_service)
        self.event_agent = EventDiscoveryAgent(groq_client, rag_pipeline, self.event_service)
        self.itinerary_agent = ItineraryPlanningAgent(groq_client, rag_pipeline, self.travel_service)
        self.budget_agent = BudgetPlanningAgent(groq_client, rag_pipeline)

    def _safe_execute(self, agent_name: str, fn: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        """Execute a specialized agent and capture unexpected failures without crashing the plan."""
        try:
            return fn()
        except Exception as exc:
            logger.exception("Agent %s failed during execution", agent_name)
            return {
                "agent": agent_name,
                "status": "failed",
                "error": f"{type(exc).__name__}: {exc}",
            }

    def _prefetch_shared_baselines(
        self, prefs: dict[str, Any], destination: str
    ) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
        """Fetch transport, hotel, and attraction baselines once per planning request."""
        duration = max(1, int(prefs.get("duration_days", 3)))
        nights = max(1, duration - 1)
        group_budget = float(prefs.get("effective_group_budget") or prefs.get("budget", 15000))
        max_nightly = round((group_budget * 0.45) / nights, 2)

        with ThreadPoolExecutor(max_workers=3) as pool:
            f_trans = pool.submit(
                self.transport_service.search_transport,
                prefs["starting_location"],
                destination,
                prefs["start_date"],
                int(prefs.get("travelers", 1)),
            )
            # Fetch up to 20 city hotels sorted with budget fit first so BudgetService sees all tiers
            f_hotel = pool.submit(
                self.hotel_service.search_hotels,
                destination,
                prefs.get("accommodation_category", "standard"),
                max_nightly,
                20,
            )
            f_attr = pool.submit(
                self.travel_service.get_attractions_for_city,
                destination,
                prefs.get("interests", []),
                max(16, duration * 5),
            )
            return f_trans.result(), f_hotel.result(), f_attr.result()

    def generate_core_plan(
        self,
        raw_preferences: dict[str, Any],
        user_id: str | None = None,
    ) -> dict[str, Any]:
        """Phase 1 Essential Planning: Destination + Core Itinerary + Budget returned fast."""
        prefs = validate_travel_preferences(raw_preferences, require_destination=False)
        execution_log: list[dict[str, str]] = []

        # 1. Destination Selection / Enrichment
        dest_result = self._safe_execute(
            "DestinationRecommendationAgent", lambda: self.destination_agent.run(prefs)
        )
        execution_log.append({"agent": "DestinationRecommendationAgent", "status": dest_result.get("status", "unknown")})
        selected_destination = prefs["destination"] or dest_result.get("selected_destination") or "Jaipur"
        prefs_with_dest = {**prefs, "destination": selected_destination}

        # 2. Shared baseline fetch (reused across itinerary & budget)
        transport_data, hotel_data, attractions = self._prefetch_shared_baselines(
            prefs_with_dest, selected_destination
        )
        hotels = hotel_data.get("hotels", [])
        top_hotel_summary = (
            f"{hotels[0]['name']} ({hotels[0].get('address', selected_destination)})"
            if hotels
            else f"Standard stay in {selected_destination}"
        )

        # 3. Core Itinerary (passes attractions so budget-aware low-cost sorting applies)
        itinerary_result = self._safe_execute(
            "ItineraryPlanningAgent",
            lambda: self.itinerary_agent.run(
                prefs_with_dest,
                selected_destination,
                accommodation_summary=top_hotel_summary,
                attractions=attractions,
            ),
        )
        execution_log.append({"agent": "ItineraryPlanningAgent", "status": itinerary_result.get("status", "unknown")})

        # 4. Budget Calculation (using shared transport/hotel baselines + rental estimate if requested)
        rental_options = []
        if prefs_with_dest.get("include_vehicle_rental"):
            rental_res = self.rental_service.search_rentals(
                city=selected_destination,
                duration_days=int(prefs_with_dest.get("rental_duration_days") or prefs_with_dest["duration_days"]),
                preferred_type=prefs_with_dest.get("vehicle_type_preference", ""),
            )
            rental_options = rental_res.get("options", [])

        budget_result = self._safe_execute(
            "BudgetPlanningAgent",
            lambda: self.budget_agent.run(
                prefs_with_dest,
                transport_options=transport_data.get("options", []),
                hotel_options=hotels,
                itinerary_days=itinerary_result.get("days", []),
                rental_options=rental_options,
            ),
        )

        # If over budget and itinerary had paid activities, optimize itinerary to free/low-cost spots and recalculate
        if (
            not budget_result.get("within_budget", True)
            and float((budget_result.get("mandatory_breakdown") or {}).get("activities_sightseeing", {}).get("amount") or 0) > 0
        ):
            itinerary_result = self._safe_execute(
                "ItineraryPlanningAgent",
                lambda: self.itinerary_agent.run(
                    prefs_with_dest,
                    selected_destination,
                    accommodation_summary=top_hotel_summary,
                    prefer_low_cost_activities=True,
                    attractions=attractions,
                ),
            )
            budget_result = self._safe_execute(
                "BudgetPlanningAgent",
                lambda: self.budget_agent.run(
                    prefs_with_dest,
                    transport_options=transport_data.get("options", []),
                    hotel_options=hotels,
                    itinerary_days=itinerary_result.get("days", []),
                    rental_options=rental_options,
                ),
            )
        execution_log.append({"agent": "BudgetPlanningAgent", "status": budget_result.get("status", "unknown")})

        conflicts: list[str] = []
        if budget_result.get("remaining_budget", 0) < 0:
            conflicts.append(
                f"Budget conflict: Estimated total ({budget_result.get('total_estimated_budget')}) exceeds "
                f"target budget ({prefs_with_dest['budget']}). Review BudgetPlanningAgent cost-saving alternatives."
            )

        core_plan: dict[str, Any] = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "phase": "core",
            "selected_destination": selected_destination,
            "preferences": prefs_with_dest,
            "executive_summary": (
                f"Core {prefs_with_dest['duration_days']}-day itinerary and budget ready for "
                f"{prefs_with_dest['starting_location']} to {selected_destination}."
            ),
            "coordinator_llm_enhanced": False,
            "coordinator_llm_error": None,
            "execution_plan": execution_log,
            "conflicts_and_resolutions": conflicts,
            "destinations": dest_result,
            "itinerary": itinerary_result,
            "budget": budget_result,
        }

        if prefs_with_dest.get("save_plan") and user_id and self.saved_trips_service is not None:
            saved = self.saved_trips_service.create_trip(
                user_id=user_id,
                payload={
                    "title": prefs_with_dest.get("trip_title")
                    or f"{prefs_with_dest['starting_location']} to {selected_destination}",
                    "preferences": prefs_with_dest,
                    "plan": core_plan,
                    "change_note": "Core plan generated by CoordinatorAgent",
                },
            )
            core_plan["saved_trip_id"] = saved["trip"]["trip_id"]

        return core_plan

    def generate_travel_plan(
        self,
        raw_preferences: dict[str, Any],
        user_id: str | None = None,
    ) -> dict[str, Any]:
        """Execute Phase 1 + concurrent Phase 2 multi-agent pipeline and optionally save."""
        prefs = validate_travel_preferences(raw_preferences, require_destination=False)
        execution_log: list[dict[str, str]] = []

        # Step 1: Destination Selection / Enrichment
        dest_result = self._safe_execute(
            "DestinationRecommendationAgent", lambda: self.destination_agent.run(prefs)
        )
        execution_log.append({"agent": "DestinationRecommendationAgent", "status": dest_result.get("status", "unknown")})
        selected_destination = (
            prefs["destination"]
            or dest_result.get("selected_destination")
            or "Jaipur"
        )
        prefs_with_dest = {**prefs, "destination": selected_destination}

        # Step 2a: Pre-fetch shared transport, hotels, and attractions ONCE
        transport_data, hotel_data, attractions = self._prefetch_shared_baselines(
            prefs_with_dest, selected_destination
        )

        # Step 2b: Execute all independent Phase 2 specialized agents CONCURRENTLY
        with ThreadPoolExecutor(max_workers=7) as pool:
            fut_route = pool.submit(
                self._safe_execute,
                "RouteOptimizationAgent",
                lambda: self.route_agent.run(
                    prefs_with_dest,
                    selected_destination,
                    attractions=attractions,
                    transport_data=transport_data,
                ),
            )
            fut_transport = pool.submit(
                self._safe_execute,
                "TransportAvailabilityAgent",
                lambda: self.transport_agent.run(
                    prefs_with_dest,
                    selected_destination,
                    transport_data=transport_data,
                ),
            )
            fut_stopover = pool.submit(
                self._safe_execute,
                "RouteExplorationAgent",
                lambda: self.route_exploration_agent.run(prefs_with_dest, selected_destination),
            )
            fut_accomm = pool.submit(
                self._safe_execute,
                "AccommodationRecommendationAgent",
                lambda: self.accommodation_agent.run(
                    prefs_with_dest,
                    selected_destination,
                    hotel_data=hotel_data,
                ),
            )
            fut_hotel_details = pool.submit(
                self._safe_execute,
                "HotelDetailsAgent",
                lambda: self.hotel_details_agent.run(
                    prefs_with_dest,
                    selected_destination,
                    hotel_data=hotel_data,
                ),
            )
            fut_rental = pool.submit(
                self._safe_execute,
                "VehicleRentalAgent",
                lambda: self.vehicle_rental_agent.run(prefs_with_dest, selected_destination),
            )
            fut_climate = pool.submit(
                self._safe_execute,
                "ClimateAgent",
                lambda: self.climate_agent.run(prefs_with_dest, selected_destination),
            )
            fut_news = pool.submit(
                self._safe_execute,
                "NewsImpactAgent",
                lambda: self.news_agent.run(prefs_with_dest, selected_destination),
            )
            fut_event = pool.submit(
                self._safe_execute,
                "EventDiscoveryAgent",
                lambda: self.event_agent.run(prefs_with_dest, selected_destination),
            )

            route_result = fut_route.result()
            transport_result = fut_transport.result()
            stopover_result = fut_stopover.result()
            accomm_result = fut_accomm.result()
            hotel_details_result = fut_hotel_details.result()
            rental_result = fut_rental.result()
            climate_result = fut_climate.result()
            news_result = fut_news.result()
            event_result = fut_event.result()

        for name, res in [
            ("RouteOptimizationAgent", route_result),
            ("TransportAvailabilityAgent", transport_result),
            ("RouteExplorationAgent", stopover_result),
            ("AccommodationRecommendationAgent", accomm_result),
            ("HotelDetailsAgent", hotel_details_result),
            ("VehicleRentalAgent", rental_result),
            ("ClimateAgent", climate_result),
            ("NewsImpactAgent", news_result),
            ("EventDiscoveryAgent", event_result),
        ]:
            execution_log.append({"agent": name, "status": res.get("status", "unknown")})

        # Step 3: Build day-wise itinerary using accommodation, climate alerts, and events
        accomm_recs = accomm_result.get("recommendations", [])
        top_hotel_summary = (
            f"{accomm_recs[0]['name']} ({accomm_recs[0].get('address', selected_destination)})"
            if accomm_recs
            else f"Standard stay in {selected_destination}"
        )
        itinerary_result = self._safe_execute(
            "ItineraryPlanningAgent",
            lambda: self.itinerary_agent.run(
                prefs_with_dest,
                selected_destination,
                accommodation_summary=top_hotel_summary,
                climate_alerts=climate_result.get("alerts", []),
                events=event_result.get("events", []),
                attractions=attractions,
            ),
        )
        execution_log.append({"agent": "ItineraryPlanningAgent", "status": itinerary_result.get("status", "unknown")})

        # Step 4: Coordinate Budget Calculation (pass full transport_data options so optimizer can switch modes)
        all_transport_options = transport_data.get("options", []) or transport_result.get("options", [])
        all_hotel_options = hotel_data.get("hotels", []) or accomm_recs
        budget_result = self._safe_execute(
            "BudgetPlanningAgent",
            lambda: self.budget_agent.run(
                prefs_with_dest,
                transport_options=all_transport_options,
                hotel_options=all_hotel_options,
                itinerary_days=itinerary_result.get("days", []),
                events=event_result.get("events", []),
                rental_options=rental_result.get("options", []),
            ),
        )
        if (
            not budget_result.get("within_budget", True)
            and float((budget_result.get("mandatory_breakdown") or {}).get("activities_sightseeing", {}).get("amount") or 0) > 0
        ):
            itinerary_result = self._safe_execute(
                "ItineraryPlanningAgent",
                lambda: self.itinerary_agent.run(
                    prefs_with_dest,
                    selected_destination,
                    accommodation_summary=top_hotel_summary,
                    climate_alerts=climate_result.get("alerts", []),
                    events=event_result.get("events", []),
                    prefer_low_cost_activities=True,
                    attractions=attractions,
                ),
            )
            budget_result = self._safe_execute(
                "BudgetPlanningAgent",
                lambda: self.budget_agent.run(
                    prefs_with_dest,
                    transport_options=all_transport_options,
                    hotel_options=all_hotel_options,
                    itinerary_days=itinerary_result.get("days", []),
                    events=event_result.get("events", []),
                    rental_options=rental_result.get("options", []),
                ),
            )
        execution_log.append({"agent": "BudgetPlanningAgent", "status": budget_result.get("status", "unknown")})

        # Step 5: Conflict Resolution & Final Consistency Validation
        conflicts_and_resolutions: list[str] = []
        if budget_result.get("remaining_budget", 0) < 0:
            conflicts_and_resolutions.append(
                f"Budget conflict: Estimated total ({budget_result.get('total_estimated_budget')}) exceeds "
                f"target budget ({prefs_with_dest['budget']}). Review BudgetPlanningAgent cost-saving alternatives."
            )
        if climate_result.get("alerts"):
            conflicts_and_resolutions.append(
                f"Weather compatibility adjustment: {len(climate_result['alerts'])} weather alert(s) detected; "
                "indoor alternatives included."
            )
        warning_news = [a for a in news_result.get("alerts", []) if a.get("severity") == "warning"]
        if warning_news:
            conflicts_and_resolutions.append(
                f"Travel disruption advisory: {len(warning_news)} warning news item(s) flagged for {selected_destination}."
            )

        if accomm_recs and transport_result.get("options"):
            check_in = accomm_recs[0].get("check_in_time", "14:00")
            conflicts_and_resolutions.append(
                f"Accommodation check-in ({check_in}) aligned with arrival day; request early bag drop if arriving earlier."
            )

        executive_summary, coord_llm_error = self._run_llm_reasoning(
            system_prompt=(
                "You are the Coordinator Agent of a multi-agent AI travel planner. Synthesize a concise 2-3 sentence "
                "executive summary highlighting trade-offs, verified vs estimated data, and advisories. "
                "Return JSON with key 'executive_summary'."
            ),
            user_prompt=json.dumps(
                {
                    "destination": selected_destination,
                    "duration_days": prefs_with_dest["duration_days"],
                    "recommended_mode": route_result.get("recommended_mode"),
                    "budget_summary": budget_result.get("budget_summary"),
                    "climate_summary": climate_result.get("climate_summary"),
                    "conflicts": conflicts_and_resolutions,
                },
                ensure_ascii=False,
            ),
            required_keys=["executive_summary"],
        )

        final_plan: dict[str, Any] = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "phase": "complete",
            "selected_destination": selected_destination,
            "preferences": prefs_with_dest,
            "executive_summary": (
                executive_summary.get("executive_summary")
                if executive_summary
                else (
                    f"Personalized {prefs_with_dest['duration_days']}-day travel plan from "
                    f"{prefs_with_dest['starting_location']} to {selected_destination} coordinated across 12 specialized agents."
                )
            ),
            "coordinator_llm_enhanced": executive_summary is not None,
            "coordinator_llm_error": coord_llm_error,
            "execution_plan": execution_log,
            "conflicts_and_resolutions": conflicts_and_resolutions,
            "destinations": dest_result,
            "route_optimization": route_result,
            "route_exploration": stopover_result,
            "transportation": transport_result,
            "accommodation": accomm_result,
            "hotel_details": hotel_details_result,
            "vehicle_rentals": rental_result,
            "climate": climate_result,
            "news_impact": news_result,
            "events": event_result,
            "itinerary": itinerary_result,
            "budget": budget_result,
        }

        saved_trip = None
        if prefs_with_dest.get("save_plan") and user_id and self.saved_trips_service is not None:
            saved_trip = self.saved_trips_service.create_trip(
                user_id=user_id,
                payload={
                    "title": prefs_with_dest.get("trip_title")
                    or f"{prefs_with_dest['starting_location']} to {selected_destination}",
                    "preferences": prefs_with_dest,
                    "plan": final_plan,
                    "change_note": "Generated by CoordinatorAgent",
                },
            )

        if saved_trip is not None:
            final_plan["saved_trip_id"] = saved_trip["trip"]["trip_id"]

        return final_plan
