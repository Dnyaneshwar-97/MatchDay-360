"""Crowd simulation service for MatchDay 360."""

from __future__ import annotations

import logging
import random
from typing import Any

from utils.helpers import load_json

logger = logging.getLogger(__name__)


class CrowdService:
    """Load and randomize crowd density data from crowd.json."""

    def __init__(self) -> None:
        self._base_data: dict[str, Any] = {}
        self._load_data()

    def _load_data(self) -> None:
        """Load base crowd data from JSON."""
        data = load_json("crowd.json")
        if isinstance(data, dict) and data:
            self._base_data = data
        else:
            self._base_data = self._default_data()
        logger.info("Crowd data loaded with %d categories", len(self._base_data))

    @staticmethod
    def _randomize(base: int, variance: int = 15) -> int:
        """Add random variance to a base percentage (clamped to 0-100)."""
        return max(0, min(100, base + random.randint(-variance, variance)))

    def get_gate_crowd(self) -> dict[str, int]:
        """Return current crowd levels for each gate (%)."""
        gates = self._base_data.get("gates", {})
        return {
            gate: self._randomize(level)
            for gate, level in gates.items()
        }

    def get_food_crowd(self) -> dict[str, int]:
        """Return current crowd levels for food courts (%)."""
        food = self._base_data.get("food_courts", {})
        return {
            court: self._randomize(level)
            for court, level in food.items()
        }

    def get_exit_crowd(self) -> dict[str, int]:
        """Return current crowd levels for exit points (%)."""
        exits = self._base_data.get("exits", {})
        return {
            exit_name: self._randomize(level)
            for exit_name, level in exits.items()
        }

    def get_section_crowd(self) -> dict[str, int]:
        """Return current crowd levels for seating sections (%)."""
        sections = self._base_data.get("sections", {})
        return {
            section: self._randomize(level)
            for section, level in sections.items()
        }

    def get_restroom_crowd(self) -> dict[str, int]:
        """Return current crowd levels for restrooms (%)."""
        restrooms = self._base_data.get("restrooms", {})
        return {
            location: self._randomize(level)
            for location, level in restrooms.items()
        }

    def get_least_crowded_gate(self) -> tuple[str, int]:
        """Return the gate with the lowest crowd level."""
        gate_crowds = self.get_gate_crowd()
        if not gate_crowds:
            return ("Gate B", 45)
        least = min(gate_crowds, key=gate_crowds.get)  # type: ignore[arg-type]
        return (least, gate_crowds[least])

    def get_all_crowd_data(self) -> dict[str, Any]:
        """Return a full snapshot of all crowd levels."""
        return {
            "gates": self.get_gate_crowd(),
            "food_courts": self.get_food_crowd(),
            "exits": self.get_exit_crowd(),
            "sections": self.get_section_crowd(),
            "restrooms": self.get_restroom_crowd(),
            "recommended_gate": self.get_least_crowded_gate(),
        }

    def get_crowd_summary(self) -> str:
        """Generate a text summary of current crowd levels."""
        data = self.get_all_crowd_data()
        gate_name, gate_pct = data["recommended_gate"]
        lines = [
            "Current Crowd Levels:",
            "",
            "Gates:",
        ]
        for gate, pct in data["gates"].items():
            bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
            lines.append(f"  {gate}: {bar} {pct}%")

        lines.extend(["", "Food Courts:"])
        for court, pct in data["food_courts"].items():
            lines.append(f"  {court}: {pct}%")

        lines.extend([
            "",
            f"Recommendation: Enter via {gate_name} ({gate_pct}% capacity)",
        ])
        return "\n".join(lines)

    @staticmethod
    def _default_data() -> dict[str, Any]:
        """Fallback crowd data."""
        return {
            "gates": {
                "Gate A": 65,
                "Gate B": 45,
                "Gate C": 72,
            },
            "food_courts": {
                "Food Court A": 58,
                "Food Court B": 42,
            },
            "exits": {
                "Exit North": 35,
                "Exit South": 50,
                "Exit East": 28,
                "Exit West": 62,
            },
            "sections": {
                "Section A": 78,
                "Section B": 85,
                "Section C": 70,
                "VIP": 55,
            },
            "restrooms": {
                "Lobby Restroom": 40,
                "Gate A Restroom": 55,
                "Gate C Restroom": 30,
            },
        }


crowd_service = CrowdService()
