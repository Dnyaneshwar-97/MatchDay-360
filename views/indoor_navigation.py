"""Indoor Navigation page with NetworkX graph visualization for MatchDay 360."""

from __future__ import annotations

import logging
from typing import Any

import networkx as nx
import plotly.graph_objects as go
import streamlit as st

from utils.constants import STADIUM_NODES
from utils.helpers import format_duration, load_json
from utils.ui_components import section_header

logger = logging.getLogger(__name__)


def _build_graph(wheelchair: bool = False) -> tuple[nx.Graph, dict[str, dict[str, float]]]:
    """Build the stadium navigation graph from JSON data."""
    data = load_json("stadium_layout.json")
    G = nx.Graph()

    node_positions: dict[str, dict[str, float]] = {}
    nodes = data.get("nodes", []) if isinstance(data, dict) else []
    for node in nodes:
        name = node["name"]
        G.add_node(name, type=node.get("type", "hub"))
        node_positions[name] = {"x": node.get("x", 50), "y": node.get("y", 50)}

    if not nodes:
        for i, name in enumerate(STADIUM_NODES):
            G.add_node(name)
            node_positions[name] = {"x": (i % 5) * 25, "y": (i // 5) * 30}

    edges = data.get("edges", []) if isinstance(data, dict) else []
    for edge in edges:
        if wheelchair and not edge.get("accessible", True):
            continue
        G.add_edge(
            edge["source"],
            edge["target"],
            weight=edge.get("weight", 60),
            accessible=edge.get("accessible", True),
        )

    return G, node_positions


def _find_shortest_path(
    G: nx.Graph, start: str, end: str
) -> tuple[list[str], float] | tuple[None, float]:
    """Find shortest path using Dijkstra's algorithm."""
    try:
        path = nx.dijkstra_path(G, start, end, weight="weight")
        total_weight = nx.dijkstra_path_length(G, start, end, weight="weight")
        return path, total_weight
    except nx.NetworkXNoPath:
        return None, 0.0
    except nx.NodeNotFound:
        return None, 0.0


def _create_graph_figure(
    G: nx.Graph,
    positions: dict[str, dict[str, float]],
    path: list[str] | None = None,
) -> go.Figure:
    """Create a Plotly figure of the stadium graph with optional highlighted path."""
    fig = go.Figure()

    for u, v, data in G.edges(data=True):
        if u not in positions or v not in positions:
            continue
        x0, y0 = positions[u]["x"], positions[u]["y"]
        x1, y1 = positions[v]["x"], positions[v]["y"]
        weight = data.get("weight", 60)
        accessible = data.get("accessible", True)

        is_path_edge = False
        if path:
            for i in range(len(path) - 1):
                if (path[i] == u and path[i + 1] == v) or (path[i] == v and path[i + 1] == u):
                    is_path_edge = True
                    break

        color = "#00A651" if is_path_edge else ("#326295" if accessible else "#D4AF37")
        width = 4 if is_path_edge else 1.5

        fig.add_trace(go.Scatter(
            x=[x0, x1, None], y=[y0, y1, None],
            mode="lines",
            line=dict(width=width, color=color),
            hoverinfo="text",
            text=f"{u} → {v}<br>Walking: {format_duration(int(weight))}",
            showlegend=False,
        ))

    node_x, node_y, node_text, node_colors, node_sizes = [], [], [], [], []
    type_colors = {
        "entrance": "#326295", "hub": "#D4AF37", "food": "#FF6B35",
        "facility": "#00A651", "seating": "#9B59B6", "premium": "#E74C3C",
        "exit": "#3498DB",
    }

    for node in G.nodes():
        if node not in positions:
            continue
        x, y = positions[node]["x"], positions[node]["y"]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)
        node_type = G.nodes[node].get("type", "hub")

        is_on_path = path and node in path
        node_colors.append("#00A651" if is_on_path else type_colors.get(node_type, "#7f8c8d"))
        node_sizes.append(20 if is_on_path else 14)

    fig.add_trace(go.Scatter(
        x=node_x, y=node_y,
        mode="markers+text",
        marker=dict(size=node_sizes, color=node_colors, line=dict(width=2, color="white")),
        text=node_text,
        textposition="top center",
        textfont=dict(size=10, color="white"),
        hoverinfo="text",
        showlegend=False,
    ))

    fig.update_layout(
        title=None,
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-10, 110]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-10, 110], autorange="reversed"),
        plot_bgcolor="rgba(11, 17, 32, 0.8)",
        paper_bgcolor="rgba(11, 17, 32, 0.0)",
        margin=dict(l=20, r=20, t=20, b=20),
        height=500,
        font=dict(color="white"),
    )
    return fig


