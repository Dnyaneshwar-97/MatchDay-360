"""Google Maps Directions API integration for MatchDay 360."""

from __future__ import annotations

import logging
from typing import Any

import requests
import streamlit as st

from utils.config import GOOGLE_MAPS_API_KEY, MAPS_ENABLED

logger = logging.getLogger(__name__)

_DIRECTIONS_URL = "https://maps.googleapis.com/maps/api/directions/json"
_TIMEOUT = 15


class MapsService:
    """Google Maps Directions API client."""

    def __init__(self) -> None:
        self._api_key = GOOGLE_MAPS_API_KEY
        self._session = requests.Session()

    @property
    def is_available(self) -> bool:
        return MAPS_ENABLED

    def get_directions(
        self,
        origin: str,
        destination: str,
        mode: str = "driving",
        alternatives: bool = True,
    ) -> dict[str, Any]:
        """
        Get directions between origin and destination.

        Returns dict with keys: routes, distance, duration, steps, polyline,
        traffic_duration, alternates.
        """
        if not self.is_available:
            return self._demo_directions(origin, destination, mode)

        params: dict[str, Any] = {
            "origin": origin,
            "destination": destination,
            "mode": mode,
            "alternatives": str(alternatives).lower(),
            "departure_time": "now",
            "key": self._api_key,
        }

        try:
            resp = self._session.get(_DIRECTIONS_URL, params=params, timeout=_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as exc:
            logger.error("Google Maps Directions request failed: %s", exc)
            return self._demo_directions(origin, destination, mode)

        if data.get("status") != "OK":
            logger.warning("Directions API status: %s", data.get("status"))
            return self._demo_directions(origin, destination, mode)

        return self._parse_directions(data)

    def get_traffic(self, origin: str, destination: str) -> dict[str, Any]:
        """Get traffic-aware travel information."""
        result = self.get_directions(origin, destination, mode="driving")
        return {
            "distance": result.get("distance", "N/A"),
            "normal_duration": result.get("duration", "N/A"),
            "traffic_duration": result.get("traffic_duration", result.get("duration", "N/A")),
            "traffic_level": self._estimate_traffic_level(
                result.get("duration_value", 0),
                result.get("traffic_duration_value", 0),
            ),
        }

    @staticmethod
    def _parse_directions(data: dict[str, Any]) -> dict[str, Any]:
        """Parse the Google Directions API response."""
        routes = data.get("routes", [])
        if not routes:
            return {"routes": [], "distance": "N/A", "duration": "N/A", "steps": []}

        primary = routes[0]
        leg = primary.get("legs", [{}])[0]

        steps = []
        for step in leg.get("steps", []):
            steps.append(
                {
                    "instruction": step.get("html_instructions", ""),
                    "distance": step.get("distance", {}).get("text", ""),
                    "duration": step.get("duration", {}).get("text", ""),
                    "travel_mode": step.get("travel_mode", ""),
                }
            )

        result: dict[str, Any] = {
            "distance": leg.get("distance", {}).get("text", "N/A"),
            "distance_value": leg.get("distance", {}).get("value", 0),
            "duration": leg.get("duration", {}).get("text", "N/A"),
            "duration_value": leg.get("duration", {}).get("value", 0),
            "start_address": leg.get("start_address", ""),
            "end_address": leg.get("end_address", ""),
            "steps": steps,
            "polyline": primary.get("overview_polyline", {}).get("points", ""),
            "routes": [],
        }

        traffic_dur = leg.get("duration_in_traffic", {})
        if traffic_dur:
            result["traffic_duration"] = traffic_dur.get("text", result["duration"])
            result["traffic_duration_value"] = traffic_dur.get("value", result["duration_value"])

        for idx, route in enumerate(routes):
            route_leg = route.get("legs", [{}])[0]
            result["routes"].append(
                {
                    "index": idx,
                    "summary": route.get("summary", f"Route {idx + 1}"),
                    "distance": route_leg.get("distance", {}).get("text", "N/A"),
                    "duration": route_leg.get("duration", {}).get("text", "N/A"),
                    "polyline": route.get("overview_polyline", {}).get("points", ""),
                }
            )

        return result

    @staticmethod
    def _estimate_traffic_level(normal_seconds: int, traffic_seconds: int) -> str:
        """Estimate traffic level based on duration difference."""
        if normal_seconds <= 0 or traffic_seconds <= 0:
            return "Unknown"
        ratio = traffic_seconds / normal_seconds
        if ratio < 1.1:
            return "Low"
        if ratio < 1.3:
            return "Moderate"
        if ratio < 1.6:
            return "Heavy"
        return "Severe"

    @staticmethod
    def _demo_directions(origin: str, destination: str, mode: str = "driving") -> dict[str, Any]:
        """Return demo directions when API is unavailable."""
        return {
            "distance": "24.3 km",
            "distance_value": 24300,
            "duration": "35 mins",
            "duration_value": 2100,
            "traffic_duration": "45 mins",
            "traffic_duration_value": 2700,
            "start_address": origin or "City Center",
            "end_address": destination or "MetLife Stadium",
            "polyline": "",
            "steps": [
                {
                    "instruction": f"Head north on Main St toward the {mode} route",
                    "distance": "2.1 km",
                    "duration": "4 mins",
                    "travel_mode": mode.upper(),
                },
                {
                    "instruction": "Take the I-95 N ramp to Stadium District",
                    "distance": "15.7 km",
                    "duration": "18 mins",
                    "travel_mode": mode.upper(),
                },
                {
                    "instruction": "Take exit 16W toward MetLife Stadium",
                    "distance": "3.2 km",
                    "duration": "5 mins",
                    "travel_mode": mode.upper(),
                },
                {
                    "instruction": "Continue onto Stadium Road",
                    "distance": "1.8 km",
                    "duration": "4 mins",
                    "travel_mode": mode.upper(),
                },
                {
                    "instruction": "Arrive at MetLife Stadium parking area",
                    "distance": "1.5 km",
                    "duration": "4 mins",
                    "travel_mode": mode.upper(),
                },
            ],
            "routes": [
                {
                    "index": 0,
                    "summary": "I-95 N (Recommended)",
                    "distance": "24.3 km",
                    "duration": "35 mins",
                    "polyline": "",
                },
                {
                    "index": 1,
                    "summary": "Route 3 W (Alternative)",
                    "distance": "27.1 km",
                    "duration": "40 mins",
                    "polyline": "",
                },
                {
                    "index": 2,
                    "summary": "NJ Turnpike (Toll)",
                    "distance": "22.0 km",
                    "duration": "30 mins",
                    "polyline": "",
                },
            ],
        }


maps_service = MapsService()
