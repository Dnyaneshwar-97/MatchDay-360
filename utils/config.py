"""Environment configuration loader for MatchDay 360."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
ASSETS_DIR = PROJECT_ROOT / "assets"
CHROMA_DIR = PROJECT_ROOT / "chroma_db"
DB_PATH = PROJECT_ROOT / "matchday360.db"

load_dotenv(PROJECT_ROOT / ".env")

# API Keys
OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL", "tencent/hy3:free")
OPENROUTER_EMBEDDING_MODEL: str = os.getenv("OPENROUTER_EMBEDDING_MODEL", "openai/text-embedding-3-small")
GOOGLE_MAPS_API_KEY: str = os.getenv("GOOGLE_MAPS_API_KEY", "")

# ESPN API (free, no key required)
# GET https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/{resource}
ESPN_BASE_URL: str = "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world"
# Standings require /apis/v2/ (site/v2 returns empty stub)
ESPN_V2_BASE_URL: str = "https://site.api.espn.com/apis/v2/sports/soccer/fifa.world"

# Google OAuth
GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET: str = os.getenv("GOOGLE_CLIENT_SECRET", "")
GOOGLE_REDIRECT_URI: str = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8501")

# App settings
APP_TITLE: str = os.getenv("APP_TITLE", "MatchDay 360")
DEFAULT_STADIUM: str = os.getenv("DEFAULT_STADIUM", "MetLife Stadium")
DEFAULT_LANGUAGE: str = os.getenv("DEFAULT_LANGUAGE", "en")

# Feature flags
GEMINI_ENABLED: bool = bool(OPENROUTER_API_KEY)
MAPS_ENABLED: bool = bool(GOOGLE_MAPS_API_KEY)
GOOGLE_OAUTH_ENABLED: bool = bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET)


def ensure_directories() -> None:
    """Create required runtime directories."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
