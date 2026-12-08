"""Cached loader for the structured India travel datasets (hotels, attractions, flights, trains, buses)."""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

from config import get_settings


def _dataset_json_dir() -> Path:
    kb = get_settings().knowledge_base_dir
    return kb / "datasets" / "ai_trip_planner_datasets" / "json"


@lru_cache(maxsize=8)
def load_dataset(name: str) -> list[dict[str, Any]]:
    """Load one of 'attractions', 'hotels', 'flights', 'trains', 'buses' from JSON."""
    path = _dataset_json_dir() / f"{name}.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else []


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance between two coordinates in kilometers."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def get_city_coordinates(city: str) -> tuple[float, float] | None:
    """Find approximate city coordinates from local attractions or hotels datasets."""
    c_norm = city.strip().lower()
    if not c_norm:
        return None
    for dataset_name in ("attractions", "hotels"):
        for item in load_dataset(dataset_name):
            if str(item.get("city", "")).strip().lower() == c_norm:
                lat = item.get("latitude")
                lon = item.get("longitude")
                if isinstance(lat, (int, float)) and isinstance(lon, (int, float)):
                    return float(lat), float(lon)
    return None
