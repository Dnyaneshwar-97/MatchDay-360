"""Transport and parking page for MatchDay 360."""

from __future__ import annotations

import streamlit as st

from services.auth_service import auth_service
from services.gemini_service import gemini_service
from services.maps_service import maps_service
from utils.helpers import load_json
from utils.ui_components import progress_bar, section_header


def render_transport_page() -> None:
    """Render the transport and parking page."""
    if not auth_service.require_auth():
        return

    user = auth_service.get_current_user()
    st.markdown(
        section_header("Transport & Parking", "Plan your journey to the stadium"),
        unsafe_allow_html=True,
    )

    parking_data = load_json("parking.json")
    lots = parking_data.get("lots", []) if isinstance(parking_data, dict) else []
    shuttles = parking_data.get("shuttles", []) if isinstance(parking_data, dict) else []

    st.markdown("### 🅿️ Parking Availability")
    for lot in lots:
        capacity = lot.get("capacity", 1)
        available = lot.get("available", 0)
        pct_occupied = 100 - (available / capacity) * 100 if capacity > 0 else 0

        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(
                f"**{lot.get('name', 'Lot')}** — {lot.get('price', 'N/A')} | "
                f"{lot.get('distance_to_gate', 'N/A')}"
            )
            features = []
            if lot.get("ev_charging"):
                features.append("⚡ EV Charging")
            if lot.get("accessible"):
                features.append("♿ Accessible")
            if features:
                st.caption(" | ".join(features))
            st.markdown(
                progress_bar(f"{available}/{capacity} spots free", pct_occupied),
                unsafe_allow_html=True,
            )
        with col2:
            st.metric("Available", available)

    st.markdown("### 🚌 Shuttle Services")
    for shuttle in shuttles:
        st.markdown(
            f'<div class="glass-card p-4 mb-3">'
            f'<div class="text-white font-semibold">{shuttle.get("name", "")}</div>'
            f'<div class="text-gray-400 text-sm">{shuttle.get("route", "")}</div>'
            f'<div class="text-fifa-green text-sm mt-1">'
            f'Every {shuttle.get("frequency", "N/A")} — {shuttle.get("cost", "Free")}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("### 🚦 Traffic Check")
    col1, col2 = st.columns(2)
    with col1:
        traffic_origin = st.text_input("From", value="Manhattan, NY", key="traffic_origin")
    with col2:
        traffic_dest = st.text_input("To", value="MetLife Stadium, NJ", key="traffic_dest")

    if st.button("Check Traffic", use_container_width=True):
        traffic = maps_service.get_traffic(traffic_origin, traffic_dest)
        st.session_state["traffic_info"] = traffic

    if "traffic_info" in st.session_state:
        t = st.session_state["traffic_info"]
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Normal Duration", t.get("normal_duration", "N/A"))
        with col_b:
            st.metric("With Traffic", t.get("traffic_duration", "N/A"))
        with col_c:
            st.metric("Traffic Level", t.get("traffic_level", "N/A"))

    st.markdown("### 🤖 AI Transport Plan")
    if st.button("Generate Transport Plan", type="primary", use_container_width=True):
        transport_ctx = f"Parking: {lots}\nShuttles: {shuttles}"
        if "traffic_info" in st.session_state:
            transport_ctx += f"\nTraffic: {st.session_state['traffic_info']}"
        plan = gemini_service.generate_transport_plan(transport_ctx, user)
        st.markdown(
            f'<div class="glass-card p-6"><p class="text-gray-300">{plan}</p></div>',
            unsafe_allow_html=True,
        )

    best_lot = max(lots, key=lambda x: x.get("available", 0)) if lots else None
    if best_lot:
        st.markdown(
            f'<div class="glass-card p-4 border-l-4 border-fifa-green mt-4">'
            f'<strong>Best Gate:</strong> {best_lot.get("distance_to_gate", "Gate B")} — '
            f'<strong>Best Parking:</strong> {best_lot.get("name", "P2")} '
            f'({best_lot.get("available", 0)} spots)</div>',
            unsafe_allow_html=True,
        )
