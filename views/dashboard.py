"""Dashboard page with KPI cards and AI recommendations for MatchDay 360."""

from __future__ import annotations

import logging
import random
from typing import Any

import streamlit as st

from services.gemini_service import gemini_service
from utils.helpers import load_json
from utils.ui_components import kpi_card, section_header

logger = logging.getLogger(__name__)


def _get_crowd_data() -> dict[str, Any]:
    """Load crowd data with fallback."""
    try:
        data = load_json("crowd.json")
        if isinstance(data, dict) and data:
            return data
    except Exception:
        logger.exception("Failed to load crowd data")
    return {
        "gates": {"Gate A": 65, "Gate B": 45, "Gate C": 72},
        "food_courts": {"Food Court A": 55, "Food Court B": 38},
    }


def _get_parking_data() -> dict[str, Any]:
    """Load parking data with fallback."""
    try:
        data = load_json("parking.json")
        if isinstance(data, dict) and data:
            return data
    except Exception:
        logger.exception("Failed to load parking data")
    return {"lots": [{"id": "P2", "name": "General Lot P2", "available": 320}]}


def _simulate_weather() -> dict[str, str]:
    """Simulated weather data."""
    conditions = ["Clear Sky", "Partly Cloudy", "Light Breeze", "Sunny"]
    return {
        "condition": random.choice(conditions),
        "temp": f"{random.randint(18, 28)}°C",
        "humidity": f"{random.randint(40, 70)}%",
        "wind": f"{random.randint(5, 20)} km/h",
    }


def _get_match_countdown() -> str:
    """Simulated countdown to next match."""
    hours = random.randint(0, 3)
    minutes = random.randint(10, 59)
    if hours == 0:
        return f"{minutes} min"
    return f"{hours}h {minutes}m"


def render_dashboard_page() -> None:
    """Render the main dashboard with KPIs and AI recommendations."""
    user = st.session_state.get("user", {})
    name = user.get("name", "Fan")
    team = user.get("favorite_team", "your team")
    seat = user.get("seat", "Not assigned")
    language = user.get("language", "en")

    st.markdown(
        f"""
        <div class="mb-8 animate-fade-in">
            <h1 class="text-4xl font-bold text-white mb-2">
                Welcome back, <span class="gradient-text">{name}</span>! 👋
            </h1>
            <p class="text-gray-400">
                Your personalized match day dashboard &mdash; cheering for
                <span class="text-fifa-gold font-semibold">{team}</span>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    crowd = _get_crowd_data()
    parking = _get_parking_data()
    weather = _simulate_weather()
    countdown = _get_match_countdown()

    gates = crowd.get("gates", {})
    min_gate = min(gates, key=gates.get) if gates else "Gate B"
    min_crowd = gates.get(min_gate, 45)

    lots = parking.get("lots", [])
    best_lot = max(lots, key=lambda x: x.get("available", 0)) if lots else {"id": "P2", "available": 320}

    kpis_data = [
        ("Current Match", "Brazil vs Argentina", "MetLife Stadium", "⚽", "fifa-green"),
        ("Stadium Crowd", f"{sum(gates.values()) // max(len(gates), 1)}%", f"{min_gate} recommended", "👥", "fifa-blue"),
        ("Parking Status", f"{best_lot.get('available', 0)} spots", f"Best: Lot {best_lot.get('id', 'P2')}", "🅿️", "fifa-gold"),
        ("Weather", weather["temp"], weather["condition"], "🌤️", "fifa-green"),
        ("Match Countdown", countdown, "Until kickoff", "⏱️", "fifa-gold"),
        ("Your Seat", seat if seat else "Not assigned", "Section info", "💺", "fifa-blue"),
    ]
    cols = st.columns(6)
    for col, (title, value, subtitle, icon, color) in zip(cols, kpis_data):
        with col:
            st.markdown(kpi_card(title, value, subtitle, icon, color), unsafe_allow_html=True)

    recommended_gate = min_gate
    recommended_parking = f"Lot {best_lot.get('id', 'P2')}"
    st.markdown("#### 🎯 Quick Recommendations")
    rec_cols = st.columns(3)
    recs = [
        ("Recommended Gate", recommended_gate, f"{min_crowd}% crowd level", "#00A651"),
        ("Best Parking", recommended_parking, f"{best_lot.get('available', 0)} spots available", "#326295"),
        ("Arrive By", "90 min early", "For best experience", "#D4AF37"),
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

    st.markdown(section_header("AI Recommendations", "Personalized tips from MatchDay 360 AI"), unsafe_allow_html=True)

    if st.button("🧠 Generate Match Day Summary", type="primary", key="gen_summary"):
        with st.spinner("Generating your personalized match day summary..."):
            data_context = (
                f"User: {name}, Seat: {seat}, Team: {team}, Language: {language}\n"
                f"Crowd levels - {', '.join(f'{k}: {v}%' for k, v in gates.items())}\n"
                f"Best gate: {recommended_gate} ({min_crowd}%)\n"
                f"Parking: {recommended_parking} ({best_lot.get('available', 0)} spots)\n"
                f"Weather: {weather['temp']}, {weather['condition']}\n"
                f"Countdown: {countdown} to kickoff"
            )
            try:
                summary = gemini_service.generate_summary(data_context, user)
            except Exception:
                logger.exception("Failed to generate match day summary")
                summary = gemini_service._fallback_response("summary match day", user)
            st.markdown(
                f"""
                <div class="glass-card p-6 border-l-4 border-fifa-green">
                    <div class="text-fifa-green font-semibold text-sm mb-2">🧠 AI Match Day Summary</div>
                    <div class="text-gray-300 leading-relaxed whitespace-pre-wrap">{summary}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 📊 Crowd Overview")
        for gate, level in gates.items():
            bar_color = "#00A651" if level < 60 else ("#D4AF37" if level < 80 else "#ef4444")
            st.markdown(
                f"""<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">
                    <span style="color:#d1d5db;font-size:14px;">{gate}</span>
                    <div style="display:flex;align-items:center;gap:8px;">
                        <div style="width:128px;background:rgba(55,65,81,0.5);border-radius:9999px;height:8px;">
                            <div style="background:{bar_color};height:8px;border-radius:9999px;width:{level}%;"></div>
                        </div>
                        <span style="color:#9ca3af;font-size:12px;width:40px;text-align:right;">{level}%</span>
                    </div>
                </div>""",
                unsafe_allow_html=True,
            )
    with col2:
        st.markdown("#### 🅿️ Parking Status")
        for lot in lots:
            st.markdown(
                f"""<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">
                    <span style="color:#d1d5db;font-size:14px;">{lot.get("name", lot.get("id"))}</span>
                    <div style="display:flex;align-items:center;gap:8px;">
                        <span style="color:#00A651;font-size:14px;font-weight:600;">{lot.get("available", 0)}</span>
                        <span style="color:#6b7280;font-size:12px;">/ {lot.get("capacity", "?")}</span>
                    </div>
                </div>""",
                unsafe_allow_html=True,
            )
