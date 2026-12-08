"""Centralized deterministic budget calculation, constraint optimization, and feasibility analysis."""

from __future__ import annotations

import math
from typing import Any

DAILY_FOOD_RATES_INR = {
    "budget": 450.0,
    "standard": 700.0,
    "family": 650.0,
    "group": 550.0,
    "premium": 1350.0,
}

DAILY_LOCAL_TRANSIT_INR = {
    "budget": 150.0,
    "standard": 300.0,
    "family": 350.0,
    "group": 400.0,
    "premium": 700.0,
}

DAILY_MISC_PER_PERSON_INR = {
    "budget": 75.0,
    "standard": 125.0,
    "family": 125.0,
    "group": 100.0,
    "premium": 250.0,
}


class BudgetService:
    """Deterministic Python budget engine treating user budget as a primary constraint."""

    @staticmethod
    def _hotel_stay_cost(hotel: dict[str, Any], nights: int, travelers: int) -> tuple[float, int]:
        nightly = float(
            hotel.get("total_price_per_night_inr") or hotel.get("price_per_night_inr") or 0
        )
        max_guests = max(1, int(hotel.get("max_guests_per_room") or 2))
        rooms = max(1, math.ceil(travelers / max_guests))
        return round(nightly * nights * rooms, 2), rooms

    @staticmethod
    def _transport_roundtrip_cost(option: dict[str, Any], travelers: int) -> float:
        one_way = float(option.get("estimated_price_inr") or option.get("estimated_price") or 0)
        return round(one_way * 2 * travelers, 2)

    @staticmethod
    def _pick_transport(
        transport_options: list[dict[str, Any]],
        preferred_modes: list[str],
        travelers: int,
        prefer_cheapest: bool = False,
    ) -> dict[str, Any] | None:
        priced = [
            o
            for o in (transport_options or [])
            if isinstance(o, dict) and float(o.get("estimated_price_inr") or o.get("estimated_price") or 0) > 0
        ]
        if not priced:
            return None

        if not prefer_cheapest and preferred_modes:
            pref_set = {m.lower() for m in preferred_modes}
            matching = [o for o in priced if str(o.get("mode", "")).lower() in pref_set]
            if matching:
                return min(matching, key=lambda o: BudgetService._transport_roundtrip_cost(o, travelers))

        return min(priced, key=lambda o: BudgetService._transport_roundtrip_cost(o, travelers))

    @staticmethod
    def _pick_hotel(
        hotel_options: list[dict[str, Any]],
        nights: int,
        travelers: int,
        max_stay_budget: float | None = None,
        prefer_cheapest: bool = False,
    ) -> dict[str, Any] | None:
        priced = [
            h
            for h in (hotel_options or [])
            if isinstance(h, dict)
            and float(h.get("total_price_per_night_inr") or h.get("price_per_night_inr") or 0) > 0
        ]
        if not priced:
            return None

        if prefer_cheapest:
            return min(priced, key=lambda h: BudgetService._hotel_stay_cost(h, nights, travelers)[0])

        if max_stay_budget is not None:
            within = [
                h
                for h in priced
                if BudgetService._hotel_stay_cost(h, nights, travelers)[0] <= max_stay_budget
            ]
            if within:
                # Pick highest-rated option that still fits the allocated stay ceiling
                return max(
                    within,
                    key=lambda h: (
                        float(h.get("guest_rating") or 0),
                        -BudgetService._hotel_stay_cost(h, nights, travelers)[0],
                    ),
                )
        return min(priced, key=lambda h: BudgetService._hotel_stay_cost(h, nights, travelers)[0])

    @staticmethod
    def _compute_attraction_fees(itinerary_days: list[dict[str, Any]], travelers: int) -> float:
        total = 0.0
        for day in itinerary_days or []:
            if not isinstance(day, dict):
                continue
            for slot in (day.get("morning") or []) + (day.get("afternoon") or []) + (day.get("evening") or []):
                if not isinstance(slot, dict) or slot.get("category") == "Event":
                    continue
                total += float(slot.get("entry_fee_per_person_inr") or 0) * travelers
        return round(total, 2)

    @staticmethod
    def _build_totals(
        *,
        group_budget: float,
        duration: int,
        nights: int,
        travelers: int,
        currency: str,
        tier: str,
        transport_opt: dict[str, Any] | None,
        hotel_opt: dict[str, Any] | None,
        attraction_fees: float,
        events: list[dict[str, Any]],
        rental_options: list[dict[str, Any]],
        include_rental: bool,
        include_events: bool,
        include_contingency: bool,
    ) -> dict[str, Any]:
        # 1. Transportation
        if transport_opt:
            trans_cost = BudgetService._transport_roundtrip_cost(transport_opt, travelers)
            trans_verified = bool(transport_opt.get("verified_availability"))
            trans_status = "verified" if trans_verified else "estimated_from_dataset"
            trans_basis = (
                f"Round-trip {transport_opt.get('mode', 'transit')} ({transport_opt.get('provider', 'Carrier')}) "
                f"for {travelers} traveler(s)"
            )
            trans_source = str(transport_opt.get("source", "Transport dataset"))
        else:
            # Realistic 2nd-class rail/bus baseline when no direct route row exists
            per_person_one_way = 650.0 if tier == "budget" else 1100.0
            trans_cost = round(per_person_one_way * 2 * travelers, 2)
            trans_status = "estimated_heuristic"
            trans_basis = f"Estimated round-trip intercity rail/bus ({per_person_one_way:.0f}/way × 2 × {travelers} travelers)"
            trans_source = "Heuristic rail/bus baseline (no direct route record)"

        # 2. Accommodation
        if hotel_opt:
            accomm_cost, rooms = BudgetService._hotel_stay_cost(hotel_opt, nights, travelers)
            nightly = float(hotel_opt.get("total_price_per_night_inr") or hotel_opt.get("price_per_night_inr") or 0)
            accomm_verified = bool(hotel_opt.get("is_verified"))
            accomm_status = "verified" if accomm_verified else "estimated_from_dataset"
            accomm_basis = (
                f"{nights} night(s) × {rooms} room(s) × INR {nightly:,.0f}/night ({hotel_opt.get('name')})"
            )
            accomm_source = str(hotel_opt.get("source", "Hotels dataset"))
        else:
            nightly = 1200.0 if tier == "budget" else 2200.0
            rooms = max(1, math.ceil(travelers / 2))
            accomm_cost = round(nightly * nights * rooms, 2)
            accomm_status = "estimated_heuristic"
            accomm_basis = f"{nights} night(s) × {rooms} room(s) × INR {nightly:,.0f}/night (standard guesthouse baseline)"
            accomm_source = "Heuristic accommodation baseline"

        # 3. Food
        food_rate = DAILY_FOOD_RATES_INR.get(tier, 650.0)
        food_cost = round(food_rate * duration * travelers, 2)
        food_basis = f"{duration} day(s) × {travelers} traveler(s) × INR {food_rate:,.0f}/person/day ({tier} dining)"

        # 4. Local transportation
        local_rate = DAILY_LOCAL_TRANSIT_INR.get(tier, 250.0)
        if include_rental:
            local_rate = round(local_rate * 0.4, 2)
        local_rooms = max(1, math.ceil(travelers / 3))
        local_cost = round(local_rate * duration * local_rooms, 2)
        local_basis = f"{duration} day(s) × {local_rooms} group unit(s) × INR {local_rate:,.0f}/day (local metro/auto/cab)"

        # 5. Activities & sightseeing
        act_basis = (
            f"Entry fees for {duration}-day itinerary × {travelers} traveler(s)"
            if attraction_fees > 0
            else "Free landmarks, beaches, and public heritage sites selected"
        )

        # 6. Miscellaneous
        misc_rate = DAILY_MISC_PER_PERSON_INR.get(tier, 100.0)
        misc_cost = round(misc_rate * duration * travelers, 2)
        misc_basis = f"{duration} day(s) × {travelers} traveler(s) × INR {misc_rate:,.0f}/day (water, tips, essentials)"

        mandatory_breakdown = {
            "transportation": {
                "amount": trans_cost,
                "price_status": trans_status,
                "basis": trans_basis,
                "source": trans_source,
            },
            "accommodation": {
                "amount": accomm_cost,
                "price_status": accomm_status,
                "basis": accomm_basis,
                "source": accomm_source,
            },
            "food": {
                "amount": food_cost,
                "price_status": "estimated_heuristic",
                "basis": food_basis,
                "source": "Tiered Indian travel meal estimate",
            },
            "local_transportation": {
                "amount": local_cost,
                "price_status": "estimated_heuristic",
                "basis": local_basis,
                "source": "Local transit estimate",
            },
            "activities_sightseeing": {
                "amount": attraction_fees,
                "price_status": "estimated_from_dataset",
                "basis": act_basis,
                "source": "Attractions dataset entry fees",
            },
            "miscellaneous": {
                "amount": misc_cost,
                "price_status": "estimated_heuristic",
                "basis": misc_basis,
                "source": "Travel essentials allowance",
            },
        }
        mandatory_total = round(sum(v["amount"] for v in mandatory_breakdown.values()), 2)

        # Optional expenses tracked separately
        # Never include unverified RenTrip redirect prices unless explicitly opted into indicative estimates or verified API price exists
        rental_cost = 0.0
        rental_daily = 0.0
        rental_days = 0
        rental_status = "estimated_heuristic"
        rental_basis = "Not requested"
        if include_rental and rental_options:
            verified_opt = next((r for r in rental_options if isinstance(r, dict) and r.get("is_verified")), None)
            chosen = verified_opt or (rental_options[0] if isinstance(rental_options[0], dict) else None)
            if chosen:
                rental_days = max(1, int(chosen.get("duration_days") or duration))
                rental_daily = round(float(chosen.get("estimated_daily_cost_inr") or chosen.get("daily_price_inr") or 0), 2)
                rental_cost = round(float(chosen.get("estimated_cost_inr") or chosen.get("total_price_inr") or 0), 2)
                if chosen.get("is_verified"):
                    rental_status = "verified"
                    rental_basis = (
                        f"{chosen.get('provider', 'RenTrip')}: {rental_days} day(s) × "
                        f"INR {rental_daily:,.0f}/day = INR {rental_cost:,.0f} (verified)"
                    )
                else:
                    rental_status = "estimated_market_range"
                    rental_basis = (
                        f"Indicative {chosen.get('vehicle_type', 'vehicle')} estimate: {rental_days} day(s) × "
                        f"INR {rental_daily:,.0f}/day (not a live RenTrip quote)"
                    )

        event_cost = 0.0
        events_verified = False
        if include_events and events:
            for ev in events:
                if isinstance(ev, dict) and ev.get("price"):
                    event_cost += float(ev["price"]) * travelers
                    events_verified = events_verified or bool(ev.get("is_verified"))
            event_cost = round(event_cost, 2)

        contingency_cost = round(mandatory_total * 0.05, 2) if include_contingency else 0.0

        optional_breakdown = {
            "vehicle_rental": {
                "amount": rental_cost,
                "daily_cost": rental_daily,
                "duration_days": rental_days,
                "price_status": rental_status,
                "basis": rental_basis,
                "included": include_rental and rental_cost > 0,
            },
            "event_tickets": {
                "amount": event_cost,
                "price_status": "verified" if events_verified else "estimated_heuristic",
                "basis": f"{len(events)} scheduled event(s)" if events else "No paid events added",
                "included": include_events and event_cost > 0,
            },
            "emergency_contingency": {
                "amount": contingency_cost,
                "price_status": "estimated_heuristic",
                "basis": "5% emergency reserve" if include_contingency else "Deferred to stay within tight budget",
                "included": include_contingency,
            },
        }
        optional_total = round(sum(v["amount"] for v in optional_breakdown.values()), 2)
        grand_total = round(mandatory_total + optional_total, 2)

        # Backward-compatible category_breakdown keys expected by UI & DB
        category_breakdown = {
            "transportation": mandatory_breakdown["transportation"],
            "accommodation": mandatory_breakdown["accommodation"],
            "food": mandatory_breakdown["food"],
            "attraction_fees": mandatory_breakdown["activities_sightseeing"],
            "local_transportation": mandatory_breakdown["local_transportation"],
            "additional_expenses": {
                "amount": round(misc_cost + contingency_cost, 2),
                "price_status": "estimated_heuristic",
                "basis": f"Miscellaneous ({currency} {misc_cost:,.0f}) + Contingency ({currency} {contingency_cost:,.0f})",
                "source": "Travel essentials & optional reserve",
            },
            "vehicle_rental": optional_breakdown["vehicle_rental"],
            "event_tickets": optional_breakdown["event_tickets"],
        }

        return {
            "mandatory_breakdown": mandatory_breakdown,
            "optional_breakdown": optional_breakdown,
            "category_breakdown": category_breakdown,
            "total_mandatory_cost": mandatory_total,
            "total_optional_cost": optional_total,
            "total_estimated_budget": grand_total,
            "total_group_cost": grand_total,
            "cost_per_person": round(grand_total / max(1, travelers), 2),
            "per_person_cost": round(grand_total / max(1, travelers), 2),
            "daily_cost": round(grand_total / max(1, duration), 2),
            "daily_budget": round(grand_total / max(1, duration), 2),
            "remaining_budget": round(group_budget - grand_total, 2),
            "within_budget": grand_total <= group_budget,
        }

    def calculate_and_optimize(
        self,
        preferences: dict[str, Any],
        transport_options: list[dict[str, Any]] | None = None,
        hotel_options: list[dict[str, Any]] | None = None,
        itinerary_days: list[dict[str, Any]] | None = None,
        events: list[dict[str, Any]] | None = None,
        rental_options: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Deterministically compute and optimize a trip budget around the user's budget constraint."""
        duration = max(1, int(preferences.get("duration_days", 3)))
        nights = max(1, duration - 1)
        travelers = max(1, int(preferences.get("travelers", 1)))
        raw_budget = float(preferences.get("budget", 15000))
        budget_scope = str(preferences.get("budget_scope", "group") or "group").lower()
        group_budget = float(
            preferences.get("effective_group_budget")
            or (raw_budget if budget_scope == "group" else raw_budget * travelers)
        )
        currency = str(preferences.get("currency", "INR") or "INR")
        requested_tier = str(preferences.get("accommodation_category", "standard") or "standard").lower()
        preferred_modes = list(preferences.get("transport_preferences") or [])
        include_rental = bool(preferences.get("include_vehicle_rental", False))
        events_list = events or []
        rentals_list = rental_options or []
        t_opts = transport_options or []
        h_opts = hotel_options or []

        attraction_fees = self._compute_attraction_fees(itinerary_days or [], travelers)

        # Initial baseline using user's requested tier & preferences
        tier = requested_tier if requested_tier in DAILY_FOOD_RATES_INR else "standard"
        selected_transport = self._pick_transport(t_opts, preferred_modes, travelers, prefer_cheapest=False)
        selected_hotel = self._pick_hotel(
            h_opts, nights, travelers, max_stay_budget=group_budget * 0.45, prefer_cheapest=False
        )
        include_events = bool(events_list)
        include_contingency = True

        calc = self._build_totals(
            group_budget=group_budget,
            duration=duration,
            nights=nights,
            travelers=travelers,
            currency=currency,
            tier=tier,
            transport_opt=selected_transport,
            hotel_opt=selected_hotel,
            attraction_fees=attraction_fees,
            events=events_list,
            rental_options=rentals_list,
            include_rental=include_rental,
            include_events=include_events,
            include_contingency=include_contingency,
        )

        optimizations: list[str] = []

        # Stepwise constraint optimization if initial total exceeds user's group budget
        if not calc["within_budget"]:
            # Step A: Switch to cheapest feasible intercity transport (e.g. train/bus instead of flight)
            cheapest_transport = self._pick_transport(t_opts, [], travelers, prefer_cheapest=True)
            if cheapest_transport and cheapest_transport is not selected_transport:
                old_cost = self._transport_roundtrip_cost(selected_transport, travelers) if selected_transport else 0
                new_cost = self._transport_roundtrip_cost(cheapest_transport, travelers)
                if new_cost < old_cost:
                    selected_transport = cheapest_transport
                    optimizations.append(
                        f"Prioritized affordable {cheapest_transport.get('mode')} transport "
                        f"({cheapest_transport.get('provider')}) to reduce transit cost."
                    )
                    calc = self._build_totals(
                        group_budget=group_budget,
                        duration=duration,
                        nights=nights,
                        travelers=travelers,
                        currency=currency,
                        tier=tier,
                        transport_opt=selected_transport,
                        hotel_opt=selected_hotel,
                        attraction_fees=attraction_fees,
                        events=events_list,
                        rental_options=rentals_list,
                        include_rental=include_rental,
                        include_events=include_events,
                        include_contingency=include_contingency,
                    )

        if not calc["within_budget"]:
            # Step B: Switch to most affordable hotel/hostel stay
            cheapest_hotel = self._pick_hotel(h_opts, nights, travelers, prefer_cheapest=True)
            if cheapest_hotel and cheapest_hotel is not selected_hotel:
                old_stay = self._hotel_stay_cost(selected_hotel, nights, travelers)[0] if selected_hotel else 0
                new_stay = self._hotel_stay_cost(cheapest_hotel, nights, travelers)[0]
                if new_stay < old_stay:
                    selected_hotel = cheapest_hotel
                    optimizations.append(
                        f"Selected budget-friendly stay '{cheapest_hotel.get('name')}' "
                        f"(INR {cheapest_hotel.get('total_price_per_night_inr')}/night)."
                    )
                    calc = self._build_totals(
                        group_budget=group_budget,
                        duration=duration,
                        nights=nights,
                        travelers=travelers,
                        currency=currency,
                        tier=tier,
                        transport_opt=selected_transport,
                        hotel_opt=selected_hotel,
                        attraction_fees=attraction_fees,
                        events=events_list,
                        rental_options=rentals_list,
                        include_rental=include_rental,
                        include_events=include_events,
                        include_contingency=include_contingency,
                    )

        if not calc["within_budget"] and tier != "budget":
            # Step C: Step down dining, local transit & misc to budget tier
            tier = "budget"
            optimizations.append(
                "Adjusted dining and local transit to budget tier (local eateries & public buses/metro)."
            )
            calc = self._build_totals(
                group_budget=group_budget,
                duration=duration,
                nights=nights,
                travelers=travelers,
                currency=currency,
                tier=tier,
                transport_opt=selected_transport,
                hotel_opt=selected_hotel,
                attraction_fees=attraction_fees,
                events=events_list,
                rental_options=rentals_list,
                include_rental=include_rental,
                include_events=include_events,
                include_contingency=include_contingency,
            )

        if not calc["within_budget"] and (include_rental or include_events or include_contingency):
            # Step D: Defer optional expenses (contingency reserve / optional rental / paid events)
            if include_contingency:
                include_contingency = False
                optimizations.append("Moved 5% emergency contingency reserve to optional savings.")
            if include_rental and (calc["total_mandatory_cost"] <= group_budget):
                include_rental = False
                optimizations.append("Marked vehicle rental as optional to keep mandatory trip within budget.")
            if include_events and (calc["total_mandatory_cost"] <= group_budget):
                include_events = False
                optimizations.append("Marked paid event tickets as optional.")

            calc = self._build_totals(
                group_budget=group_budget,
                duration=duration,
                nights=nights,
                travelers=travelers,
                currency=currency,
                tier=tier,
                transport_opt=selected_transport,
                hotel_opt=selected_hotel,
                attraction_fees=attraction_fees,
                events=events_list,
                rental_options=rentals_list,
                include_rental=include_rental,
                include_events=include_events,
                include_contingency=include_contingency,
            )

        # Compute deterministic minimum feasible budget using cheapest real options
        min_calc = self._build_totals(
            group_budget=group_budget,
            duration=duration,
            nights=nights,
            travelers=travelers,
            currency=currency,
            tier="budget",
            transport_opt=self._pick_transport(t_opts, [], travelers, prefer_cheapest=True),
            hotel_opt=self._pick_hotel(h_opts, nights, travelers, prefer_cheapest=True),
            attraction_fees=0.0,
            events=[],
            rental_options=[],
            include_rental=False,
            include_events=False,
            include_contingency=False,
        )
        minimum_feasible_budget = min_calc["total_mandatory_cost"]

        insufficiency_analysis = None
        alternatives: list[str] = []
        if not calc["within_budget"]:
            shortfall = round(calc["total_estimated_budget"] - group_budget, 2)
            sorted_cats = sorted(
                calc["mandatory_breakdown"].items(),
                key=lambda kv: kv[1]["amount"],
                reverse=True,
            )
            drivers = [
                f"{k.replace('_', ' ').title()}: {currency} {v['amount']:,.0f}"
                for k, v in sorted_cats[:3]
                if v["amount"] > 0
            ]
            suggested_days = max(1, duration - 1)
            alternatives = [
                f"Increase total group budget by {currency} {shortfall:,.0f} (to {currency} {calc['total_estimated_budget']:,.0f}, minimum feasible {currency} {minimum_feasible_budget:,.0f}).",
                f"Reduce trip duration from {duration} to {suggested_days} day(s) to save accommodation and meal nights."
                if duration > 1
                else "Choose a closer destination to reduce intercity transport fares.",
                "Travel by Sleeper/2S train or state bus instead of flights/cabs, and select shared hostels or homestays.",
            ]
            insufficiency_analysis = {
                "why_insufficient": (
                    f"Even after selecting the lowest available dataset rates, mandatory expenses total "
                    f"{currency} {calc['total_estimated_budget']:,.0f} for {travelers} traveler(s) over {duration} day(s), "
                    f"which exceeds your {budget_scope.replace('_', ' ')} budget ({currency} {group_budget:,.0f}) by "
                    f"{currency} {shortfall:,.0f}."
                ),
                "shortfall_inr": shortfall,
                "minimum_feasible_budget": minimum_feasible_budget,
                "primary_cost_drivers": drivers,
                "practical_reductions": alternatives,
                "recommended_action": (
                    f"Increase budget to at least {currency} {minimum_feasible_budget:,.0f} "
                    f"or shorten duration to {suggested_days} day(s)."
                    if duration > 1
                    else f"Increase budget to at least {currency} {minimum_feasible_budget:,.0f}."
                ),
            }

        scope_note = (
            f"Budget {currency} {raw_budget:,.0f} applies to the entire group of {travelers} traveler(s) (default group scope)."
            if budget_scope == "group"
            else f"Per-person budget {currency} {raw_budget:,.0f} × {travelers} traveler(s) = {currency} {group_budget:,.0f} total group budget."
        )

        status_label = "Within budget" if calc["within_budget"] else "Exceeds budget"
        budget_summary = (
            f"{status_label}: Total group cost {currency} {calc['total_group_cost']:,.0f} "
            f"({currency} {calc['per_person_cost']:,.0f}/person, {currency} {calc['daily_cost']:,.0f}/day). "
            + (
                f"Remaining budget: {currency} {calc['remaining_budget']:,.0f}."
                if calc["within_budget"]
                else f"Over budget by {currency} {abs(calc['remaining_budget']):,.0f}; minimum feasible estimate is {currency} {minimum_feasible_budget:,.0f}."
            )
        )

        return {
            "currency": currency,
            "user_budget": raw_budget,
            "budget_scope": budget_scope,
            "budget_scope_note": scope_note,
            "effective_group_budget": group_budget,
            "status_label": status_label,
            **calc,
            "minimum_feasible_budget": minimum_feasible_budget,
            "optimization_applied": optimizations,
            "insufficiency_analysis": insufficiency_analysis,
            "budget_friendly_alternatives": alternatives,
            "selected_transport": selected_transport,
            "selected_hotel": selected_hotel,
            "budget_summary": budget_summary,
            "verification_summary": (
                "All totals are calculated deterministically in Python. Dataset fares/tariffs and heuristic meal/transit "
                "estimates are separated from live API-verified prices."
            ),
        }
