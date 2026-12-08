"""Normalizes authorized external rental provider responses into PATH FINDER format."""

from __future__ import annotations

from typing import Any


def normalize_provider_vehicle(
    raw: dict[str, Any],
    provider_name: str,
    duration_days: int,
    official_url: str,
) -> dict[str, Any]:
    """Normalize a verified vehicle item from an authorized provider response."""
    daily_price = raw.get("daily_price") or raw.get("price_per_day")
    total_price = raw.get("total_price")
    if total_price is None and daily_price is not None:
        total_price = round(float(daily_price) * max(1, duration_days), 2)

    return {
        "provider": provider_name,
        "vehicle_id": str(raw.get("id") or raw.get("vehicle_id") or ""),
        "vehicle_name": str(raw.get("name") or raw.get("vehicle_name") or "Rental Vehicle"),
        "vehicle_type": str(raw.get("category") or raw.get("vehicle_type") or "bike").lower(),
        "image_url": str(raw.get("image_url") or raw.get("image") or ""),
        "daily_price_inr": float(daily_price) if daily_price is not None else None,
        "total_price_inr": float(total_price) if total_price is not None else None,
        "currency": str(raw.get("currency") or "INR"),
        "duration_days": max(1, duration_days),
        "pickup_location": str(raw.get("pickup_location") or ""),
        "pickup_coordinates": raw.get("coordinates"),
        "deposit_requirement": str(raw.get("deposit") or "Confirmed on provider checkout"),
        "availability_status": str(raw.get("availability_status") or "verified"),
        "specifications": raw.get("specifications") or {},
        "is_verified": bool(raw.get("is_verified", True)),
        "booking_link": str(raw.get("booking_url") or official_url),
        "price_type": "verified_provider_price",
    }
