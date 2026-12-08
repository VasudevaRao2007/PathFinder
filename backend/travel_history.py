"""User-scoped travel activity and history tracking."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any

from database import DatabaseManager


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class TravelHistoryService:
    """Records and retrieves per-user travel planning history events."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def record_event(
        self,
        user_id: str,
        action: str,
        summary: str,
        trip_id: str | None = None,
        metadata: dict[str, Any] | None = None,
        conn: Any = None,
    ) -> str:
        """Insert a Travel_History audit entry inside an optional existing transaction."""
        history_id = f"hist_{uuid.uuid4().hex[:16]}"
        now_iso = _utc_now_iso()
        meta_json = json.dumps(metadata or {}, ensure_ascii=False)
        query = """
            INSERT INTO Travel_History (
                history_id, user_id, trip_id, action, summary, metadata_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        params = (history_id, user_id, trip_id, action, summary, meta_json, now_iso)
        if conn is not None:
            conn.execute(query, params)
        else:
            self.db.execute(query, params)
        return history_id

    def get_user_history(self, user_id: str, limit: int = 50) -> list[dict[str, Any]]:
        """Retrieve recent travel history events strictly owned by user_id."""
        safe_limit = max(1, min(int(limit), 200))
        rows = self.db.fetch_all(
            """
            SELECT history_id, user_id, trip_id, action, summary, metadata_json, created_at
            FROM Travel_History
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (user_id, safe_limit),
        )
        for row in rows:
            row["metadata"] = json.loads(row.pop("metadata_json", "{}") or "{}")
        return rows

    def record_rental_search(
        self,
        user_id: str,
        *,
        trip_id: str | None = None,
        provider: str = "RenTrip",
        vehicle_category: str = "all",
        destination_city: str,
        pickup_location: str = "",
        pickup_datetime: str = "",
        return_datetime: str = "",
        external_booking_url: str = "https://www.rentrip.in/",
        booking_reference: str = "",
        integration_mode: str = "external_booking_redirect",
    ) -> str:
        """Record a user-owned rental search or external redirect event in Rental_Search_History."""
        search_id = f"rsh_{uuid.uuid4().hex[:16]}"
        now_iso = _utc_now_iso()
        self.db.execute(
            """
            INSERT INTO Rental_Search_History (
                search_id, user_id, trip_id, provider, vehicle_category,
                destination_city, pickup_location, pickup_datetime, return_datetime,
                external_booking_url, booking_reference, integration_mode, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                search_id,
                user_id,
                trip_id,
                provider,
                vehicle_category,
                destination_city,
                pickup_location,
                pickup_datetime,
                return_datetime,
                external_booking_url,
                booking_reference,
                integration_mode,
                now_iso,
            ),
        )
        return search_id

    def get_rental_search_history(self, user_id: str, limit: int = 30) -> list[dict[str, Any]]:
        """Retrieve recent rental searches strictly owned by user_id."""
        safe_limit = max(1, min(int(limit), 100))
        return self.db.fetch_all(
            """
            SELECT search_id, user_id, trip_id, provider, vehicle_category,
                   destination_city, pickup_location, pickup_datetime, return_datetime,
                   external_booking_url, booking_reference, integration_mode, created_at
            FROM Rental_Search_History
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (user_id, safe_limit),
        )
