"""Base interface and normalized search query for external vehicle rental providers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class RentalSearchQuery:
    """Normalized rental search parameters derived from trip preferences or user edits."""

    pickup_city: str
    pickup_location: str = ""
    pickup_datetime: str = ""
    return_datetime: str = ""
    duration_days: int = 1
    vehicle_category: str = "all"
    budget_min: float | None = None
    budget_max: float | None = None
    travelers: int = 1
    special_requirements: str = ""


class RentalProvider:
    """Abstract base class for vehicle rental provider integrations."""

    provider_name: str = "BaseProvider"
    official_url: str = ""

    def is_api_configured(self) -> bool:
        """Return True if official authorized API credentials are configured."""
        return False

    def search_vehicles(self, query: RentalSearchQuery) -> dict[str, Any]:
        """Search vehicles or return an honest external booking redirect payload."""
        raise NotImplementedError
