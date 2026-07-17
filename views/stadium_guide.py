"""Stadium Guide page with sustainability section for MatchDay 360."""

from __future__ import annotations

import logging
import random
from typing import Any

import streamlit as st

from services.gemini_service import gemini_service
from utils.constants import SUSTAINABILITY_BASELINES
from utils.helpers import load_json
from utils.ui_components import kpi_card, progress_bar, section_header

logger = logging.getLogger(__name__)

STADIUM_RULES: list[dict[str, str]] = [
    {"icon": "🚫", "title": "Prohibited Items", "desc": "Weapons, fireworks, large umbrellas, alcohol, professional cameras (>200mm lens), drones, laser pointers, items larger than 40x40x20 cm."},
    {"icon": "👜", "title": "Bag Policy", "desc": "Small personal bags up to 40x40x20 cm are allowed after security screening. Clear bags recommended for faster entry. Lockers available at each gate for oversized items."},
    {"icon": "🚪", "title": "Gate Hours", "desc": "Gates open 3 hours before kickoff. Last entry 15 minutes after kickoff. No re-entry without a hand stamp from gate staff."},
    {"icon": "📱", "title": "Digital Tickets", "desc": "Digital tickets via the FIFA app are preferred. Physical tickets must have intact security holograms. One ticket per person — transferable via official platform only."},
    {"icon": "🍺", "title": "Food & Drink", "desc": "Outside food and drinks are not permitted. Water bottles allowed (500ml max, no glass). Stadium vendors offer international cuisine, halal, vegan, and allergen-free options."},
    {"icon": "📷", "title": "Photography", "desc": "Personal photography is allowed with smartphones and small cameras. Professional equipment, tripods, and commercial recording equipment require press accreditation."},
    {"icon": "🎉", "title": "Fan Conduct", "desc": "Respect all fans regardless of team allegiance. Discriminatory behavior, pyrotechnics, pitch invasion, and throwing objects result in immediate ejection and potential ban."},
    {"icon": "🚗", "title": "Transport", "desc": "Public transit strongly encouraged. Parking requires pre-booking. Free shuttle loops between parking lots and gates. Ride-share drop-off zone near Gate B."},
]

FACILITIES: list[dict[str, str]] = [
    {"icon": "🍔", "title": "Food Courts", "desc": "Food Court A (near Gate A): Goal Grill, Taco Mundial, Halal Heroes. Food Court B (near Gate B): Pasta Piazza, Sushi Stadium, Green Pitch."},
    {"icon": "🚻", "title": "Restrooms", "desc": "Located near every gate, concourse, and section entrance. Accessible restrooms and family restrooms available. Baby changing stations in all restroom areas."},
    {"icon": "🏥", "title": "Medical Stations", "desc": "Main station at Lobby level, satellite stations near each gate. Staffed with paramedics. AED devices at all medical points. Free first aid and basic medication."},
    {"icon": "🛍️", "title": "Merchandise Shops", "desc": "Official FIFA merchandise stores near Lobby and Gate A. Team-specific merchandise near each section. Payment: card only — no cash transactions."},
    {"icon": "💧", "title": "Water Stations", "desc": "Free water refill stations throughout the stadium. Bring your own reusable bottle (max 500ml) to reduce waste. Drinking fountains at every concourse."},
    {"icon": "📶", "title": "WiFi & Connectivity", "desc": "Free WiFi: Connect to 'FIFA-Stadium-WiFi'. High-density network supports 80,000+ concurrent devices. Charging stations near Lobby and Food Courts."},
    {"icon": "👶", "title": "Family Zone", "desc": "Dedicated family area near Section B with kids' activities, face painting, and interactive games. Nursing rooms available near Lobby."},
    {"icon": "🔒", "title": "Lost & Found", "desc": "Located at Guest Services in the Lobby. Report lost items via the FIFA app. Items kept for 30 days post-event."},
]


