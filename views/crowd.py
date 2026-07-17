"""Crowd Management page with charts and heatmaps for MatchDay 360."""

from __future__ import annotations

import logging
import random
from typing import Any

import plotly.graph_objects as go
import streamlit as st

from services.gemini_service import gemini_service
from utils.helpers import load_json
from utils.ui_components import progress_bar, section_header

logger = logging.getLogger(__name__)


def _get_crowd_data() -> dict[str, Any]:
    """Load crowd data with live simulation."""
    try:
        data = load_json("crowd.json")
        if isinstance(data, dict) and data:
            result = dict(data)
            for zone_key in ("gates", "food_courts", "exits", "sections"):
                zone = result.get(zone_key, {})
                result[zone_key] = {
                    k: min(100, max(10, v + random.randint(-8, 8)))
                    for k, v in zone.items()
                }
            return result
    except Exception:
        logger.exception("Failed to load crowd data")

    return {
        "gates": {"Gate A": 65, "Gate B": 45, "Gate C": 72},
        "food_courts": {"Food Court A": 55, "Food Court B": 38},
        "exits": {"Exit North": 30, "Exit South": 42, "Exit East": 25},
        "sections": {"Section A": 88, "Section B": 76, "Section C": 82},
        "peak_hours": {"entry": "17:00-18:30", "food": "18:00-19:30", "exit": "21:30-22:30"},
    }


def _crowd_color(pct: float) -> str:
    """Return a color based on crowd percentage."""
    if pct < 40:
        return "#00A651"
    if pct < 70:
        return "#D4AF37"
    return "#E74C3C"


def _create_bar_chart(data: dict[str, int], title: str) -> go.Figure:
    """Create a styled bar chart for crowd data."""
    labels = list(data.keys())
    values = list(data.values())
    colors = [_crowd_color(v) for v in values]

    fig = go.Figure(data=[go.Bar(
        x=labels, y=values,
        marker_color=colors,
        text=[f"{v}%" for v in values],
        textposition="outside",
        textfont=dict(color="white", size=12),
    )])
    fig.update_layout(
        title=dict(text=title, font=dict(color="white", size=16)),
        xaxis=dict(tickfont=dict(color="white"), showgrid=False),
        yaxis=dict(
            range=[0, 110], tickfont=dict(color="white"),
            showgrid=True, gridcolor="rgba(255,255,255,0.05)",
            title="Crowd %",
        ),
        plot_bgcolor="rgba(11, 17, 32, 0.8)",
        paper_bgcolor="rgba(11, 17, 32, 0.0)",
        margin=dict(l=40, r=20, t=50, b=40),
        height=350,
    )
    return fig


def _create_heatmap(crowd_data: dict[str, Any]) -> go.Figure:
    """Create a heatmap of all crowd zones."""
    zones: dict[str, dict[str, int]] = {}
    zone_labels = {"gates": "Gates", "food_courts": "Food Courts", "exits": "Exits", "sections": "Sections"}
    for key, label in zone_labels.items():
        zone = crowd_data.get(key, {})
        for name, val in zone.items():
            zones.setdefault(label, {})[name] = val

    all_locations: list[str] = []
    categories: list[str] = []
    values: list[list[int]] = []

    for cat, items in zones.items():
        for loc, val in items.items():
            if loc not in all_locations:
                all_locations.append(loc)
            categories.append(cat)

    z_matrix: list[list[int]] = []
    for cat_name in ["Gates", "Food Courts", "Exits", "Sections"]:
        row = []
        cat_data = zones.get(cat_name, {})
        for loc in all_locations:
            row.append(cat_data.get(loc, 0))
        z_matrix.append(row)

    fig = go.Figure(data=go.Heatmap(
        z=z_matrix,
        x=all_locations,
        y=["Gates", "Food Courts", "Exits", "Sections"],
        colorscale=[[0, "#00A651"], [0.5, "#D4AF37"], [1, "#E74C3C"]],
        text=[[f"{v}%" if v > 0 else "" for v in row] for row in z_matrix],
        texttemplate="%{text}",
        textfont=dict(size=12, color="white"),
        showscale=True,
        colorbar=dict(title="Crowd %", tickfont=dict(color="white"), titlefont=dict(color="white")),
    ))
    fig.update_layout(
        title=dict(text="Stadium Crowd Heatmap", font=dict(color="white", size=16)),
        xaxis=dict(tickfont=dict(color="white", size=10), tickangle=45),
        yaxis=dict(tickfont=dict(color="white", size=12)),
        plot_bgcolor="rgba(11, 17, 32, 0.8)",
        paper_bgcolor="rgba(11, 17, 32, 0.0)",
        margin=dict(l=100, r=20, t=50, b=80),
        height=350,
    )
    return fig


