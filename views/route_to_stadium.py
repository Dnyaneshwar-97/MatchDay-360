"""Route to Stadium page with Google Maps integration for MatchDay 360."""

from __future__ import annotations

import html
import logging
from typing import Any

import streamlit as st

from services.maps_service import maps_service
from utils.config import GOOGLE_MAPS_API_KEY, MAPS_ENABLED
from utils.ui_components import kpi_card, section_header

logger = logging.getLogger(__name__)

DEFAULT_DESTINATION = "MetLife Stadium, East Rutherford, NJ"

STADIUMS: list[str] = [
    "MetLife Stadium, East Rutherford, NJ",
    "SoFi Stadium, Inglewood, CA",
    "AT&T Stadium, Arlington, TX",
    "Hard Rock Stadium, Miami Gardens, FL",
    "Estadio Azteca, Mexico City",
    "BMO Field, Toronto, Canada",
    "Arrowhead Stadium, Kansas City, MO",
    "NRG Stadium, Houston, TX",
    "Levi's Stadium, Santa Clara, CA",
    "Mercedes-Benz Stadium, Atlanta, GA",
]


def render_route_page() -> None:
    """Render the Route to Stadium page."""
    st.markdown(
        """
        <div class="mb-6 animate-fade-in">
            <h1 class="text-3xl font-bold text-white mb-2">
                🗺️ Route to <span class="gradient-text">Stadium</span>
            </h1>
            <p class="text-gray-400">
                Plan your journey with real-time directions, traffic info, and alternate routes.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        origin = st.text_input(
            "📍 Your Location",
            value=st.session_state.get("route_origin", "Times Square, New York, NY"),
            key="route_origin_input",
        )
    with col2:
        destination = st.selectbox(
            "🏟️ Destination Stadium",
            STADIUMS,
            index=0,
            key="route_destination_input",
        )
    with col3:
        mode = st.selectbox("🚗 Travel Mode", ["driving", "transit", "walking"], key="route_mode")

    if st.button("🔍 Get Directions", type="primary", use_container_width=True, key="get_directions"):
        st.session_state["route_origin"] = origin
        with st.spinner("Calculating route..."):
            try:
                directions = maps_service.get_directions(origin, destination, mode)
            except Exception:
                logger.exception("Failed to get directions")
                directions = maps_service._demo_directions(origin, destination, mode)

        routes = directions.get("routes", [])
        if not routes:
            st.error("Could not find directions. Please check your inputs.")
            return

        primary = routes[0]
        is_demo = directions.get("demo_mode", False)

        if is_demo:
            st.markdown(
                """
                <div class="glass-card p-3 mb-4 border-l-4 border-fifa-gold">
                    <span class="text-fifa-gold text-sm">⚠️ Demo Mode — configure GOOGLE_MAPS_API_KEY for live directions</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        kpi_cols = st.columns(3)
        kpi_data = [
            ("Distance", primary.get("distance", "N/A"), "", "📏", "fifa-blue"),
            ("Duration", primary.get("duration", "N/A"), "Estimated", "⏱️", "fifa-green"),
            ("Route", primary.get("summary", "Main Route")[:25], "Primary", "🛣️", "fifa-gold"),
        ]
        for col, (title, value, subtitle, icon, color) in zip(kpi_cols, kpi_data):
            with col:
                st.markdown(kpi_card(title, value, subtitle, icon, color), unsafe_allow_html=True)

        try:
            traffic = maps_service.get_traffic(origin, destination)
            traffic_level = traffic.get("traffic_level", "Unknown")
            st.markdown("##### 🚦 Traffic Status")
            t_cols = st.columns(3)
            t_cols[0].metric("Normal Duration", traffic.get("normal_duration", "N/A"))
            t_cols[1].metric("With Traffic", traffic.get("traffic_duration", "N/A"))
            t_cols[2].metric("Traffic Level", traffic_level)
        except Exception:
            logger.exception("Failed to get traffic data")

        col_map, col_steps = st.columns([3, 2])
        with col_map:
            st.markdown(
                section_header("Map", "Your route"),
                unsafe_allow_html=True,
            )
            if MAPS_ENABLED and GOOGLE_MAPS_API_KEY:
                safe_origin = html.escape(origin)
                safe_dest = html.escape(destination)
                embed_url = (
                    f"https://www.google.com/maps/embed/v1/directions"
                    f"?key={GOOGLE_MAPS_API_KEY}"
                    f"&origin={safe_origin}"
                    f"&destination={safe_dest}"
                    f"&mode={mode}"
                )
                st.markdown(
                    f"""
                    <div class="glass-card p-2 overflow-hidden">
                        <iframe src="{embed_url}" width="100%" height="450"
                                style="border:0; border-radius: 0.75rem;"
                                allowfullscreen loading="lazy"
                                referrerpolicy="no-referrer-when-downgrade"></iframe>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                safe_dest = html.escape(destination)
                st.markdown(
                    f"""
                    <div class="glass-card p-2 overflow-hidden">
                        <iframe src="https://maps.google.com/maps?q={safe_dest}&z=14&output=embed"
                                width="100%" height="450"
                                style="border:0; border-radius: 0.75rem;"
                                allowfullscreen loading="lazy"></iframe>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with col_steps:
            st.markdown(
                section_header("Turn-by-Turn", "Directions"),
                unsafe_allow_html=True,
            )
            steps = primary.get("steps", [])
            for i, step in enumerate(steps, 1):
                st.markdown(
                    f"""<div style="display:flex;gap:12px;margin-bottom:12px;">
                        <div style="flex-shrink:0;width:28px;height:28px;border-radius:50%;
                                    background:rgba(50,98,149,0.2);display:flex;align-items:center;
                                    justify-content:center;color:#326295;font-size:13px;font-weight:700;">{i}</div>
                        <div>
                            <div style="color:#d1d5db;font-size:13px;">{step.get("instruction", "")}</div>
                            <div style="color:#6b7280;font-size:11px;margin-top:4px;">
                                {step.get("distance", "")} &bull; {step.get("duration", "")}
                            </div>
                        </div>
                    </div>""",
                    unsafe_allow_html=True,
                )

        if len(routes) > 1:
            st.markdown(section_header("Alternate Routes"), unsafe_allow_html=True)
            alt_cols = st.columns(2)
            for i, route in enumerate(routes[1:], 2):
                with alt_cols[(i - 2) % 2]:
                    st.markdown(
                        f"""<div style="background:rgba(26,35,50,0.8);border:1px solid rgba(255,255,255,0.1);
                                    border-radius:0.75rem;padding:1rem;margin-bottom:8px;">
                            <div style="color:#fff;font-weight:600;margin-bottom:8px;">Route {i}: {html.escape(route.get("summary", "Alternate"))}</div>
                            <div style="display:flex;gap:16px;font-size:13px;">
                                <span style="color:#d1d5db;">📏 {route.get("distance", "N/A")}</span>
                                <span style="color:#d1d5db;">⏱️ {route.get("duration", "N/A")}</span>
                            </div>
                        </div>""",
                        unsafe_allow_html=True,
                    )
    else:
        embed_url = maps_service.get_embed_url(DEFAULT_DESTINATION)
        st.markdown(
            f"""
            <div class="glass-card p-2 overflow-hidden mt-6">
                <iframe src="{embed_url}" width="100%" height="400"
                        style="border:0; border-radius: 0.75rem;"
                        allowfullscreen loading="lazy"></iframe>
            </div>
            """,
            unsafe_allow_html=True,
        )
