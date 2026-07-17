"""Accessibility page with wheelchair mode for MatchDay 360."""

from __future__ import annotations

import logging
from typing import Any

import networkx as nx
import streamlit as st

from utils.constants import STADIUM_NODES
from utils.helpers import format_duration, load_json
from utils.ui_components import section_header

logger = logging.getLogger(__name__)


def _build_accessible_graph() -> tuple[nx.Graph, dict[str, dict[str, float]]]:
    """Build an accessibility-only navigation graph (no stair edges)."""
    data = load_json("stadium_layout.json")
    G = nx.Graph()
    positions: dict[str, dict[str, float]] = {}

    nodes = data.get("nodes", []) if isinstance(data, dict) else []
    for node in nodes:
        name = node.get("id") or node.get("name", "")
        if not name:
            continue
        G.add_node(name, type=node.get("type", "hub"))
        positions[name] = {"x": node.get("x", 50), "y": node.get("y", 50)}

    if not nodes:
        for i, name in enumerate(STADIUM_NODES):
            G.add_node(name)
            positions[name] = {"x": (i % 5) * 25, "y": (i // 5) * 30}

    edges = data.get("edges", []) if isinstance(data, dict) else []
    for edge in edges:
        if edge.get("accessible", True):
            G.add_edge(edge["source"], edge["target"], weight=edge.get("weight", 60))

    return G, positions


ACCESSIBILITY_FEATURES: list[dict[str, str]] = [
    {"icon": "♿", "title": "Wheelchair Accessible Entrances", "desc": "All main gates (A, B, C) have wheelchair-accessible ramps and wide entry points. Gate B has the widest accessible lane."},
    {"icon": "🛗", "title": "Elevators & Ramps", "desc": "Elevators connect all stadium levels. Ramps are available at every section transition. No stairs required for any route when wheelchair mode is active."},
    {"icon": "🚻", "title": "Accessible Restrooms", "desc": "Accessible restrooms are located near each gate and in every section concourse. Companion restrooms are available in the Lobby area."},
    {"icon": "💺", "title": "Dedicated Seating", "desc": "Wheelchair-accessible seating areas in Sections A, B, and C with companion seats. Row A in each section has accessible positions."},
    {"icon": "🎧", "title": "Hearing Loop System", "desc": "Induction loop systems installed throughout the stadium. Compatible with hearing aids and cochlear implants. Audio descriptions available for the visually impaired."},
    {"icon": "🐕", "title": "Service Animals", "desc": "Service animals are welcome throughout the stadium. Relief areas are located near Gate A and Gate C with water stations."},
    {"icon": "📞", "title": "Guest Services", "desc": "Dedicated accessibility desk at the Lobby. Staff trained in sign language. Wheelchair loans available on request (limited supply)."},
    {"icon": "🅿️", "title": "Accessible Parking", "desc": "All parking lots have designated accessible spaces. Lot P4 (VIP) and Lot P1 (Premium) are closest to wheelchair-accessible gates."},
]


def render_accessibility_page() -> None:
    """Render the Accessibility page with wheelchair mode toggle."""
    wheelchair_mode = st.session_state.get("wheelchair_mode", False)

    st.markdown(
        """
        <div class="mb-6 animate-fade-in">
            <h1 class="text-3xl font-bold text-white mb-2">
                ♿ <span class="gradient-text">Accessibility</span>
            </h1>
            <p class="text-gray-400">
                MatchDay 360 is committed to making the stadium experience inclusive for everyone.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([1, 3])
    with col1:
        new_wheelchair = st.toggle(
            "Wheelchair Mode",
            value=wheelchair_mode,
            key="wheelchair_toggle",
        )
        if new_wheelchair != wheelchair_mode:
            st.session_state["wheelchair_mode"] = new_wheelchair
            st.rerun()
    with col2:
        status_color = "fifa-green" if wheelchair_mode else "gray-400"
        status_text = "ACTIVE — Routes avoid stairs, prefer ramps and elevators" if wheelchair_mode else "Inactive — Enable for accessibility-optimized navigation"
        st.markdown(
            f"""
            <div class="glass-card p-4 border-l-4 border-{status_color}">
                <span class="text-{status_color} font-semibold text-sm">{status_text}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if wheelchair_mode:
        st.markdown(
            """
            <div class="glass-card p-6 mb-6 border-l-4 border-fifa-green animate-fade-in">
                <h3 class="text-white font-semibold mb-3">♿ Wheelchair Mode Benefits</h3>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <div class="flex items-start gap-2">
                        <span class="text-fifa-green">✓</span>
                        <span class="text-gray-300 text-sm">Navigation avoids all stairs</span>
                    </div>
                    <div class="flex items-start gap-2">
                        <span class="text-fifa-green">✓</span>
                        <span class="text-gray-300 text-sm">Routes prefer ramps and elevators</span>
                    </div>
                    <div class="flex items-start gap-2">
                        <span class="text-fifa-green">✓</span>
                        <span class="text-gray-300 text-sm">Accessible restrooms highlighted</span>
                    </div>
                    <div class="flex items-start gap-2">
                        <span class="text-fifa-green">✓</span>
                        <span class="text-gray-300 text-sm">Wider gate lanes recommended</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(section_header("Accessible Route Finder"), unsafe_allow_html=True)

        try:
            G, positions = _build_accessible_graph()
        except Exception:
            logger.exception("Failed to build accessible graph")
            st.error("Failed to load accessible routes.")
            G = None

        if G and G.number_of_nodes() > 0:
            available_nodes = sorted(G.nodes())
            col_start, col_end = st.columns(2)
            with col_start:
                a_start = st.selectbox("📍 From", available_nodes, index=0, key="acc_start")
            with col_end:
                default_end = available_nodes.index("Section B") if "Section B" in available_nodes else 1
                a_end = st.selectbox("🎯 To", available_nodes, index=default_end, key="acc_end")

            if a_start != a_end:
                try:
                    path = nx.dijkstra_path(G, a_start, a_end, weight="weight")
                    total = nx.dijkstra_path_length(G, a_start, a_end, weight="weight")

                    st.markdown(
                        f"""
                        <div class="glass-card p-4 mb-4">
                            <div class="grid grid-cols-3 gap-4 text-center">
                                <div>
                                    <div class="text-gray-400 text-xs">From</div>
                                    <div class="text-white font-bold">{a_start}</div>
                                </div>
                                <div>
                                    <div class="text-gray-400 text-xs">Accessible Walking Time</div>
                                    <div class="text-fifa-green font-bold text-xl">{format_duration(int(total))}</div>
                                </div>
                                <div>
                                    <div class="text-gray-400 text-xs">To</div>
                                    <div class="text-white font-bold">{a_end}</div>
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
                        steps_html += f"""
                        <div class="flex items-center gap-3 mb-2">
                            <div class="w-8 h-8 rounded-full bg-fifa-green/20 flex items-center justify-center
                                        text-fifa-green text-sm font-bold flex-shrink-0">{i + 1}</div>
                            <div class="flex-1">
                                <span class="text-white">{path[i]}</span>
                                <span class="text-gray-400 mx-2">→</span>
                                <span class="text-white">{path[i + 1]}</span>
                            </div>
                            <span class="text-gray-400 text-sm">{format_duration(int(weight))}</span>
                            <span class="text-fifa-green text-sm">♿✓</span>
                        </div>
                        """
                    st.markdown(
                        f'<div class="glass-card p-4 mb-4">{steps_html}</div>',
                        unsafe_allow_html=True,
                    )

                except nx.NetworkXNoPath:
                    st.error(f"No accessible path between {a_start} and {a_end}. Some areas may only be reachable via stairs.")
                except Exception:
                    logger.exception("Accessible route calculation failed")
                    st.error("Failed to calculate accessible route.")
            else:
                st.warning("Please select different start and end locations.")

    st.markdown(section_header("Accessibility Features", "Stadium accessibility information"), unsafe_allow_html=True)
    feat_cols = st.columns(4)
    for i, feat in enumerate(ACCESSIBILITY_FEATURES):
        with feat_cols[i % 4]:
            st.markdown(
                f"""<div style="background:rgba(26,35,50,0.8);border:1px solid rgba(255,255,255,0.1);
                            border-radius:0.75rem;padding:1.25rem;margin-bottom:8px;">
                    <div style="font-size:1.75rem;margin-bottom:12px;">{feat["icon"]}</div>
                    <div style="color:#fff;font-weight:600;margin-bottom:8px;">{feat["title"]}</div>
                    <div style="color:#9ca3af;font-size:13px;line-height:1.5;">{feat["desc"]}</div>
                </div>""",
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div class="glass-card p-6 border-l-4 border-fifa-blue">
            <h3 class="text-white font-semibold mb-2">📋 Quick Accessibility Contacts</h3>
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                <div>
                    <div class="text-gray-400">Guest Services</div>
                    <div class="text-white">Lobby — Main Desk</div>
                </div>
                <div>
                    <div class="text-gray-400">Medical Emergency</div>
                    <div class="text-white">Medical Station — Lobby Level</div>
                </div>
                <div>
                    <div class="text-gray-400">Wheelchair Assistance</div>
                    <div class="text-white">Available at all Gates</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