def _render_sustainability() -> None:
    """Render the sustainability metrics section."""
    st.markdown(
        section_header("Sustainability", "Stadium environmental initiatives"),
        unsafe_allow_html=True,
    )

    carbon = SUSTAINABILITY_BASELINES["carbon_saved_kg"] + random.uniform(-50, 100)
    recycling = min(100, SUSTAINABILITY_BASELINES["recycling_rate"] + random.uniform(-5, 5))
    water = SUSTAINABILITY_BASELINES["water_saved_liters"] + random.uniform(-2000, 3000)
    renewable = min(100, SUSTAINABILITY_BASELINES["renewable_energy_pct"] + random.uniform(-3, 5))
    transit = min(100, SUSTAINABILITY_BASELINES["public_transit_pct"] + random.uniform(-5, 5))

    kpi_cols = st.columns(5)
    kpi_data = [
        ("Carbon Saved", f"{carbon:.0f} kg", "CO₂ reduction today", "🌿", "fifa-green"),
        ("Recycling Rate", f"{recycling:.1f}%", "Waste diverted", "♻️", "fifa-blue"),
        ("Water Saved", f"{water:.0f} L", "Smart irrigation", "💧", "fifa-blue"),
        ("Renewable Energy", f"{renewable:.0f}%", "Solar + wind", "⚡", "fifa-gold"),
        ("Public Transit", f"{transit:.0f}%", "Fans using transit", "🚌", "fifa-green"),
    ]
    for col, (title, value, subtitle, icon, color) in zip(kpi_cols, kpi_data):
        with col:
            st.markdown(kpi_card(title, value, subtitle, icon, color), unsafe_allow_html=True)

    for label, pct, color in [
        ("Water Usage Reduction", recycling, "fifa-blue"),
        ("Waste Recycling", recycling, "fifa-green"),
        ("Renewable Energy", renewable, "fifa-gold"),
        ("Public Transit Adoption", transit, "fifa-green"),
    ]:
        st.markdown(progress_bar(label, pct, color), unsafe_allow_html=True)

    st.markdown(
        """
        <div class="glass-card p-6 mb-6">
            <h3 class="text-white font-semibold mb-3">🌱 Stadium Sustainability Initiatives</h3>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div class="flex items-start gap-2">
                    <span class="text-fifa-green">✓</span>
                    <span class="text-gray-300 text-sm">100% LED lighting throughout the venue</span>
                </div>
                <div class="flex items-start gap-2">
                    <span class="text-fifa-green">✓</span>
                    <span class="text-gray-300 text-sm">Rainwater harvesting for pitch irrigation</span>
                </div>
                <div class="flex items-start gap-2">
                    <span class="text-fifa-green">✓</span>
                    <span class="text-gray-300 text-sm">Solar panels on stadium roof and parking structures</span>
                </div>
                <div class="flex items-start gap-2">
                    <span class="text-fifa-green">✓</span>
                    <span class="text-gray-300 text-sm">Electric vehicle charging in Lot P3</span>
                </div>
                <div class="flex items-start gap-2">
                    <span class="text-fifa-green">✓</span>
                    <span class="text-gray-300 text-sm">Zero single-use plastics for vendor packaging</span>
                </div>
                <div class="flex items-start gap-2">
                    <span class="text-fifa-green">✓</span>
                    <span class="text-gray-300 text-sm">Composting program for all food waste</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    user = st.session_state.get("user", {})
    if st.button("🧠 Get AI Sustainability Suggestions", type="primary", key="ai_sustainability"):
        with st.spinner("Generating sustainability insights..."):
            data_context = (
                f"Carbon saved today: {carbon:.0f} kg\n"
                f"Recycling rate: {recycling:.1f}%\n"
                f"Water saved: {water:.0f} liters\n"
                f"Renewable energy: {renewable:.0f}%\n"
                f"Public transit usage: {transit:.0f}%"
            )
            try:
                suggestions = gemini_service.generate_response(
                    f"Based on these stadium sustainability metrics, provide 3-4 actionable suggestions "
                    f"for improving environmental impact during the FIFA World Cup 2026:\n{data_context}",
                    user,
                )
            except Exception:
                logger.exception("AI sustainability suggestions failed")
                suggestions = (
                    "Great progress! Here are suggestions:\n"
                    "1. Increase public transit incentives — offer discounted tickets for transit riders.\n"
                    "2. Expand the composting program to include fan food waste collection points.\n"
                    "3. Install more water refill stations to reduce bottled water consumption.\n"
                    "4. Consider wind turbines in the parking structure for additional renewable energy."
                )

            st.markdown(
                f"""
                <div class="glass-card p-6 border-l-4 border-fifa-green mt-4">
                    <div class="text-fifa-green font-semibold text-sm mb-2">🧠 AI Sustainability Insights</div>
                    <div class="text-gray-300 leading-relaxed whitespace-pre-wrap">{suggestions}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_stadium_guide_page() -> None:
    """Render the Stadium Guide page."""
    st.markdown(
        """
        <div class="mb-6 animate-fade-in">
            <h1 class="text-3xl font-bold text-white mb-2">
                🏟️ Stadium <span class="gradient-text">Guide</span>
            </h1>
            <p class="text-gray-400">
                Everything you need to know about MetLife Stadium — rules, facilities, and more.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3, tab4 = st.tabs(["📋 Rules", "🏗️ Facilities", "🗺️ Stadium Map", "🌱 Sustainability"])

    with tab1:
        st.markdown(section_header("Stadium Rules", "Know before you go"), unsafe_allow_html=True)
        rule_cols = st.columns(min(len(STADIUM_RULES), 4))
        for i, rule in enumerate(STADIUM_RULES):
            with rule_cols[i % 4]:
                st.markdown(
                    f"""<div style="background:rgba(26,35,50,0.8);border:1px solid rgba(255,255,255,0.1);
                                border-radius:0.75rem;padding:1.25rem;margin-bottom:8px;">
                        <div style="font-size:1.5rem;margin-bottom:12px;">{rule["icon"]}</div>
                        <div style="color:#fff;font-weight:600;margin-bottom:8px;">{rule["title"]}</div>
                        <div style="color:#9ca3af;font-size:13px;line-height:1.5;">{rule["desc"]}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

    with tab2:
        st.markdown(section_header("Stadium Facilities", "Services and amenities"), unsafe_allow_html=True)

        restaurants = load_json("restaurants.json")
        restaurant_list = restaurants.get("restaurants", []) if isinstance(restaurants, dict) else []

        if restaurant_list:
            st.markdown("##### 🍽️ Dining Options")
            r_cols = st.columns(min(len(restaurant_list), 4))
            for i, r in enumerate(restaurant_list):
                halal = " | Halal" if r.get("halal") else ""
                vegan = " | Vegan" if r.get("vegan_options") else ""
                with r_cols[i % 4]:
                    st.markdown(
                        f"""<div style="background:rgba(26,35,50,0.8);border:1px solid rgba(255,255,255,0.1);
                                    border-radius:0.75rem;padding:1rem;margin-bottom:8px;">
                            <div style="color:#fff;font-weight:600;">{r.get("name", "")}</div>
                            <div style="color:#9ca3af;font-size:12px;margin-top:4px;">{r.get("cuisine", "")} &bull; {r.get("location", "")}</div>
                            <div style="font-size:12px;margin-top:8px;">
                                <span style="color:#D4AF37;">{r.get("price_range", "")}</span>
                                <span style="color:#6b7280;"> ~{r.get("wait_time_min", 0)} min{halal}{vegan}</span>
                            </div>
                        </div>""",
                        unsafe_allow_html=True,
                    )

        fac_cols = st.columns(min(len(FACILITIES), 4))
        for i, fac in enumerate(FACILITIES):
            with fac_cols[i % 4]:
                st.markdown(
                    f"""<div style="background:rgba(26,35,50,0.8);border:1px solid rgba(255,255,255,0.1);
                                border-radius:0.75rem;padding:1.25rem;margin-bottom:8px;">
                        <div style="font-size:1.5rem;margin-bottom:12px;">{fac["icon"]}</div>
                        <div style="color:#fff;font-weight:600;margin-bottom:8px;">{fac["title"]}</div>
                        <div style="color:#9ca3af;font-size:13px;line-height:1.5;">{fac["desc"]}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

    with tab3:
        st.markdown(section_header("Stadium Map", "MetLife Stadium layout"), unsafe_allow_html=True)
        st.markdown(
            """
            <div class="glass-card p-6 text-center">
                <div class="bg-gradient-to-br from-fifa-blue/20 to-fifa-green/10 rounded-2xl p-8 mb-4">
                    <div class="text-6xl mb-4">🏟️</div>
                    <div class="max-w-lg mx-auto">
                        <div class="grid grid-cols-5 gap-2 mb-4">
                            <div class="col-span-1 bg-fifa-blue/30 rounded p-2 text-xs text-white">Gate A</div>
                            <div class="col-span-1"></div>
                            <div class="col-span-1 bg-fifa-blue/30 rounded p-2 text-xs text-white">Gate B</div>
                            <div class="col-span-1"></div>
                            <div class="col-span-1 bg-fifa-blue/30 rounded p-2 text-xs text-white">Gate C</div>
                        </div>
                        <div class="bg-fifa-card/50 rounded-lg p-2 mb-2 text-xs text-gray-300">Lobby</div>
                        <div class="grid grid-cols-3 gap-2 mb-2">
                            <div class="bg-orange-500/20 rounded p-2 text-xs text-gray-300">Food A</div>
                            <div class="bg-fifa-green/20 rounded p-2 text-xs text-gray-300">Restroom</div>
                            <div class="bg-orange-500/20 rounded p-2 text-xs text-gray-300">Food B</div>
                        </div>
                        <div class="bg-red-500/20 rounded p-2 mb-2 text-xs text-gray-300">Medical</div>
                        <div class="grid grid-cols-4 gap-2 mb-2">
                            <div class="bg-purple-500/20 rounded p-2 text-xs text-gray-300">Sec A</div>
                            <div class="bg-red-600/20 rounded p-2 text-xs text-gray-300">VIP</div>
                            <div class="bg-purple-500/20 rounded p-2 text-xs text-gray-300">Sec B</div>
                            <div class="bg-purple-500/20 rounded p-2 text-xs text-gray-300">Sec C</div>
                        </div>
                        <div class="bg-fifa-green/30 rounded-lg p-4 text-white font-bold">⚽ PITCH</div>
                        <div class="bg-fifa-blue/20 rounded p-2 mt-2 text-xs text-gray-300">Exit</div>
                    </div>
                </div>
                <p class="text-gray-500 text-sm">
                    Interactive map available in the Indoor Navigation page
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with tab4:
        _render_sustainability()

    st.markdown(
        """
        <div class="glass-card p-6 mt-6">
            <h3 class="text-white font-semibold mb-3">ℹ️ General Information</h3>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div>
                    <div class="text-gray-400">Stadium</div>
                    <div class="text-white font-semibold">MetLife Stadium</div>
                </div>
                <div>
                    <div class="text-gray-400">Location</div>
                    <div class="text-white font-semibold">East Rutherford, NJ, USA</div>
                </div>
                <div>
                    <div class="text-gray-400">Capacity</div>
                    <div class="text-white font-semibold">82,500</div>
                </div>
                <div>
                    <div class="text-gray-400">Opened</div>
                    <div class="text-white font-semibold">2010</div>
                </div>
                <div>
                    <div class="text-gray-400">Surface</div>
                    <div class="text-white font-semibold">UBU Speed Series S5-M Synthetic Turf</div>
                </div>
                <div>
                    <div class="text-gray-400">WiFi</div>
                    <div class="text-white font-semibold">FIFA-Stadium-WiFi (Free)</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
