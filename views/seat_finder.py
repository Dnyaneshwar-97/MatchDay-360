"""Seat Finder page with visual seat highlighting for MatchDay 360."""

from __future__ import annotations

import logging
from typing import Any

import plotly.graph_objects as go
import streamlit as st

from utils.constants import SEAT_ROWS, SEAT_SECTIONS, SEATS_PER_ROW
from utils.helpers import load_json
from utils.ui_components import kpi_card, section_header

logger = logging.getLogger(__name__)


def _load_seat_data() -> dict[str, Any]:
    """Load seat map data with fallback."""
    try:
        data = load_json("seats.json")
        if isinstance(data, dict) and data:
            return data
    except Exception:
        logger.exception("Failed to load seat data")
    return {
        "sections": {
            s: {
                "name": f"Section {s}",
                "nearest_gate": f"Gate {'A' if s == 'A' else ('B' if s == 'B' else 'C')}",
                "view_rating": 5 if s == "A" else 4,
            }
            for s in SEAT_SECTIONS
        },
        "amenities": [
            {"name": "Restroom", "type": "restroom", "distance_m": 45},
            {"name": "Food Court A", "type": "food", "distance_m": 80},
            {"name": "Medical Station", "type": "medical", "distance_m": 120},
        ],
    }


def _create_seat_figure(
    section: str, row: str, seat_num: int
) -> go.Figure:
    """Create a Plotly figure showing the stadium seating with the selected seat highlighted."""
    fig = go.Figure()

    section_configs = {
        "A": {"x_offset": 0, "color": "#326295", "label": "Section A - West"},
        "B": {"x_offset": 200, "color": "#00A651", "label": "Section B - South"},
        "C": {"x_offset": 400, "color": "#9B59B6", "label": "Section C - East"},
    }

    for sec_name, cfg in section_configs.items():
        x_off = cfg["x_offset"]
        for r_idx, r_name in enumerate(SEAT_ROWS):
            for s in range(1, SEATS_PER_ROW + 1):
                x = x_off + s * 8
                y = 80 + r_idx * 30

                is_selected = sec_name == section and r_name == row and s == seat_num
                color = "#FFD700" if is_selected else cfg["color"]
                size = 14 if is_selected else 6
                opacity = 1.0 if is_selected else 0.4

                fig.add_trace(go.Scatter(
                    x=[x], y=[y],
                    mode="markers",
                    marker=dict(size=size, color=color, opacity=opacity,
                                line=dict(width=2, color="white") if is_selected else dict(width=0)),
                    hovertext=f"Section {sec_name}, Row {r_name}, Seat {s}",
                    hoverinfo="text",
                    showlegend=False,
                ))

        fig.add_annotation(
            x=x_off + SEATS_PER_ROW * 4,
            y=60,
            text=cfg["label"],
            showarrow=False,
            font=dict(color=cfg["color"], size=12, family="Inter"),
        )

    fig.add_shape(
        type="rect",
        x0=80, y0=380, x1=520, y1=420,
        fillcolor="rgba(0, 166, 81, 0.3)",
        line=dict(color="#00A651", width=2),
    )
    fig.add_annotation(
        x=300, y=400,
        text="⚽ PITCH",
        showarrow=False,
        font=dict(color="#00A651", size=16, family="Inter"),
    )

    fig.update_layout(
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-10, 610]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[420, 40]),
        plot_bgcolor="rgba(11, 17, 32, 0.8)",
        paper_bgcolor="rgba(11, 17, 32, 0.0)",
        margin=dict(l=10, r=10, t=10, b=10),
        height=450,
    )
    return fig


def render_seat_finder_page() -> None:
    """Render the Seat Finder page."""
    st.markdown(
        """
        <div class="mb-6 animate-fade-in">
            <h1 class="text-3xl font-bold text-white mb-2">
                💺 Find My <span class="gradient-text">Seat</span>
            </h1>
            <p class="text-gray-400">
                Locate your seat visually and discover nearby amenities.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    seat_data = _load_seat_data()

    col1, col2, col3 = st.columns(3)
    with col1:
        section = st.selectbox("🏟️ Section", SEAT_SECTIONS, index=0, key="seat_section")
    with col2:
        row = st.selectbox("📋 Row", SEAT_ROWS, index=0, key="seat_row")
    with col3:
        seat_num = st.number_input(
            "💺 Seat Number",
            min_value=1,
            max_value=SEATS_PER_ROW,
            value=1,
            key="seat_number",
        )

    if st.button("🔍 Find My Seat", type="primary", use_container_width=True, key="find_seat"):
        st.session_state["found_seat"] = {
            "section": section,
            "row": row,
            "number": seat_num,
        }

    found = st.session_state.get("found_seat")
    if found:
        s, r, n = found["section"], found["row"], found["number"]

        section_info = seat_data.get("sections", {}).get(s, {})
        section_name = section_info.get("name", f"Section {s}")
        nearest_gate = section_info.get("nearest_gate", f"Gate {s}")
        view_rating = section_info.get("view_rating", 4)

        st.markdown(
            f"""
            <div class="glass-card p-4 mb-6 border-l-4 border-fifa-gold">
                <div class="flex items-center justify-between">
                    <div>
                        <div class="text-fifa-gold font-bold text-xl">
                            {section_name} &bull; Row {r} &bull; Seat {n}
                        </div>
                        <div class="text-gray-400 text-sm mt-1">
                            Nearest gate: {nearest_gate} &bull; View rating: {"⭐" * view_rating}
                        </div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        amenities = seat_data.get("amenities", [])
        type_icons = {
            "restroom": "🚻", "food": "🍔", "medical": "🏥",
            "shop": "🛍️", "water": "💧", "exit": "🚪",
        }

        if amenities:
            st.markdown(
                section_header("Nearest Amenities", "From your seat"),
                unsafe_allow_html=True,
            )
            am_cols = st.columns(min(len(amenities), 6))
            for i, am in enumerate(amenities):
                icon = type_icons.get(am.get("type", ""), "📍")
                dist = am.get("distance_m", 0)
                walk_time = max(1, dist // 60)
                with am_cols[i % len(am_cols)]:
                    st.markdown(
                        f"""<div style="background:rgba(26,35,50,0.8);border:1px solid rgba(255,255,255,0.1);
                                    border-radius:0.75rem;padding:1rem;text-align:center;margin-bottom:8px;">
                            <div style="font-size:1.5rem;margin-bottom:8px;">{icon}</div>
                            <div style="color:#fff;font-weight:600;font-size:13px;">{am.get("name", "")}</div>
                            <div style="color:#9ca3af;font-size:11px;margin-top:4px;">{dist}m away</div>
                            <div style="color:#00A651;font-size:11px;">~{walk_time} min walk</div>
                        </div>""",
                        unsafe_allow_html=True,
                    )

        st.markdown(
            section_header("Seat Map", "Your seat is highlighted in gold"),
            unsafe_allow_html=True,
        )
        fig = _create_seat_figure(s, r, n)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    else:
        st.markdown(
            """
            <div class="glass-card p-8 text-center mt-6">
                <div class="text-5xl mb-4">💺</div>
                <h3 class="text-white text-xl font-semibold mb-2">Find Your Seat</h3>
                <p class="text-gray-400 text-sm">
                    Select your section, row, and seat number above, then click "Find My Seat"
                    to see your location on the stadium map.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