def render_crowd_page() -> None:
    """Render the Crowd Management page."""
    user = st.session_state.get("user", {})

    st.markdown(
        """
        <div class="mb-6 animate-fade-in">
            <h1 class="text-3xl font-bold text-white mb-2">
                👥 Crowd <span class="gradient-text">Management</span>
            </h1>
            <p class="text-gray-400">
                Real-time crowd density across gates, food courts, exits, and seating sections.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    crowd_data = _get_crowd_data()
    gates = crowd_data.get("gates", {})
    food = crowd_data.get("food_courts", {})
    exits = crowd_data.get("exits", {})
    sections = crowd_data.get("sections", {})

    min_gate = min(gates, key=gates.get) if gates else "Gate B"
    min_gate_pct = gates.get(min_gate, 45)
    min_food = min(food, key=food.get) if food else "Food Court B"
    min_exit = min(exits, key=exits.get) if exits else "Exit East"

    st.markdown("#### 🎯 Recommended Entry")
    rec_cols = st.columns(3)
    recs = [
        ("Best Gate", min_gate, f"{min_gate_pct}% capacity", "#00A651"),
        ("Best Food Court", min_food, f"{food.get(min_food, 0)}% capacity", "#326295"),
        ("Best Exit", min_exit, f"{exits.get(min_exit, 0)}% capacity", "#D4AF37"),
    ]
    for col, (label, value, detail, color) in zip(rec_cols, recs):
        with col:
            st.markdown(
                f"""<div style="background:rgba(11,17,32,0.5);border-radius:0.75rem;padding:1rem;
                            border:1px solid {color}33;">
                    <div style="color:{color};font-size:13px;font-weight:600;margin-bottom:4px;">{label}</div>
                    <div style="color:#fff;font-size:1.25rem;font-weight:700;">{value}</div>
                    <div style="color:#9ca3af;font-size:12px;margin-top:4px;">{detail}</div>
                </div>""",
                unsafe_allow_html=True,
            )

    col1, col2 = st.columns(2)
    with col1:
        fig_gates = _create_bar_chart(gates, "Gate Crowd Levels")
        st.plotly_chart(fig_gates, use_container_width=True, config={"displayModeBar": False})
    with col2:
        fig_food = _create_bar_chart(food, "Food Court Crowd Levels")
        st.plotly_chart(fig_food, use_container_width=True, config={"displayModeBar": False})

    col3, col4 = st.columns(2)
    with col3:
        fig_exits = _create_bar_chart(exits, "Exit Crowd Levels")
        st.plotly_chart(fig_exits, use_container_width=True, config={"displayModeBar": False})
    with col4:
        fig_sections = _create_bar_chart(sections, "Section Occupancy")
        st.plotly_chart(fig_sections, use_container_width=True, config={"displayModeBar": False})

    st.markdown(section_header("Crowd Heatmap", "All zones at a glance"), unsafe_allow_html=True)
    heatmap = _create_heatmap(crowd_data)
    st.plotly_chart(heatmap, use_container_width=True, config={"displayModeBar": False})

    st.markdown(section_header("Zone Progress", "Capacity utilization"), unsafe_allow_html=True)
    all_zones = {**gates, **food, **exits}
    for name, pct in sorted(all_zones.items(), key=lambda x: x[1], reverse=True):
        st.markdown(progress_bar(name, pct), unsafe_allow_html=True)

    peak = crowd_data.get("peak_hours", {})
    if peak:
        st.markdown("#### ⏰ Peak Hours")
        peak_cols = st.columns(3)
        peak_items = [
            ("Entry Peak", peak.get("entry", "N/A")),
            ("Food Rush", peak.get("food", "N/A")),
            ("Exit Surge", peak.get("exit", "N/A")),
        ]
        for col, (label, value) in zip(peak_cols, peak_items):
            with col:
                st.metric(label=label, value=value)

    if st.button("🧠 Get AI Crowd Recommendation", type="primary", key="ai_crowd"):
        with st.spinner("Analyzing crowd patterns..."):
            crowd_summary = "\n".join(
                f"{zone}: {', '.join(f'{k}: {v}%' for k, v in items.items())}"
                for zone, items in [("Gates", gates), ("Food Courts", food), ("Exits", exits), ("Sections", sections)]
            )
            try:
                recommendation = gemini_service.generate_crowd_recommendation(crowd_summary, user)
            except Exception:
                logger.exception("AI crowd recommendation failed")
                recommendation = (
                    f"Based on current data, {min_gate} has the lowest crowd at {min_gate_pct}%. "
                    f"Head to {min_food} for the shortest food queues. "
                    f"Plan to exit via {min_exit} for the smoothest departure."
                )

            st.markdown(
                f"""
                <div class="glass-card p-6 border-l-4 border-fifa-green mt-4">
                    <div class="text-fifa-green font-semibold text-sm mb-2">🧠 AI Recommendation</div>
                    <div class="text-gray-300 leading-relaxed whitespace-pre-wrap">{recommendation}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