def render_indoor_navigation_page() -> None:
    """Render the Indoor Navigation page."""
    wheelchair = st.session_state.get("wheelchair_mode", False)

    st.markdown(
        """
        <div class="mb-6 animate-fade-in">
            <h1 class="text-3xl font-bold text-white mb-2">
                🏟️ Indoor <span class="gradient-text">Navigation</span>
            </h1>
            <p class="text-gray-400">
                Find the shortest path between any two locations inside the stadium.
                Powered by Dijkstra's algorithm on a weighted graph.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        G, positions = _build_graph(wheelchair)
    except Exception:
        logger.exception("Failed to build navigation graph")
        st.error("Failed to load stadium layout. Please try again later.")
        return

    available_nodes = sorted(G.nodes())
    if not available_nodes:
        st.error("No stadium layout data available.")
        return

    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        start = st.selectbox("📍 Current Position", available_nodes, index=0, key="nav_start")
    with col2:
        default_end = available_nodes.index("Section B") if "Section B" in available_nodes else min(1, len(available_nodes) - 1)
        end = st.selectbox("🎯 Destination", available_nodes, index=default_end, key="nav_end")
    with col3:
        wheelchair_toggle = st.checkbox(
            "♿ Wheelchair Mode",
            value=wheelchair,
            key="nav_wheelchair",
        )
        if wheelchair_toggle != wheelchair:
            st.session_state["wheelchair_mode"] = wheelchair_toggle
            st.rerun()

    if wheelchair:
        st.markdown(
            """
            <div class="glass-card p-3 mb-4 border-l-4 border-fifa-green">
                <span class="text-fifa-green text-sm">♿ Wheelchair mode active — routes avoid stairs, prefer ramps and elevators</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if start == end:
        st.warning("Please select different start and end locations.")
        fig = _create_graph_figure(G, positions)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        return

    if wheelchair_toggle != wheelchair:
        G, positions = _build_graph(wheelchair_toggle)

    path, total_weight = _find_shortest_path(G, start, end)

    if path is None:
        st.error(f"No path found between {start} and {end}. " + (
            "Try disabling wheelchair mode for more routes." if wheelchair else
            "These locations may not be connected."
        ))
        fig = _create_graph_figure(G, positions)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        return

    st.markdown(
        f"""
        <div class="glass-card p-4 mb-6">
            <div class="grid grid-cols-3 gap-4 text-center">
                <div>
                    <div class="text-gray-400 text-xs uppercase">From</div>
                    <div class="text-white font-bold text-lg">{start}</div>
                </div>
                <div>
                    <div class="text-gray-400 text-xs uppercase">Walking Time</div>
                    <div class="text-fifa-green font-bold text-2xl">{format_duration(int(total_weight))}</div>
                </div>
                <div>
                    <div class="text-gray-400 text-xs uppercase">To</div>
                    <div class="text-white font-bold text-lg">{end}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    steps_html = ""
    for i in range(len(path) - 1):
        edge_data = G.get_edge_data(path[i], path[i + 1])
        weight = edge_data.get("weight", 60) if edge_data else 60
        accessible = edge_data.get("accessible", True) if edge_data else True
        access_icon = "♿✓" if accessible else "⚠️"
        steps_html += f"""
        <div class="flex items-center gap-3 mb-2">
            <div class="w-8 h-8 rounded-full bg-fifa-green/20 flex items-center justify-center
                        text-fifa-green text-sm font-bold flex-shrink-0">{i + 1}</div>
            <div class="flex-1">
                <span class="text-white font-semibold">{path[i]}</span>
                <span class="text-gray-400 mx-2">→</span>
                <span class="text-white font-semibold">{path[i + 1]}</span>
            </div>
            <div class="text-gray-400 text-sm">{format_duration(int(weight))}</div>
            <div class="text-sm">{access_icon}</div>
        </div>
        """

    st.markdown(
        f"""
        <div class="glass-card p-4 mb-6">
            <h3 class="text-white font-semibold mb-3">📋 Route Steps ({len(path) - 1} segments)</h3>
            {steps_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    fig = _create_graph_figure(G, positions, path)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    st.markdown(
        """
        <div class="glass-card p-4 mt-4">
            <h4 class="text-white font-semibold mb-2">🗺️ Legend</h4>
            <div class="grid grid-cols-2 md:grid-cols-4 gap-2 text-sm">
                <div class="flex items-center gap-2">
                    <div class="w-3 h-3 rounded-full" style="background: #326295"></div>
                    <span class="text-gray-400">Entrance</span>
                </div>
                <div class="flex items-center gap-2">
                    <div class="w-3 h-3 rounded-full" style="background: #D4AF37"></div>
                    <span class="text-gray-400">Hub / Non-accessible</span>
                </div>
                <div class="flex items-center gap-2">
                    <div class="w-3 h-3 rounded-full" style="background: #00A651"></div>
                    <span class="text-gray-400">Path / Facility</span>
                </div>
                <div class="flex items-center gap-2">
                    <div class="w-3 h-3 rounded-full" style="background: #9B59B6"></div>
                    <span class="text-gray-400">Seating Section</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
