"""SQLite3 database connection, schema initialization, and thread-safe transaction management."""

from __future__ import annotations

import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Sequence

from config import BACKEND_DIR, get_settings

SCHEMA_PATH = BACKEND_DIR / "database" / "schema.sql"


class DatabaseManager:
    """Thread-safe SQLite3 helper enforcing foreign keys, WAL mode, and serialized writes."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path) if db_path is not None else get_settings().db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._write_lock = threading.RLock()

    def get_connection(self) -> sqlite3.Connection:
        """Open a SQLite connection configured with row factory, foreign keys, and busy timeout."""
        conn = sqlite3.connect(str(self.db_path), timeout=20.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.execute("PRAGMA busy_timeout = 15000;")
        return conn

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Context manager providing serialized atomic commit/rollback semantics."""
        with self._write_lock:
            conn = self.get_connection()
            try:
                yield conn
                conn.commit()
            except Exception:
                try:
                    conn.rollback()
                except sqlite3.Error:
                    pass
                raise
            finally:
                conn.close()

    def init_schema(self, schema_file: Path | None = None) -> None:
        """Create all normalized database tables and enable WAL mode once."""
        path = schema_file or SCHEMA_PATH
        sql_script = path.read_text(encoding="utf-8")
        with self._write_lock:
            conn = self.get_connection()
            try:
                conn.execute("PRAGMA journal_mode = WAL;")
                conn.execute("PRAGMA synchronous = NORMAL;")
                conn.executescript(sql_script)
                conn.commit()
            finally:
                conn.close()

    def fetch_one(self, query: str, params: Sequence[Any] = ()) -> dict[str, Any] | None:
        """Execute a parameterized SELECT and return one row as a dict, or None."""
        conn = self.get_connection()
        try:
            cur = conn.execute(query, params)
            row = cur.fetchone()
            return dict(row) if row is not None else None
        finally:
            conn.close()

    def fetch_all(self, query: str, params: Sequence[Any] = ()) -> list[dict[str, Any]]:
        """Execute a parameterized SELECT and return all rows as dicts."""
        conn = self.get_connection()
        try:
            cur = conn.execute(query, params)
            return [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()

    def execute(self, query: str, params: Sequence[Any] = ()) -> int:
        """Execute a single parameterized write statement inside a serialized transaction."""
        with self.transaction() as conn:
            cur = conn.execute(query, params)
            return cur.rowcount
