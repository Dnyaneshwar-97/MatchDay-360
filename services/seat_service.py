"""Seat finding and management service for MatchDay 360."""

from __future__ import annotations

import logging
from typing import Any

from utils.constants import SEAT_ROWS, SEAT_SECTIONS, SEATS_PER_ROW
from utils.helpers import load_json

logger = logging.getLogger(__name__)


class SeatService:
    """Load seat data and provide seat-finding and amenity lookup."""

    def __init__(self) -> None:
        self._seats: dict[str, Any] = {}
        self._load_data()

    def _load_data(self) -> None:
        """Load seat map from seats.json."""
        data = load_json("seats.json")
        if isinstance(data, dict) and data:
            self._seats = data
        else:
            self._seats = self._generate_default_seats()
        logger.info("Seat data loaded for %d sections", len(self._seats.get("sections", {})))

    def find_seat(
        self, section: str, row: str, number: int
    ) -> dict[str, Any] | None:
        """
        Find a specific seat and return its details.

        Returns dict with: section, row, number, x, y, status, amenities.
        """
        section_key = section.upper()
        row_key = row.upper()

        sections = self._seats.get("sections", {})
        section_data = sections.get(section_key)
        if not section_data:
            return None

        rows = section_data.get("rows", {})
        row_data = rows.get(row_key)
        if not row_data:
            return None

        seats_list = row_data.get("seats", [])
        for seat in seats_list:
            if seat.get("number") == number:
                return {
                    "section": section_key,
                    "row": row_key,
                    "number": number,
                    "x": seat.get("x", 0),
                    "y": seat.get("y", 0),
                    "status": seat.get("status", "available"),
                    "type": seat.get("type", "standard"),
                    "label": f"Section {section_key}, Row {row_key}, Seat {number}",
                }
        return None

    def get_nearest_amenities(self, seat: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """
        Get nearest amenities relative to a seat.

        If no seat provided, returns general amenities.
        """
        section = seat.get("section", "B") if seat else "B"

        section_amenities = {
            "A": [
                {"name": "Restroom (West)", "distance": "30m", "direction": "Left"},
                {"name": "Food Court A", "distance": "45m", "direction": "Upper Left"},
                {"name": "Medical Station", "distance": "60m", "direction": "Center"},
                {"name": "Exit (West)", "distance": "80m", "direction": "Left"},
            ],
            "B": [
                {"name": "Restroom (Central)", "distance": "25m", "direction": "Behind"},
                {"name": "Food Court A", "distance": "50m", "direction": "Left"},
                {"name": "Food Court B", "distance": "50m", "direction": "Right"},
                {"name": "Medical Station", "distance": "35m", "direction": "Behind Right"},
                {"name": "VIP Lounge", "distance": "40m", "direction": "Below"},
            ],
            "C": [
                {"name": "Restroom (East)", "distance": "30m", "direction": "Right"},
                {"name": "Food Court B", "distance": "45m", "direction": "Upper Right"},
                {"name": "Medical Station", "distance": "60m", "direction": "Center"},
                {"name": "Exit (East)", "distance": "80m", "direction": "Right"},
            ],
        }

        return section_amenities.get(section, section_amenities["B"])

    def get_section_overview(self, section: str) -> dict[str, Any]:
        """Get overview of a section: total seats, capacity, fill rate."""
        section_key = section.upper()
        sections = self._seats.get("sections", {})
        section_data = sections.get(section_key, {})

        total = 0
        occupied = 0
        for row_data in section_data.get("rows", {}).values():
            for seat in row_data.get("seats", []):
                total += 1
                if seat.get("status") == "occupied":
                    occupied += 1

        return {
            "section": section_key,
            "total_seats": total,
            "occupied": occupied,
            "available": total - occupied,
            "fill_rate": round((occupied / total * 100) if total > 0 else 0, 1),
            "price_range": section_data.get("price_range", "$50 - $200"),
            "view_quality": section_data.get("view_quality", "Standard"),
        }

    def get_all_sections(self) -> list[str]:
        """Return list of all section names."""
        return list(self._seats.get("sections", {}).keys())

    def get_section_rows(self, section: str) -> list[str]:
        """Return list of row names for a section."""
        section_data = self._seats.get("sections", {}).get(section.upper(), {})
        return list(section_data.get("rows", {}).keys())

    @staticmethod
    def _default_amenities() -> list[dict[str, Any]]:
        return [
            {"name": "Restroom", "distance": "30m"},
            {"name": "Food Court", "distance": "50m"},
            {"name": "Medical Station", "distance": "60m"},
        ]

    @staticmethod
    def _generate_default_seats() -> dict[str, Any]:
        """Generate default seat data for sections A-C, rows A-J, 20 seats each."""
        import random as rng

        price_map = {"A": "$75 - $350", "B": "$50 - $250", "C": "$40 - $200"}
        view_map = {"A": "Premium", "B": "Standard", "C": "Economy"}
        premium_rows = {"A", "B"}

        sections: dict[str, Any] = {}
        for s_idx, section in enumerate(SEAT_SECTIONS):
            rows: dict[str, Any] = {}
            base_x = s_idx * 300 + 50
            for r_idx, row in enumerate(SEAT_ROWS):
                seat_type = "premium" if row in premium_rows else "standard"
                seats = [
                    {
                        "number": n,
                        "x": base_x + (n - 1) * 14,
                        "y": 450 + r_idx * 18,
                        "status": "occupied" if rng.random() < 0.6 else "available",
                        "type": seat_type,
                    }
                    for n in range(1, SEATS_PER_ROW + 1)
                ]
                rows[row] = {"seats": seats}
            sections[section] = {
                "rows": rows,
                "price_range": price_map.get(section, "$40 - $200"),
                "view_quality": view_map.get(section, "Economy"),
            }

        return {
            "sections": sections,
            "amenities": [
                {"name": "Restroom", "distance": "30m"},
                {"name": "Food Court", "distance": "50m"},
                {"name": "Medical Station", "distance": "60m"},
            ],
        }


seat_service = SeatService()
