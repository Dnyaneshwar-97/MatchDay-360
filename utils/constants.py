"""Application-wide constants for MatchDay 360."""

from __future__ import annotations

from typing import Final

# FIFA Theme Colors
FIFA_BLUE: Final[str] = "#326295"
FIFA_GREEN: Final[str] = "#00A651"
FIFA_GOLD: Final[str] = "#D4AF37"
FIFA_DARK: Final[str] = "#0B1120"
FIFA_CARD: Final[str] = "#1A2332"

# Stadium Navigation Nodes (13 nodes)
STADIUM_NODES: Final[list[str]] = [
    "Gate A",
    "Gate B",
    "Gate C",
    "Lobby",
    "Food Court A",
    "Food Court B",
    "Restroom",
    "Medical",
    "Section A",
    "Section B",
    "Section C",
    "VIP",
    "Exit",
]

# Seat configuration
SEAT_SECTIONS: Final[list[str]] = ["A", "B", "C"]
SEAT_ROWS: Final[list[str]] = [chr(ord("A") + i) for i in range(10)]  # A-J
SEATS_PER_ROW: Final[int] = 20

# Supported languages
SUPPORTED_LANGUAGES: Final[dict[str, str]] = {
    "en": "English",
    "es": "Español",
    "fr": "Français",
    "de": "Deutsch",
    "ar": "العربية",
}

# ESPN FIFA World Cup API (free, no authentication)
ESPN_CACHE_TTL_LIVE: Final[int] = 60  # seconds — live scores
ESPN_CACHE_TTL_STATS: Final[int] = 300  # seconds — stats, teams, news
ESPN_TOURNAMENT_START: Final[str] = "20260611"
ESPN_TOURNAMENT_END: Final[str] = "20260720"

# Page identifiers
PAGES: Final[dict[str, str]] = {
    "landing": "Landing",
    "dashboard": "Dashboard",
    "assistant": "AI Assistant",
    "route": "Route to Stadium",
    "navigation": "Indoor Navigation",
    "seat": "Seat Finder",
    "crowd": "Crowd Management",
    "transport": "Transport",
    "tournament": "Tournament Hub",
    "accessibility": "Accessibility",
    "stadium_guide": "Stadium Guide",
    "profile": "Profile",
    "login": "Login",
    "register": "Register",
}

# Menu icons for sidebar
MENU_ICONS: Final[list[str]] = [
    "speedometer2",
    "robot",
    "geo-alt",
    "signpost-split",
    "ticket-perforated",
    "people",
    "bus-front",
    "trophy",
    "universal-access",
    "building",
    "person-circle",
]

MENU_LABELS: Final[list[str]] = [
    "Dashboard",
    "AI Assistant",
    "Route to Stadium",
    "Indoor Navigation",
    "Seat Finder",
    "Crowd Management",
    "Transport",
    "Tournament Hub",
    "Accessibility",
    "Stadium Guide",
    "Profile",
]

# Sustainability metrics (simulated baselines)
SUSTAINABILITY_BASELINES: Final[dict[str, float]] = {
    "carbon_saved_kg": 1240.5,
    "recycling_rate": 78.3,
    "water_saved_liters": 45000.0,
    "renewable_energy_pct": 62.0,
    "public_transit_pct": 54.7,
}
