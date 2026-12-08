"""User profile and persistent travel preference management."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any

from database import DatabaseManager
from validators import ValidationError


class NotFoundError(Exception):
    """Raised when a requested entity does not exist."""


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class UserService:
    """Reads and updates user profile metadata and saved travel preferences."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def get_profile(self, user_id: str) -> dict[str, Any]:
        """Return safe user profile merged with saved User_Preferences."""
        user_row = self.db.fetch_one(
            """
            SELECT user_id, full_name, email, role, home_city, preferred_currency, created_at, updated_at
            FROM Users
            WHERE user_id = ? AND is_active = 1
            """,
            (user_id,),
        )
        if user_row is None:
            raise NotFoundError("User profile not found.")

        pref_row = self.db.fetch_one(
            "SELECT * FROM User_Preferences WHERE user_id = ?", (user_id,)
        )
        preferences: dict[str, Any] = {}
        if pref_row:
            preferences = {
                "preferred_travel_style": pref_row["preferred_travel_style"],
                "preferred_accommodation": pref_row["preferred_accommodation"],
                "preferred_transport": pref_row["preferred_transport"],
                "dietary_preferences": pref_row["dietary_preferences"],
                "accessibility_needs": pref_row["accessibility_needs"],
                "interests": json.loads(pref_row["interests_json"] or "[]"),
                "budget_range": json.loads(pref_row["budget_range_json"] or "{}"),
                "updated_at": pref_row["updated_at"],
            }
        return {"user": user_row, "preferences": preferences}

    def update_profile(self, user_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Update allowed profile and preference fields for the authenticated user."""
        if not isinstance(payload, dict):
            raise ValidationError("Request body must be a JSON object.")

        current = self.get_profile(user_id)
        now_iso = _utc_now_iso()

        full_name = current["user"]["full_name"]
        if "full_name" in payload:
            candidate = payload["full_name"]
            if not isinstance(candidate, str) or len(candidate.strip()) < 2:
                raise ValidationError(
                    "full_name must be at least 2 characters.",
                    {"full_name": "Invalid full name."},
                )
            full_name = candidate.strip()[:120]

        home_city = current["user"].get("home_city", "")
        if "home_city" in payload:
            if not isinstance(payload["home_city"], str):
                raise ValidationError("home_city must be a string.")
            home_city = payload["home_city"].strip()[:100]

        preferred_currency = current["user"].get("preferred_currency", "INR")
        if "preferred_currency" in payload:
            curr = str(payload["preferred_currency"]).strip().upper()
            if not curr or len(curr) > 6:
                raise ValidationError("Invalid preferred_currency.")
            preferred_currency = curr

        prefs_in = payload.get("preferences", {})
        if not isinstance(prefs_in, dict):
            raise ValidationError("preferences must be a JSON object.")
        curr_prefs = current["preferences"]

        travel_style = str(
            prefs_in.get("preferred_travel_style", curr_prefs.get("preferred_travel_style", "balanced"))
        ).strip()[:50]
        accommodation = str(
            prefs_in.get("preferred_accommodation", curr_prefs.get("preferred_accommodation", "standard"))
        ).strip()[:50]
        transport = str(
            prefs_in.get("preferred_transport", curr_prefs.get("preferred_transport", "train"))
        ).strip()[:50]
        dietary = str(
            prefs_in.get("dietary_preferences", curr_prefs.get("dietary_preferences", ""))
        ).strip()[:200]
        accessibility = str(
            prefs_in.get("accessibility_needs", curr_prefs.get("accessibility_needs", ""))
        ).strip()[:200]

        interests = prefs_in.get("interests", curr_prefs.get("interests", []))
        if not isinstance(interests, list):
            raise ValidationError("preferences.interests must be a list.")
        interests_clean = [str(x).strip() for x in interests if str(x).strip()][:20]

        budget_range = prefs_in.get("budget_range", curr_prefs.get("budget_range", {}))
        if not isinstance(budget_range, dict):
            raise ValidationError("preferences.budget_range must be an object.")

        with self.db.transaction() as conn:
            conn.execute(
                """
                UPDATE Users
                SET full_name = ?, home_city = ?, preferred_currency = ?, updated_at = ?
                WHERE user_id = ?
                """,
                (full_name, home_city, preferred_currency, now_iso, user_id),
            )
            existing_pref = conn.execute(
                "SELECT preference_id FROM User_Preferences WHERE user_id = ?", (user_id,)
            ).fetchone()
            if existing_pref:
                conn.execute(
                    """
                    UPDATE User_Preferences
                    SET preferred_travel_style = ?, preferred_accommodation = ?,
                        preferred_transport = ?, dietary_preferences = ?,
                        accessibility_needs = ?, interests_json = ?,
                        budget_range_json = ?, updated_at = ?
                    WHERE user_id = ?
                    """,
                    (
                        travel_style,
                        accommodation,
                        transport,
                        dietary,
                        accessibility,
                        json.dumps(interests_clean),
                        json.dumps(budget_range),
                        now_iso,
                        user_id,
                    ),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO User_Preferences (
                        preference_id, user_id, preferred_travel_style,
                        preferred_accommodation, preferred_transport,
                        dietary_preferences, accessibility_needs,
                        interests_json, budget_range_json, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        f"pref_{uuid.uuid4().hex[:16]}",
                        user_id,
                        travel_style,
                        accommodation,
                        transport,
                        dietary,
                        accessibility,
                        json.dumps(interests_clean),
                        json.dumps(budget_range),
                        now_iso,
                    ),
                )

        return self.get_profile(user_id)
