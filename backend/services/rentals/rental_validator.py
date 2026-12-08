"""Validation helpers for interactive vehicle rental searches."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from services.rentals.rental_provider import RentalSearchQuery
from validators import ValidationError

SUPPORTED_VEHICLE_CATEGORIES = {
    "all",
    "bike",
    "scooter",
    "car",
    "suv",
    "bicycle",
    "motorcycle",
    "electric_vehicle",
}


def _parse_datetime_or_date(raw: Any, field_name: str) -> datetime | None:
    if raw is None or not str(raw).strip():
        return None
    text = str(raw).strip()
    for fmt in ("%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(text[:16] if "T" in fmt or " " in fmt else text[:10], fmt)
        except ValueError:
            continue
    raise ValidationError(
        f"{field_name} must be in YYYY-MM-DD or YYYY-MM-DDTHH:MM format.",
        {field_name: "Invalid date/time format."},
    )


def validate_rental_search_payload(payload: dict[str, Any]) -> RentalSearchQuery:
    """Validate and normalize rental search request fields."""
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    pickup_city = str(
        payload.get("pickup_city") or payload.get("destination") or ""
    ).strip()
    if not pickup_city:
        raise ValidationError(
            "Pickup city is required for rental search.",
            {"pickup_city": "Please enter a pickup city."},
        )

    pickup_location = str(
        payload.get("pickup_location") or payload.get("rental_pickup_location") or ""
    ).strip()[:150]

    raw_cat = str(
        payload.get("vehicle_category") or payload.get("vehicle_type_preference") or "all"
    ).strip().lower()
    if raw_cat not in SUPPORTED_VEHICLE_CATEGORIES:
        raise ValidationError(
            "Unsupported vehicle category.",
            {
                "vehicle_category": (
                    "Choose one of: bike, scooter, car, suv, bicycle, motorcycle, electric_vehicle, all."
                )
            },
        )

    raw_pickup = payload.get("pickup_datetime") or payload.get("start_date")
    raw_return = payload.get("return_datetime") or payload.get("end_date")
    pickup_dt = _parse_datetime_or_date(raw_pickup, "pickup_datetime")
    return_dt = _parse_datetime_or_date(raw_return, "return_datetime")

    duration_days = 1
    if pickup_dt and return_dt:
        if return_dt < pickup_dt:
            raise ValidationError(
                "Return date/time cannot be earlier than pickup date/time.",
                {"return_datetime": "Return date/time must be on or after pickup."},
            )
        delta_hours = (return_dt - pickup_dt).total_seconds() / 3600.0
        duration_days = max(1, int((delta_hours + 23.99) // 24) or 1)
    elif payload.get("duration_days") or payload.get("rental_duration_days"):
        try:
            duration_days = max(
                1,
                min(60, int(payload.get("duration_days") or payload.get("rental_duration_days"))),
            )
        except (TypeError, ValueError) as exc:
            raise ValidationError("Invalid rental duration.", {"duration_days": "Must be an integer."}) from exc

    budget_min = None
    budget_max = None
    if payload.get("budget_min") not in (None, ""):
        try:
            budget_min = float(payload["budget_min"])
        except (TypeError, ValueError) as exc:
            raise ValidationError("budget_min must be numeric.", {"budget_min": "Must be numeric."}) from exc
        if budget_min < 0:
            raise ValidationError("budget_min cannot be negative.", {"budget_min": "Must be >= 0."})

    if payload.get("budget_max") not in (None, ""):
        try:
            budget_max = float(payload["budget_max"])
        except (TypeError, ValueError) as exc:
            raise ValidationError("budget_max must be numeric.", {"budget_max": "Must be numeric."}) from exc
        if budget_max < 0:
            raise ValidationError("budget_max cannot be negative.", {"budget_max": "Must be >= 0."})

    if budget_min is not None and budget_max is not None and budget_max < budget_min:
        raise ValidationError(
            "Maximum budget cannot be less than minimum budget.",
            {"budget_max": "Must be >= minimum budget."},
        )

    try:
        travelers = max(1, min(30, int(payload.get("travelers", 1))))
    except (TypeError, ValueError):
        travelers = 1

    return RentalSearchQuery(
        pickup_city=pickup_city,
        pickup_location=pickup_location,
        pickup_datetime=str(raw_pickup or "").strip(),
        return_datetime=str(raw_return or "").strip(),
        duration_days=duration_days,
        vehicle_category=raw_cat,
        budget_min=budget_min,
        budget_max=budget_max,
        travelers=travelers,
        special_requirements=str(
            payload.get("special_requirements") or payload.get("rental_special_requirements") or ""
        ).strip()[:200],
    )
