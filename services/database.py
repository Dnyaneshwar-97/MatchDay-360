"""SQLite database operations for MatchDay 360."""

from __future__ import annotations

import logging
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Generator

from utils.config import DB_PATH, ensure_directories

logger = logging.getLogger(__name__)

USERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT,
    favorite_team TEXT DEFAULT '',
    language TEXT DEFAULT 'en',
    ticket TEXT DEFAULT '',
    seat TEXT DEFAULT '',
    created_date TEXT NOT NULL,
    google_id TEXT,
    profile_pic TEXT DEFAULT ''
);
"""


class Database:
    """SQLite database manager for user persistence."""

    def __init__(self, db_path: str | None = None) -> None:
        ensure_directories()
        self.db_path = str(db_path or DB_PATH)
        self._initialize()

    def _initialize(self) -> None:
        """Create database tables if they don't exist."""
        try:
            with self._connection() as conn:
                conn.execute(USERS_TABLE_SQL)
                conn.commit()
            logger.info("Database initialized at %s", self.db_path)
        except sqlite3.Error as exc:
            logger.error("Database initialization failed: %s", exc)
            raise

    @contextmanager
    def _connection(self) -> Generator[sqlite3.Connection, None, None]:
        """Context manager for database connections."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def create_user(
        self,
        name: str,
        email: str,
        username: str,
        password_hash: str | None = None,
        favorite_team: str = "",
        language: str = "en",
        ticket: str = "",
        seat: str = "",
        google_id: str | None = None,
        profile_pic: str = "",
    ) -> int | None:
        """Insert a new user and return the user ID."""
        created_date = datetime.now(timezone.utc).isoformat()
        try:
            with self._connection() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO users (name, email, username, password_hash,
                                       favorite_team, language, ticket, seat,
                                       created_date, google_id, profile_pic)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        name,
                        email,
                        username,
                        password_hash,
                        favorite_team,
                        language,
                        ticket,
                        seat,
                        created_date,
                        google_id,
                        profile_pic,
                    ),
                )
                conn.commit()
                return cursor.lastrowid
        except sqlite3.IntegrityError as exc:
            logger.warning("User creation failed (duplicate): %s", exc)
            return None
        except sqlite3.Error as exc:
            logger.error("User creation failed: %s", exc)
            return None

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        """Fetch user by email address."""
        return self._fetch_one("SELECT * FROM users WHERE email = ?", (email,))

    def get_user_by_username(self, username: str) -> dict[str, Any] | None:
        """Fetch user by username."""
        return self._fetch_one("SELECT * FROM users WHERE username = ?", (username,))

    def get_user_by_id(self, user_id: int) -> dict[str, Any] | None:
        """Fetch user by ID."""
        return self._fetch_one("SELECT * FROM users WHERE id = ?", (user_id,))

    def get_user_by_google_id(self, google_id: str) -> dict[str, Any] | None:
        """Fetch user by Google OAuth ID."""
        return self._fetch_one("SELECT * FROM users WHERE google_id = ?", (google_id,))

    def update_user(self, user_id: int, **fields: Any) -> bool:
        """Update user fields dynamically."""
        if not fields:
            return False
        allowed = {
            "name",
            "email",
            "favorite_team",
            "language",
            "ticket",
            "seat",
            "profile_pic",
            "password_hash",
            "google_id",
        }
        updates = {k: v for k, v in fields.items() if k in allowed}
        if not updates:
            return False
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        values = list(updates.values()) + [user_id]
        try:
            with self._connection() as conn:
                conn.execute(f"UPDATE users SET {set_clause} WHERE id = ?", values)
                conn.commit()
            return True
        except sqlite3.Error as exc:
            logger.error("User update failed: %s", exc)
            return False

    def delete_user(self, user_id: int) -> bool:
        """Delete a user by ID."""
        try:
            with self._connection() as conn:
                conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
                conn.commit()
            return True
        except sqlite3.Error as exc:
            logger.error("User deletion failed: %s", exc)
            return False

    def get_all_users(self) -> list[dict[str, Any]]:
        """Fetch all users."""
        try:
            with self._connection() as conn:
                rows = conn.execute("SELECT * FROM users ORDER BY created_date DESC").fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as exc:
            logger.error("Failed to fetch users: %s", exc)
            return []

    def _fetch_one(self, query: str, params: tuple[Any, ...]) -> dict[str, Any] | None:
        """Execute a query and return a single row as dict."""
        try:
            with self._connection() as conn:
                row = conn.execute(query, params).fetchone()
                return dict(row) if row else None
        except sqlite3.Error as exc:
            logger.error("Query failed: %s", exc)
            return None


# Module-level singleton
db = Database()
