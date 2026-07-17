"""Shared helper utilities for MatchDay 360."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from utils.config import DATA_DIR

logger = logging.getLogger(__name__)


def load_json(filename: str) -> dict[str, Any] | list[Any]:
    """Load a JSON file from the data directory."""
    filepath = DATA_DIR / filename
    try:
        with filepath.open(encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error("Data file not found: %s", filepath)
        return {}
    except json.JSONDecodeError as exc:
        logger.error("Invalid JSON in %s: %s", filepath, exc)
        return {}


def save_json(filename: str, data: dict[str, Any] | list[Any]) -> bool:
    """Save data to a JSON file in the data directory."""
    filepath = DATA_DIR / filename
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        with filepath.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except OSError as exc:
        logger.error("Failed to save %s: %s", filepath, exc)
        return False


def format_duration(seconds: int) -> str:
    """Format seconds into a human-readable duration string."""
    if seconds < 60:
        return f"{seconds}s"
    minutes, secs = divmod(seconds, 60)
    if minutes < 60:
        return f"{minutes}m {secs}s"
    hours, mins = divmod(minutes, 60)
    return f"{hours}h {mins}m"


def format_distance(meters: float) -> str:
    """Format meters into a human-readable distance string."""
    if meters < 1000:
        return f"{int(meters)} m"
    return f"{meters / 1000:.1f} km"


def get_user_context(user: dict[str, Any] | None) -> str:
    """Build a user context string for AI prompts."""
    if not user:
        return "Guest user with no personalization."
    parts = [
        f"Name: {user.get('name', 'Unknown')}",
        f"Favorite team: {user.get('favorite_team', 'Not set')}",
        f"Language: {user.get('language', 'en')}",
        f"Seat: {user.get('seat', 'Not assigned')}",
        f"Ticket: {user.get('ticket', 'Not assigned')}",
    ]
    return "\n".join(parts)


def utc_now_iso() -> str:
    """Return current UTC time as ISO string."""
    return datetime.now(timezone.utc).isoformat()


def safe_get(data: dict[str, Any], *keys: str, default: Any = None) -> Any:
    """Safely traverse nested dictionary keys."""
    current: Any = data
    for key in keys:
        if not isinstance(current, dict):
            return default
        current = current.get(key, default)
        if current is default:
            return default
    return current


def truncate_text(text: str, max_length: int = 200) -> str:
    """Truncate text with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."
