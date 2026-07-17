"""ESPN FIFA World Cup API client for MatchDay 360.

API pattern:
  GET https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/{resource}
  GET https://site.api.espn.com/apis/v2/sports/soccer/fifa.world/standings  (standings only)
"""

from __future__ import annotations

import logging
import re
from datetime import datetime
from typing import Any

import requests
import streamlit as st

from utils.config import ESPN_BASE_URL, ESPN_V2_BASE_URL
from utils.constants import ESPN_CACHE_TTL_LIVE, ESPN_CACHE_TTL_STATS, ESPN_TOURNAMENT_END, ESPN_TOURNAMENT_START

logger = logging.getLogger(__name__)

_TIMEOUT = 15

_STATUS_MAP = {
    "scheduled": "SCHEDULED",
    "pre": "SCHEDULED",
    "in progress": "IN_PLAY",
    "halftime": "IN_PLAY",
    "full time": "FINISHED",
    "final score": "FINISHED",
    "final score - after extra time": "FINISHED",
    "final score - after penalties": "FINISHED",
}


class FootballService:
    """HTTP client for ESPN FIFA World Cup API (free, no authentication)."""

    def __init__(self) -> None:
        self._base_url = ESPN_BASE_URL
        self._v2_base_url = ESPN_V2_BASE_URL
        self._session = requests.Session()

    @property
    def is_available(self) -> bool:
        return True

    def _get(self, endpoint: str, params: dict[str, Any] | None = None, *, v2: bool = False) -> dict[str, Any]:
        """Make a GET request to the ESPN API."""
        base = self._v2_base_url if v2 else self._base_url
        url = f"{base}/{endpoint.lstrip('/')}"
        try:
            resp = self._session.get(url, params=params, timeout=_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            return data if isinstance(data, dict) else {}
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else 0
            logger.error("ESPN API HTTP error %s for %s: %s", status, endpoint, exc)
            return {}
        except requests.RequestException as exc:
            logger.error("ESPN API request failed for %s: %s", endpoint, exc)
            return {}

    # ── scoreboard ──────────────────────────────────────────────────────────

    @staticmethod
    def _normalize_status(description: str, state: str = "") -> str:
        text = description.lower().strip()
        if state in ("in", "live"):
            return "IN_PLAY"
        if state == "post":
            return "FINISHED"
        for key, value in _STATUS_MAP.items():
            if key in text:
                return value
        return "SCHEDULED"

    @staticmethod
    def _parse_score(score: str | int | None) -> int | None:
        if score is None or score == "":
            return None
        try:
            return int(score)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _parse_competitor_score(competitor: dict[str, Any]) -> int | None:
        """Parse score from ESPN competitor (string, int, or dict with displayValue)."""
        score = competitor.get("score")
        if isinstance(score, dict):
            display = score.get("displayValue", score.get("value"))
            return FootballService._parse_score(display)
        return FootballService._parse_score(score)

    def _normalize_match(self, event: dict[str, Any]) -> dict[str, Any]:
        competitions = event.get("competitions", [])
        competition = competitions[0] if competitions else {}
        competitors = competition.get("competitors", [])

        home = next((c for c in competitors if c.get("homeAway") == "home"), {})
        away = next((c for c in competitors if c.get("homeAway") == "away"), {})

        home_team = home.get("team", {})
        away_team = away.get("team", {})
        home_score = self._parse_competitor_score(home)
        away_score = self._parse_competitor_score(away)

        def _team_logo(team: dict[str, Any]) -> str:
            if team.get("logo"):
                return team["logo"]
            logos = team.get("logos", [])
            return logos[0].get("href", "") if logos else ""

        status_info = event.get("status", {}).get("type", {})
        if not status_info:
            status_info = competition.get("status", {}).get("type", {})
        status_desc = status_info.get("description", "Scheduled")
        status_state = status_info.get("state", "")
        status = self._normalize_status(status_desc, status_state)

        season = event.get("season", {})
        stage = season.get("slug", season.get("type", "Tournament"))
        venue = competition.get("venue", event.get("venue", {}))
        venue_name = venue.get("fullName", venue.get("displayName", ""))

        return {
            "id": event.get("id", ""),
            "name": event.get("name", ""),
            "homeTeam": {
                "id": home_team.get("id"),
                "name": home_team.get("displayName", "TBD"),
                "abbreviation": home_team.get("abbreviation", ""),
                "logo": _team_logo(home_team),
            },
            "awayTeam": {
                "id": away_team.get("id"),
                "name": away_team.get("displayName", "TBD"),
                "abbreviation": away_team.get("abbreviation", ""),
                "logo": _team_logo(away_team),
            },
            "score": {"fullTime": {"home": home_score, "away": away_score}},
            "utcDate": event.get("date", ""),
            "status": status,
            "statusDescription": status_desc,
            "stage": stage,
            "venue": venue_name,
        }

    def _fetch_scoreboard(self, date_range: str | None = None) -> list[dict[str, Any]]:
        params: dict[str, Any] = {}
        if date_range:
            params["dates"] = date_range
        data = self._get("scoreboard", params)
        return [self._normalize_match(e) for e in data.get("events", [])]

    def get_today_matches(self) -> list[dict[str, Any]]:
        return self._fetch_scoreboard()

    def get_matches(self, date_range: str | None = None) -> list[dict[str, Any]]:
        if date_range is None:
            date_range = f"{ESPN_TOURNAMENT_START}-{ESPN_TOURNAMENT_END}"
        return self._fetch_scoreboard(date_range)

    def get_recent_matches(self, limit: int = 8) -> list[dict[str, Any]]:
        all_matches = self.get_matches()
        today_matches = self.get_today_matches()

        in_play = [m for m in today_matches if m.get("status") == "IN_PLAY"]
        scheduled = [m for m in today_matches if m.get("status") == "SCHEDULED"]
        finished = [m for m in all_matches if m.get("status") == "FINISHED"]
        finished.sort(key=lambda m: m.get("utcDate", ""), reverse=True)

        combined = in_play + scheduled
        remaining = limit - len(combined)
        if remaining > 0:
            combined.extend(finished[:remaining])
        return combined[:limit]

    def get_event_summary(self, event_id: str | int) -> dict[str, Any]:
        """Full game summary for a single event."""
        data = self._get("summary", params={"event": str(event_id)})
        if not data:
            return {}

        game_info = data.get("gameInfo", {})
        venue = game_info.get("venue", {})
        leaders = data.get("leaders", [])
        boxscore = data.get("boxscore", {})

        return {
            "event_id": event_id,
            "venue": venue.get("fullName", ""),
            "attendance": game_info.get("attendance", 0),
            "leaders": leaders,
            "boxscore": boxscore,
            "has_odds": data.get("hasOdds", False),
        }

    # ── calendar (from scoreboard leagues) ──────────────────────────────────

    def get_calendar(self) -> list[dict[str, Any]]:
        """Tournament calendar stages from scoreboard metadata."""
        data = self._get("scoreboard")
        leagues = data.get("leagues", [])
        if not leagues:
            return []

        calendar = leagues[0].get("calendar", [])
        if not calendar:
            return []

        entries = calendar[0].get("entries", [])
        return [
            {
                "label": e.get("label", ""),
                "detail": e.get("detail", ""),
                "value": e.get("value", ""),
                "startDate": e.get("startDate", "")[:10],
                "endDate": e.get("endDate", "")[:10],
            }
            for e in entries
        ]

    def get_competition(self) -> dict[str, Any]:
        data = self._get("scoreboard")
        leagues = data.get("leagues", [])
        league = leagues[0] if leagues else {}
        season = league.get("season", data.get("season", {}))
        season_type = season.get("type", {})
        calendar = self.get_calendar()
        current_stage = calendar[-1]["label"] if calendar else season_type.get("name", "Tournament")

        return {
            "name": league.get("name", "FIFA World Cup"),
            "abbreviation": league.get("abbreviation", "FIFA World Cup"),
            "currentSeason": {
                "startDate": season.get("startDate", "2026-06-11")[:10],
                "endDate": season.get("endDate", "2026-07-19")[:10],
                "currentMatchday": season_type.get("name", current_stage),
                "year": season.get("year", 2026),
            },
            "calendar": calendar,
        }

    # ── statistics (top scorers / assisters) ────────────────────────────────

    @staticmethod
    def _extract_stat(display_value: str, stat_name: str) -> int | None:
        pattern = rf"{re.escape(stat_name)}:\s*(\d+)"
        match = re.search(pattern, display_value, re.IGNORECASE)
        return int(match.group(1)) if match else None

    def _parse_leader(self, leader: dict[str, Any]) -> dict[str, Any]:
        athlete = leader.get("athlete", {})
        team = leader.get("team", athlete.get("team", {}))
        display = leader.get("displayValue", "")
        return {
            "player": {
                "id": athlete.get("id"),
                "name": athlete.get("displayName", "Unknown"),
            },
            "team": {"name": team.get("displayName", team.get("name", "Unknown"))},
            "goals": int(leader.get("value", 0)),
            "assists": self._extract_stat(display, "Assists") or 0,
            "playedMatches": self._extract_stat(display, "Matches") or 0,
            "displayValue": display,
        }

    def get_scorers(self, limit: int = 10) -> list[dict[str, Any]]:
        return self.get_top_scorers(limit)

    def get_top_scorers(self, limit: int = 10) -> list[dict[str, Any]]:
        data = self._get("statistics")
        goals_cat = next((s for s in data.get("stats", []) if s.get("name") == "goalsLeaders"), None)
        if not goals_cat:
            return []
        return [self._parse_leader(l) for l in goals_cat.get("leaders", [])[:limit]]

    def get_top_assisters(self, limit: int = 10) -> list[dict[str, Any]]:
        data = self._get("statistics")
        assists_cat = next((s for s in data.get("stats", []) if s.get("name") == "assistsLeaders"), None)
        if not assists_cat:
            return []

        assisters: list[dict[str, Any]] = []
        for leader in assists_cat.get("leaders", [])[:limit]:
            parsed = self._parse_leader(leader)
            parsed["goals"] = 0
            parsed["assists"] = int(leader.get("value", 0))
            assisters.append(parsed)
        return assisters

    # ── teams ───────────────────────────────────────────────────────────────

    def get_teams(self) -> list[dict[str, Any]]:
        data = self._get("teams")
        sports = data.get("sports", [])
        if not sports:
            return []
        leagues = sports[0].get("leagues", [])
        if not leagues:
            return []

        teams: list[dict[str, Any]] = []
        for entry in leagues[0].get("teams", []):
            team = entry.get("team", {})
            teams.append(self._normalize_team_summary(team))
        return teams

    @staticmethod
    def _normalize_team_summary(team: dict[str, Any]) -> dict[str, Any]:
        logos = team.get("logos", [])
        logo = logos[0].get("href", "") if logos else team.get("logo", "")
        return {
            "id": team.get("id"),
            "name": team.get("displayName", team.get("name", "Unknown")),
            "shortName": team.get("abbreviation", ""),
            "logo": logo,
            "color": team.get("color", ""),
            "location": team.get("location", ""),
        }

    def get_team(self, team_id: int | str) -> dict[str, Any]:
        """Fetch single team detail via teams/{id}."""
        data = self._get(f"teams/{team_id}")
        team = data.get("team", {})
        if not team:
            return {}

        summary = self._normalize_team_summary(team)
        record_items = team.get("record", [])
        record_summary = ""
        if record_items:
            record_summary = record_items[0].get("summary", record_items[0].get("displayValue", ""))

        groups = team.get("groups", {})
        group_name = groups.get("name", "") if isinstance(groups, dict) else ""

        summary.update({
            "record": record_summary,
            "group": group_name,
            "slug": team.get("slug", ""),
        })
        return summary

    def get_team_roster(self, team_id: int | str) -> list[dict[str, Any]]:
        """Fetch team roster via teams/{id}/roster."""
        data = self._get(f"teams/{team_id}/roster")
        athletes = data.get("athletes", [])
        roster: list[dict[str, Any]] = []

        for athlete in athletes:
            position = athlete.get("position", {})
            roster.append({
                "id": athlete.get("id"),
                "name": athlete.get("displayName", "Unknown"),
                "shortName": athlete.get("shortName", ""),
                "position": position.get("abbreviation", position.get("name", "")),
                "jersey": athlete.get("jersey", ""),
                "age": athlete.get("age"),
                "nationality": athlete.get("citizenship", athlete.get("citizenshipCountry", {}).get("abbreviation", "")),
            })

        roster.sort(key=lambda p: (p.get("position", ""), p.get("jersey", "")))
        return roster

    def get_team_schedule(self, team_id: int | str) -> list[dict[str, Any]]:
        """Fetch team schedule via teams/{id}/schedule."""
        data = self._get(f"teams/{team_id}/schedule")
        return [self._normalize_match(e) for e in data.get("events", [])]

    def get_team_injuries(self, team_id: int | str) -> list[dict[str, Any]]:
        """Fetch team injury report via teams/{id}/injuries."""
        data = self._get(f"teams/{team_id}/injuries")
        injuries = data.get("injuries", [])
        if not injuries:
            return []

        result: list[dict[str, Any]] = []
        for item in injuries:
            athlete = item.get("athlete", {})
            result.append({
                "player": athlete.get("displayName", "Unknown"),
                "status": item.get("status", item.get("type", {}).get("description", "")),
                "detail": item.get("details", {}).get("detail", item.get("longComment", "")),
            })
        return result

    # ── standings (v2 API) ──────────────────────────────────────────────────

    def get_standings(self) -> list[dict[str, Any]]:
        """Fetch group standings via /apis/v2/ endpoint."""
        data = self._get("standings", v2=True)
        children = data.get("children", [])
        groups: list[dict[str, Any]] = []

        for child in children:
            entries = child.get("standings", {}).get("entries", [])
            table: list[dict[str, Any]] = []

            for idx, entry in enumerate(entries):
                team = entry.get("team", {})
                stats = {s["name"]: s.get("value", 0) for s in entry.get("stats", [])}
                logos = team.get("logos", [])
                logo = logos[0].get("href", "") if logos else ""

                table.append({
                    "position": idx + 1,
                    "team": {
                        "id": team.get("id"),
                        "name": team.get("displayName", "Unknown"),
                        "abbreviation": team.get("abbreviation", ""),
                        "logo": logo,
                    },
                    "playedGames": int(stats.get("gamesPlayed", 0)),
                    "won": int(stats.get("wins", 0)),
                    "draw": int(stats.get("ties", 0)),
                    "lost": int(stats.get("losses", 0)),
                    "goalsFor": int(stats.get("pointsFor", 0)),
                    "goalsAgainst": int(stats.get("pointsAgainst", 0)),
                    "goalDifference": int(stats.get("pointDifferential", 0)),
                    "points": int(stats.get("points", 0)),
                })

            groups.append({
                "group": child.get("name", child.get("abbreviation", "Group")),
                "table": table,
            })

        return groups

    # ── league-wide resources ───────────────────────────────────────────────

    def get_injuries(self) -> list[dict[str, Any]]:
        """League-wide injury report."""
        data = self._get("injuries")
        injuries = data.get("injuries", [])
        result: list[dict[str, Any]] = []
        for item in injuries:
            athlete = item.get("athlete", {})
            team = item.get("team", athlete.get("team", {}))
            result.append({
                "player": athlete.get("displayName", "Unknown"),
                "team": team.get("displayName", team.get("name", "")),
                "status": item.get("status", ""),
                "detail": item.get("details", {}).get("detail", ""),
            })
        return result

    def get_groups(self) -> list[dict[str, Any]]:
        """Fetch tournament groups/conferences."""
        data = self._get("groups")
        return [
            {
                "id": g.get("id"),
                "name": g.get("name", ""),
                "abbreviation": g.get("abbreviation", ""),
                "parent": g.get("parent", {}).get("name", ""),
            }
            for g in data.get("groups", [])
        ]

    def get_news(self, limit: int = 5) -> list[dict[str, Any]]:
        data = self._get("news")
        articles = data.get("articles", [])
        return [
            {
                "headline": a.get("headline", ""),
                "description": a.get("description", ""),
                "published": a.get("published", ""),
                "link": a.get("links", {}).get("web", {}).get("href", ""),
                "image": a.get("images", [{}])[0].get("url", "") if a.get("images") else "",
            }
            for a in articles[:limit]
        ]

    def get_tournament_stats(self) -> dict[str, Any]:
        matches = self.get_matches()
        today_matches = self.get_today_matches()
        competition = self.get_competition()

        finished = [m for m in matches if m.get("status") == "FINISHED"]
        in_play = [m for m in matches if m.get("status") == "IN_PLAY"]
        scheduled_today = [m for m in today_matches if m.get("status") == "SCHEDULED"]

        total_goals = 0
        for match in finished:
            score = match.get("score", {}).get("fullTime", {})
            home = score.get("home")
            away = score.get("away")
            if home is not None:
                total_goals += home
            if away is not None:
                total_goals += away

        season = competition.get("currentSeason", {})
        return {
            "matches_today": len(in_play) + len(scheduled_today),
            "total_matches": len(matches),
            "finished_matches": len(finished),
            "total_goals": total_goals,
            "total_teams": len(self.get_teams()),
            "stage": season.get("currentMatchday", "Tournament"),
            "season_year": season.get("year", 2026),
        }

    @staticmethod
    def format_match_score(match: dict[str, Any]) -> str:
        score = match.get("score", {}).get("fullTime", {})
        home = score.get("home")
        away = score.get("away")
        status = match.get("status", "SCHEDULED")

        if status == "IN_PLAY":
            if home is not None and away is not None:
                return f"{home} - {away}"
            return "LIVE"
        if status == "FINISHED" and home is not None and away is not None:
            return f"{home} - {away}"
        if home is not None and away is not None and (home > 0 or away > 0):
            return f"{home} - {away}"
        return "vs"

    @staticmethod
    def format_match_date(match: dict[str, Any]) -> str:
        utc_date = match.get("utcDate", "")
        if not utc_date:
            return "TBD"
        try:
            dt = datetime.fromisoformat(utc_date.replace("Z", "+00:00"))
            return dt.strftime("%b %d, %Y • %H:%M UTC")
        except (ValueError, TypeError):
            return utc_date[:10] if len(utc_date) >= 10 else "TBD"


@st.cache_data(ttl=ESPN_CACHE_TTL_LIVE)
def cached_get_matches(date_range: str | None = None) -> list[dict[str, Any]]:
    return football_service.get_matches(date_range)


@st.cache_data(ttl=ESPN_CACHE_TTL_LIVE)
def cached_get_today_matches() -> list[dict[str, Any]]:
    return football_service.get_today_matches()


@st.cache_data(ttl=ESPN_CACHE_TTL_STATS)
def cached_get_scorers(limit: int = 10) -> list[dict[str, Any]]:
    return football_service.get_scorers(limit)


@st.cache_data(ttl=ESPN_CACHE_TTL_STATS)
def cached_get_teams() -> list[dict[str, Any]]:
    return football_service.get_teams()


@st.cache_data(ttl=ESPN_CACHE_TTL_STATS)
def cached_get_news(limit: int = 5) -> list[dict[str, Any]]:
    return football_service.get_news(limit)


@st.cache_data(ttl=ESPN_CACHE_TTL_STATS)
def cached_get_standings() -> list[dict[str, Any]]:
    return football_service.get_standings()


@st.cache_data(ttl=ESPN_CACHE_TTL_STATS)
def cached_get_team_detail(team_id: str | int) -> dict[str, Any]:
    return football_service.get_team(team_id)


@st.cache_data(ttl=ESPN_CACHE_TTL_STATS)
def cached_get_team_roster(team_id: str | int) -> list[dict[str, Any]]:
    return football_service.get_team_roster(team_id)


@st.cache_data(ttl=ESPN_CACHE_TTL_STATS)
def cached_get_team_schedule(team_id: str | int) -> list[dict[str, Any]]:
    return football_service.get_team_schedule(team_id)


@st.cache_data(ttl=ESPN_CACHE_TTL_STATS)
def cached_get_calendar() -> list[dict[str, Any]]:
    return football_service.get_calendar()


football_service = FootballService()
