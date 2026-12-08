"""Session lifecycle management backed by SQLite3 User_Sessions."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from config import get_settings
from database import DatabaseManager
from security import generate_secure_token, hash_session_token


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class SessionManager:
    """Manages secure user sessions with expiration and revocation."""

    def __init__(self, db: DatabaseManager, ttl_hours: int | None = None) -> None:
        self.db = db
        self.ttl_hours = ttl_hours if ttl_hours is not None else get_settings().session_ttl_hours

    def create_session(
        self,
        user_id: str,
        ip_address: str = "",
        user_agent: str = "",
        ttl_hours: int | None = None,
    ) -> dict[str, Any]:
        """Create a brand-new session (preventing session fixation) and return raw token."""
        raw_token = generate_secure_token(32)
        session_hash = hash_session_token(raw_token)
        csrf_token = generate_secure_token(24)
        now = _utc_now()
        effective_ttl = self.ttl_hours if ttl_hours is None else ttl_hours
        expires_at = now + timedelta(hours=effective_ttl)

        with self.db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO User_Sessions (
                    session_id, user_id, csrf_token, ip_address, user_agent,
                    created_at, expires_at, revoked_at, is_active
                ) VALUES (?, ?, ?, ?, ?, ?, ?, NULL, 1)
                """,
                (
                    session_hash,
                    user_id,
                    csrf_token,
                    ip_address[:100],
                    user_agent[:300],
                    now.isoformat(),
                    expires_at.isoformat(),
                ),
            )

        return {
            "session_token": raw_token,
            "csrf_token": csrf_token,
            "expires_at": expires_at.isoformat(),
            "max_age_seconds": max(0, int(effective_ttl * 3600)),
        }

    def validate_session(self, raw_token: str | None) -> dict[str, Any] | None:
        """Validate a raw session token; return session + user info or None if invalid/expired."""
        if not raw_token or not isinstance(raw_token, str):
            return None
        session_hash = hash_session_token(raw_token.strip())
        row = self.db.fetch_one(
            """
            SELECT s.session_id, s.user_id, s.csrf_token, s.expires_at, s.is_active, s.revoked_at,
                   u.full_name, u.email, u.role, u.home_city, u.preferred_currency, u.is_active AS user_active
            FROM User_Sessions s
            JOIN Users u ON u.user_id = s.user_id
            WHERE s.session_id = ?
            """,
            (session_hash,),
        )
        if not row:
            return None
        if not row["is_active"] or row["revoked_at"] is not None or not row["user_active"]:
            return None

        expires_at = datetime.fromisoformat(row["expires_at"])
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if _utc_now() >= expires_at:
            self.revoke_session_by_hash(session_hash)
            return None
        return row

    def revoke_session(self, raw_token: str | None) -> bool:
        """Invalidate an active session token so it cannot be reused."""
        if not raw_token or not isinstance(raw_token, str):
            return False
        session_hash = hash_session_token(raw_token.strip())
        return self.revoke_session_by_hash(session_hash)

    def revoke_session_by_hash(self, session_hash: str) -> bool:
        """Revoke a session directly by its stored SHA-256 hash."""
        now_iso = _utc_now().isoformat()
        count = self.db.execute(
            """
            UPDATE User_Sessions
            SET is_active = 0, revoked_at = ?
            WHERE session_id = ? AND is_active = 1
            """,
            (now_iso, session_hash),
        )
        return count > 0

    def revoke_all_user_sessions(self, user_id: str) -> int:
        """Invalidate all active sessions belonging to a user."""
        now_iso = _utc_now().isoformat()
        return self.db.execute(
            """
            UPDATE User_Sessions
            SET is_active = 0, revoked_at = ?
            WHERE user_id = ? AND is_active = 1
            """,
            (now_iso, user_id),
        )

    def purge_expired_sessions(self) -> int:
        """Remove or deactivate expired sessions from the database."""
        now_iso = _utc_now().isoformat()
        return self.db.execute(
            """
            UPDATE User_Sessions
            SET is_active = 0, revoked_at = COALESCE(revoked_at, ?)
            WHERE is_active = 1 AND expires_at <= ?
            """,
            (now_iso, now_iso),
        )
