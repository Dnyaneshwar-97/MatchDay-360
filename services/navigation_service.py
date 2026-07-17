"""Indoor stadium navigation using NetworkX for MatchDay 360."""

from __future__ import annotations

import logging
from typing import Any

import networkx as nx
import streamlit as st

from utils.helpers import format_duration, load_json

logger = logging.getLogger(__name__)


class NavigationService:
    """Weighted NetworkX graph for indoor stadium navigation with Dijkstra."""

    def __init__(self) -> None:
        self._graph: nx.Graph | None = None
        self._accessible_graph: nx.Graph | None = None
        self._layout: dict[str, Any] = {}
        self._initialize()

    def _initialize(self) -> None:
        """Build the navigation graph from stadium_layout.json."""
        data = load_json("stadium_layout.json")
        if not data:
            logger.warning("stadium_layout.json not found, using built-in layout")
            data = self._default_layout()

        self._layout = data
        self._graph = self._build_graph(data, wheelchair=False)
        self._accessible_graph = self._build_graph(data, wheelchair=True)
        logger.info(
            "Navigation graph: %d nodes, %d edges",
            self._graph.number_of_nodes(),
            self._graph.number_of_edges(),
        )

    @staticmethod
    def _build_graph(data: dict[str, Any], wheelchair: bool = False) -> nx.Graph:
        """Build a NetworkX graph from layout data."""
        g = nx.Graph()

        for node in data.get("nodes", []):
            g.add_node(
                node["id"],
                label=node.get("label", node["id"]),
                x=node.get("x", 0),
                y=node.get("y", 0),
                node_type=node.get("type", "general"),
                accessible=node.get("accessible", True),
            )

        for edge in data.get("edges", []):
            if wheelchair and edge.get("stairs", False):
                continue
            weight = edge.get("weight", 30)
            if wheelchair and edge.get("ramp", False):
                weight = int(weight * 1.2)
            g.add_edge(
                edge["source"],
                edge["target"],
                weight=weight,
                distance=edge.get("distance", 50),
                stairs=edge.get("stairs", False),
                ramp=edge.get("ramp", False),
                elevator=edge.get("elevator", False),
                description=edge.get("description", ""),
            )
        return g

    @property
    def nodes(self) -> list[str]:
        """Return list of all node IDs."""
        if self._graph is None:
            return []
        return list(self._graph.nodes)

    @property
    def node_details(self) -> list[dict[str, Any]]:
        """Return detailed info for each node."""
        if self._graph is None:
            return []
        result = []
        for node_id, attrs in self._graph.nodes(data=True):
            result.append({"id": node_id, **attrs})
        return result

    def find_shortest_path(
        self, start: str, end: str, wheelchair: bool = False
    ) -> dict[str, Any]:
        """
        Find the shortest path using Dijkstra's algorithm.

        Returns dict with: path, total_time, total_distance, steps, accessible.
        """
        graph = self._accessible_graph if wheelchair else self._graph
        if graph is None:
            return {"path": [], "total_time": 0, "total_distance": 0, "steps": [], "error": "Graph not initialized"}

        if start not in graph.nodes:
            return {"path": [], "total_time": 0, "total_distance": 0, "steps": [], "error": f"Unknown location: {start}"}
        if end not in graph.nodes:
            return {"path": [], "total_time": 0, "total_distance": 0, "steps": [], "error": f"Unknown location: {end}"}

        try:
            path = nx.dijkstra_path(graph, start, end, weight="weight")
            total_time = nx.dijkstra_path_length(graph, start, end, weight="weight")
        except nx.NetworkXNoPath:
            return {
                "path": [],
                "total_time": 0,
                "total_distance": 0,
                "steps": [],
                "error": f"No {'accessible ' if wheelchair else ''}path between {start} and {end}",
            }

        steps = []
        total_distance = 0
        for i in range(len(path) - 1):
            edge = graph[path[i]][path[i + 1]]
            dist = edge.get("distance", 50)
            total_distance += dist
            step_info: dict[str, Any] = {
                "from": path[i],
                "to": path[i + 1],
                "time_seconds": edge.get("weight", 30),
                "time_display": format_duration(edge.get("weight", 30)),
                "distance_meters": dist,
                "description": edge.get("description", f"Walk from {path[i]} to {path[i + 1]}"),
            }
            if edge.get("stairs"):
                step_info["note"] = "Stairs"
            elif edge.get("ramp"):
                step_info["note"] = "Ramp available"
            elif edge.get("elevator"):
                step_info["note"] = "Elevator"
            steps.append(step_info)

        return {
            "path": path,
            "total_time": int(total_time),
            "total_time_display": format_duration(int(total_time)),
            "total_distance": total_distance,
            "steps": steps,
            "accessible": wheelchair,
        }

    def get_node_coordinates(self) -> dict[str, tuple[float, float]]:
        """Return mapping of node ID to (x, y) coordinates."""
        if self._graph is None:
            return {}
        return {
            node: (attrs.get("x", 0), attrs.get("y", 0))
            for node, attrs in self._graph.nodes(data=True)
        }

    def get_edge_list(self, wheelchair: bool = False) -> list[dict[str, Any]]:
        """Return all edges with attributes."""
        graph = self._accessible_graph if wheelchair else self._graph
        if graph is None:
            return []
        edges = []
        for u, v, attrs in graph.edges(data=True):
            edges.append({"source": u, "target": v, **attrs})
        return edges

    @staticmethod
    def _default_layout() -> dict[str, Any]:
        """Fallback layout if JSON is missing."""
        return {
            "nodes": [
                {"id": "Gate A", "label": "Gate A", "x": 0, "y": 0, "type": "gate", "accessible": True},
                {"id": "Gate B", "label": "Gate B", "x": 400, "y": 0, "type": "gate", "accessible": True},
                {"id": "Gate C", "label": "Gate C", "x": 800, "y": 0, "type": "gate", "accessible": True},
                {"id": "Lobby", "label": "Lobby", "x": 400, "y": 200, "type": "hall", "accessible": True},
                {"id": "Food Court A", "label": "Food Court A", "x": 100, "y": 300, "type": "food", "accessible": True},
                {"id": "Food Court B", "label": "Food Court B", "x": 700, "y": 300, "type": "food", "accessible": True},
                {"id": "Restroom", "label": "Restroom", "x": 400, "y": 350, "type": "facility", "accessible": True},
                {"id": "Medical", "label": "Medical", "x": 550, "y": 350, "type": "facility", "accessible": True},
                {"id": "Section A", "label": "Section A", "x": 100, "y": 500, "type": "seating", "accessible": True},
                {"id": "Section B", "label": "Section B", "x": 400, "y": 500, "type": "seating", "accessible": True},
                {"id": "Section C", "label": "Section C", "x": 700, "y": 500, "type": "seating", "accessible": True},
                {"id": "VIP", "label": "VIP Lounge", "x": 400, "y": 600, "type": "vip", "accessible": True},
                {"id": "Exit", "label": "Exit", "x": 400, "y": 700, "type": "exit", "accessible": True},
            ],
            "edges": [
                {"source": "Gate A", "target": "Lobby", "weight": 45, "distance": 80, "stairs": False, "ramp": True, "description": "Main corridor from Gate A to Lobby"},
                {"source": "Gate B", "target": "Lobby", "weight": 30, "distance": 50, "stairs": False, "ramp": True, "description": "Direct path from Gate B to Lobby"},
                {"source": "Gate C", "target": "Lobby", "weight": 45, "distance": 80, "stairs": False, "ramp": True, "description": "Main corridor from Gate C to Lobby"},
                {"source": "Lobby", "target": "Food Court A", "weight": 40, "distance": 65, "stairs": False, "description": "Left wing to Food Court A"},
                {"source": "Lobby", "target": "Food Court B", "weight": 40, "distance": 65, "stairs": False, "description": "Right wing to Food Court B"},
                {"source": "Lobby", "target": "Restroom", "weight": 20, "distance": 30, "stairs": False, "description": "Short walk to restroom area"},
                {"source": "Lobby", "target": "Medical", "weight": 25, "distance": 35, "stairs": False, "description": "Path to medical station"},
                {"source": "Food Court A", "target": "Section A", "weight": 60, "distance": 100, "stairs": True, "description": "Stairs down to Section A"},
                {"source": "Food Court A", "target": "Section A", "weight": 75, "distance": 120, "stairs": False, "ramp": True, "description": "Ramp down to Section A"},
                {"source": "Lobby", "target": "Section B", "weight": 55, "distance": 90, "stairs": True, "description": "Stairs down to Section B"},
                {"source": "Lobby", "target": "Section B", "weight": 70, "distance": 110, "stairs": False, "ramp": True, "elevator": True, "description": "Elevator to Section B"},
                {"source": "Food Court B", "target": "Section C", "weight": 60, "distance": 100, "stairs": True, "description": "Stairs down to Section C"},
                {"source": "Food Court B", "target": "Section C", "weight": 75, "distance": 120, "stairs": False, "ramp": True, "description": "Ramp down to Section C"},
                {"source": "Section A", "target": "VIP", "weight": 50, "distance": 70, "stairs": False, "description": "Corridor to VIP Lounge"},
                {"source": "Section B", "target": "VIP", "weight": 35, "distance": 50, "stairs": False, "description": "Direct access to VIP Lounge"},
                {"source": "Section C", "target": "VIP", "weight": 50, "distance": 70, "stairs": False, "description": "Corridor to VIP Lounge"},
                {"source": "VIP", "target": "Exit", "weight": 45, "distance": 60, "stairs": False, "ramp": True, "description": "VIP exit path"},
                {"source": "Section A", "target": "Exit", "weight": 70, "distance": 110, "stairs": False, "ramp": True, "description": "Section A exit route"},
                {"source": "Section B", "target": "Exit", "weight": 60, "distance": 90, "stairs": False, "ramp": True, "description": "Section B exit route"},
                {"source": "Section C", "target": "Exit", "weight": 70, "distance": 110, "stairs": False, "ramp": True, "description": "Section C exit route"},
                {"source": "Restroom", "target": "Medical", "weight": 15, "distance": 20, "stairs": False, "description": "Adjacent facilities"},
                {"source": "Gate A", "target": "Food Court A", "weight": 35, "distance": 55, "stairs": False, "description": "Direct path from Gate A to Food Court A"},
                {"source": "Gate C", "target": "Food Court B", "weight": 35, "distance": 55, "stairs": False, "description": "Direct path from Gate C to Food Court B"},
            ],
        }


@st.cache_resource
def get_navigation_service() -> NavigationService:
    """Cached singleton for the navigation service."""
    return NavigationService()


navigation_service = get_navigation_service()
