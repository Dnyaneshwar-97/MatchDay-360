"""Public Landing Page for MatchDay 360 — EcoMetrics-inspired light theme."""

from __future__ import annotations

import logging
import random

import streamlit as st

from services.auth_service import auth_service
from services.football_service import cached_get_scorers, football_service
from services.gemini_service import gemini_service
from utils.config import GOOGLE_OAUTH_ENABLED
from utils.helpers import load_json
from utils.ui_components import (
    fact_card,
    feature_card,
    footer_section,
    kpi_card,
    landing_about_section,
    landing_ai_insight_card,
    landing_hero_card,
    landing_stadium_card,
    match_card,
    quote_card,
    section_header,
)

logger = logging.getLogger(__name__)

HERO_BACKGROUND = (
    "https://images.unsplash.com/photo-1508098682722-e99c643e7f8b?w=1600&q=80"
)

FEATURES: list[dict[str, str]] = [
    {
        "icon": "🤖",
        "title": "AI Assistant",
        "desc": "RAG-powered chatbot trained on stadium FAQs with contextual, personalized responses.",
    },
    {
        "icon": "🗺️",
        "title": "Smart Navigation",
        "desc": "Google Maps integration for real-time directions, ETA, traffic, and alternate routes.",
    },
    {
        "icon": "🏟️",
        "title": "Indoor Navigation",
        "desc": "Dijkstra shortest-path routing through 13 stadium zones with accessibility-aware paths.",
    },
    {
        "icon": "💺",
        "title": "Find My Seat",
        "desc": "Interactive seat visualization with nearest amenities and walking times.",
    },
    {
        "icon": "👥",
        "title": "Crowd Management",
        "desc": "Real-time crowd density heatmaps with AI gate recommendations.",
    },
    {
        "icon": "🏆",
        "title": "Live Tournament",
        "desc": "Live fixtures, scores, and top scorers from ESPN FIFA World Cup API.",
    },
    {
        "icon": "🚗",
        "title": "Smart Transport",
        "desc": "Parking availability, shuttle schedules, and AI-generated transport plans.",
    },
    {
        "icon": "♿",
        "title": "Accessibility",
        "desc": "Wheelchair-accessible routes avoiding stairs and ramp-first navigation.",
    },
    {
        "icon": "🌍",
        "title": "Multilingual AI",
        "desc": "AI responses in English, Spanish, French, German, and Arabic.",
    },
    {
        "icon": "📊",
        "title": "AI Match Insights",
        "desc": "MatchDay 360 AI-powered summaries combining crowd, transport, and tournament data.",
    },
]

SPONSORS: list[dict[str, str]] = [
    {"name": "FIFA", "tier": "Official Partner"},
    {"name": "Google", "tier": "Technology Partner"},
    {"name": "MatchDay 360 AI", "tier": "AI Partner"},
    {"name": "Streamlit", "tier": "Platform Partner"},
    {"name": "ESPN", "tier": "Data Partner"},
]

STADIUM_GALLERY: list[dict[str, str]] = [
    {"name": "MetLife Stadium", "location": "East Rutherford, NJ", "capacity": "82,500"},
    {"name": "SoFi Stadium", "location": "Inglewood, CA", "capacity": "70,240"},
    {"name": "AT&T Stadium", "location": "Arlington, TX", "capacity": "80,000"},
    {"name": "Hard Rock Stadium", "location": "Miami Gardens, FL", "capacity": "64,767"},
    {"name": "Estadio Azteca", "location": "Mexico City, Mexico", "capacity": "87,523"},
    {"name": "BMO Field", "location": "Toronto, Canada", "capacity": "45,500"},
]


def _render_top_navbar() -> None:
    """Render sticky top navbar with brand and Streamlit action buttons."""
    st.markdown('<div class="landing-nav-spacer"></div>', unsafe_allow_html=True)

    brand, nav_home, nav_features, nav_about, nav_login, nav_start = st.columns(
        [2.2, 0.6, 0.7, 0.6, 0.6, 0.9]
    )
    with brand:
        st.markdown(
            """
            <div class="flex items-center gap-2 font-bold text-xl text-fifa-green pt-1 nav-brand-marker">
                <span class="text-2xl">⚽</span>
                <span>MatchDay 360</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with nav_home:
        if st.button("Home", key="nav_home", use_container_width=True):
            st.session_state.pop("show_login", None)
            st.session_state.pop("show_register", None)
            st.session_state["landing_scroll"] = "top"
            st.rerun()
    with nav_features:
        if st.button("Features", key="nav_features", use_container_width=True):
            st.session_state["landing_scroll"] = "features"
            st.rerun()
    with nav_about:
        if st.button("About", key="nav_about", use_container_width=True):
            st.session_state["landing_scroll"] = "about"
            st.rerun()
    with nav_login:
        if st.button("Login", key="nav_login", use_container_width=True):
            st.session_state["show_login"] = True
            st.session_state.pop("show_register", None)
            st.rerun()
    with nav_start:
        if st.button("Get Started", key="nav_start", type="primary", use_container_width=True):
            st.session_state["show_register"] = True
            st.session_state.pop("show_login", None)
            st.rerun()


def _render_google_sign_in_button(key: str) -> None:
    """Render Google sign-in using OAuth when configured, otherwise demo login."""
    if GOOGLE_OAUTH_ENABLED:
        oauth_url = auth_service.google_oauth_login()
        if oauth_url:
            st.link_button(
                "🔵 Sign in with Google",
                oauth_url,
                use_container_width=True,
                key=key,
            )
        else:
            st.warning("Google Sign-In is temporarily unavailable.")
        return

    if st.button("🔵 Sign in with Google", use_container_width=True, key=key):
        success, msg = auth_service.demo_google_login()
        if success:
            st.success(msg)
            st.rerun()
        else:
            st.error(msg)


def _render_hero() -> None:
    """Render EcoMetrics-style hero with background image and centered card."""
    st.markdown(
        landing_hero_card(
            badge_text="AI Match Day Companion for FIFA World Cup 2026",
            headline="Your Smart",
            accent_word="Match Day Companion",
            subtitle=(
                "Navigate stadiums, beat the crowds, find your seat, and enjoy every moment — "
                "powered by MatchDay 360 AI, Google Maps, and real-time tournament data."
            ),
            background_url=HERO_BACKGROUND,
        ),
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button(
            "🚀 Get Started Free",
            type="primary",
            use_container_width=True,
            key="hero_register",
        ):
            st.session_state["show_register"] = True
            st.session_state.pop("show_login", None)
            st.rerun()
    with col2:
        if st.button("🔑 Login", use_container_width=True, key="hero_login"):
            st.session_state["show_login"] = True
            st.session_state.pop("show_register", None)
            st.rerun()
    with col3:
        _render_google_sign_in_button("hero_google")


def _render_about() -> None:
    """Render About section."""
    st.markdown(
        section_header("About MatchDay 360", "How GenAI transforms the fan experience", theme="light"),
        unsafe_allow_html=True,
    )
    st.markdown(landing_about_section(), unsafe_allow_html=True)


def _render_features() -> None:
    """Render feature cards grid using Streamlit columns."""
    st.markdown(
        '<div id="features"></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        section_header("Features", "Everything you need for the perfect match day", theme="light"),
        unsafe_allow_html=True,
    )
    row_size = 5
    for i in range(0, len(FEATURES), row_size):
        row = FEATURES[i : i + row_size]
        cols = st.columns(len(row))
        for col, feat in zip(cols, row):
            with col:
                st.markdown(
                    feature_card(feat["title"], feat["desc"], feat["icon"], theme="light"),
                    unsafe_allow_html=True,
                )


def _render_tournament_highlights() -> None:
    """Render live tournament highlight matches."""
    st.markdown(
        section_header("Live Tournament Highlights", "Latest FIFA World Cup 2026 matches", theme="light"),
        unsafe_allow_html=True,
    )
    matches = football_service.get_recent_matches(limit=4)

    if not matches:
        st.info("No match data available at the moment.")
        return

    cols = st.columns(2)
    for idx, m in enumerate(matches):
        home = m.get("homeTeam", {}).get("name", "TBD")
        away = m.get("awayTeam", {}).get("name", "TBD")
        score = football_service.format_match_score(m)
        date = football_service.format_match_date(m)
        status = m.get("status", "SCHEDULED")
        with cols[idx % 2]:
            st.markdown(
                match_card(home, away, score, date, status, theme="light"),
                unsafe_allow_html=True,
            )


def _render_statistics() -> None:
    """Render football statistics KPIs."""
    st.markdown(
        section_header("Tournament Statistics", "FIFA World Cup 2026 at a glance", theme="light"),
        unsafe_allow_html=True,
    )
    stats = football_service.get_tournament_stats()
    top_scorer = cached_get_scorers(limit=1)
    scorer_name = top_scorer[0]["player"]["name"] if top_scorer else "—"
    scorer_goals = top_scorer[0]["goals"] if top_scorer else 0

    kpis_data = [
        ("Matches Today", str(stats["matches_today"]), "Live and upcoming", "⚽", "fifa-green"),
        ("Total Teams", str(stats["total_teams"]), "Record participation", "🌍", "fifa-blue"),
        ("Goals Scored", str(stats["total_goals"]), f"In {stats['finished_matches']} matches", "🥅", "fifa-gold"),
        ("Top Scorer", scorer_name, f"{scorer_goals} goals", "⭐", "fifa-blue"),
        ("Tournament Stage", stats["stage"], f"Season {stats['season_year']}", "🏆", "fifa-green"),
    ]
    cols = st.columns(5)
    for col, (title, value, subtitle, icon, color) in zip(cols, kpis_data):
        with col:
            st.markdown(
                kpi_card(title, value, subtitle, icon, color, theme="light"),
                unsafe_allow_html=True,
            )


def _render_ai_insight() -> None:
    """Render AI Match Insight section."""
    st.markdown(
        section_header("AI Match Insight", "MatchDay 360 AI-powered analysis", theme="light"),
        unsafe_allow_html=True,
    )
    try:
        insight = gemini_service.generate_insight(
            "FIFA World Cup 2026 opening week highlights and fan experience technology"
        )
    except Exception:
        logger.exception("Failed to generate AI insight")
        insight = (
            "The FIFA World Cup 2026 marks a historic first — spanning three nations "
            "with 48 teams and cutting-edge fan experience technology. MatchDay 360 "
            "brings AI-powered navigation, crowd intelligence, and personalized "
            "recommendations to every seat in every stadium."
        )

    st.markdown(landing_ai_insight_card(insight), unsafe_allow_html=True)


def _render_quotes() -> None:
    """Render inspirational football quotes."""
    st.markdown(
        section_header("Football Wisdom", "Inspirational quotes from the beautiful game", theme="light"),
        unsafe_allow_html=True,
    )
    quotes_data = load_json("quotes.json")
    if isinstance(quotes_data, dict):
        quotes_list = quotes_data.get("quotes", [])
    elif isinstance(quotes_data, list):
        quotes_list = quotes_data
    else:
        quotes_list = []

    if not quotes_list:
        quotes_list = [
            {
                "quote": "Some people think football is a matter of life and death. I assure you, it's much more serious than that.",
                "author": "Bill Shankly",
            },
            {
                "quote": "The ball is round, the game lasts 90 minutes. Everything else is pure theory.",
                "author": "Sepp Herberger",
            },
            {
                "quote": "You have to fight to reach your dream. You have to sacrifice and work hard for it.",
                "author": "Lionel Messi",
            },
        ]

    selected = random.sample(quotes_list, min(3, len(quotes_list)))
    cols = st.columns(len(selected))
    for col, q in zip(cols, selected):
        with col:
            st.markdown(
                quote_card(q.get("quote", q.get("text", "")), q.get("author", "Unknown"), theme="light"),
                unsafe_allow_html=True,
            )


def _render_facts() -> None:
    """Render football facts."""
    st.markdown(
        section_header("Did You Know?", "Fascinating football facts", theme="light"),
        unsafe_allow_html=True,
    )
    facts_data = load_json("facts.json")
    if isinstance(facts_data, dict):
        facts_list = facts_data.get("facts", [])
    elif isinstance(facts_data, list):
        facts_list = facts_data
    else:
        facts_list = []

    if not facts_list:
        facts_list = [
            {
                "fact": "The FIFA World Cup 2026 will be the first to feature 48 teams.",
                "category": "FIFA 2026",
            },
            {
                "fact": "The tournament spans 3 countries — USA, Canada, and Mexico.",
                "category": "FIFA 2026",
            },
            {
                "fact": "Over 5 billion people watched the 2022 World Cup.",
                "category": "FIFA",
            },
        ]

    selected = random.sample(facts_list, min(4, len(facts_list)))
    cols = st.columns(2)
    for idx, f in enumerate(selected):
        with cols[idx % 2]:
            st.markdown(
                fact_card(
                    f.get("fact", f.get("text", "")),
                    f.get("category", "FIFA"),
                    theme="light",
                ),
                unsafe_allow_html=True,
            )


def _render_stadium_gallery() -> None:
    """Render stadium gallery cards."""
    st.markdown(
        section_header("Stadium Gallery", "FIFA World Cup 2026 venues", theme="light"),
        unsafe_allow_html=True,
    )
    row_size = 3
    for i in range(0, len(STADIUM_GALLERY), row_size):
        row = STADIUM_GALLERY[i : i + row_size]
        cols = st.columns(len(row))
        for col, s in zip(cols, row):
            with col:
                st.markdown(
                    landing_stadium_card(s["name"], s["location"], s["capacity"]),
                    unsafe_allow_html=True,
                )


def _render_sponsors() -> None:
    """Render sponsors section."""
    st.markdown(
        section_header("Our Partners", "Powering the MatchDay 360 experience", theme="light"),
        unsafe_allow_html=True,
    )
    cols = st.columns(len(SPONSORS))
    for col, sponsor in zip(cols, SPONSORS):
        with col:
            st.markdown(
                f"""<div class="light-card p-5 text-center">
                    <div class="text-fifa-green font-bold text-lg">{sponsor["name"]}</div>
                    <div class="text-slate-500 text-xs mt-1">{sponsor["tier"]}</div>
                </div>""",
                unsafe_allow_html=True,
            )


def _render_footer() -> None:
    """Render the footer section."""
    st.markdown(footer_section(theme="light"), unsafe_allow_html=True)


def _render_login_form() -> None:
    """Render inline login form."""
    _render_top_navbar()
    st.markdown(
        """
        <div class="max-w-md mx-auto mt-8">
            <div class="light-card p-8">
                <h2 class="text-2xl font-bold text-slate-900 mb-1 text-center">Welcome Back</h2>
                <p class="text-slate-500 text-center mb-6">Sign in to your MatchDay 360 account</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.form("login_form"):
        identifier = st.text_input("Email or Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
        if submitted:
            if not identifier or not password:
                st.error("Please fill in all fields.")
            else:
                success, msg = auth_service.login_user(identifier, password)
                if success:
                    st.success(msg)
                    st.session_state.pop("show_login", None)
                    st.rerun()
                else:
                    st.error(msg)
    if st.button("← Back to Landing", key="login_back"):
        st.session_state.pop("show_login", None)
        st.rerun()


def _render_register_form() -> None:
    """Render inline registration form."""
    _render_top_navbar()
    st.markdown(
        """
        <div class="max-w-lg mx-auto mt-8">
            <div class="light-card p-8 mb-4">
                <h2 class="text-2xl font-bold text-slate-900 mb-1 text-center">Create Account</h2>
                <p class="text-slate-500 text-center">Join MatchDay 360 for the ultimate fan experience</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.form("register_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")
        col1, col2 = st.columns(2)
        with col1:
            favorite_team = st.text_input("Favorite Team (optional)")
        with col2:
            language = st.selectbox("Language", ["en", "es", "fr", "de", "ar"], index=0)
        submitted = st.form_submit_button("Register", type="primary", use_container_width=True)
        if submitted:
            if not all([name, email, username, password]):
                st.error("Please fill in all required fields.")
            elif password != confirm:
                st.error("Passwords do not match.")
            else:
                success, msg = auth_service.register_user(
                    name, email, username, password, favorite_team, language,
                )
                if success:
                    st.success(msg)
                    st.session_state.pop("show_register", None)
                    st.session_state["show_login"] = True
                    st.rerun()
                else:
                    st.error(msg)
    if st.button("← Back to Landing", key="register_back"):
        st.session_state.pop("show_register", None)
        st.rerun()


def _apply_scroll_anchor() -> None:
    """Scroll to section if navbar requested it."""
    target = st.session_state.pop("landing_scroll", None)
    if not target:
        return
    anchor = "#features" if target == "features" else ("#about" if target == "about" else "")
    if anchor:
        st.markdown(
            f"""
            <script>
            window.parent.document.querySelector('{anchor}')?.scrollIntoView({{behavior: 'smooth'}});
            </script>
            """,
            unsafe_allow_html=True,
        )


def render_landing_page() -> None:
    """Render the complete public landing page."""
    if st.session_state.get("show_login"):
        _render_login_form()
        return
    if st.session_state.get("show_register"):
        _render_register_form()
        return

    _render_top_navbar()
    _render_hero()
    _render_about()
    _render_features()
    _render_tournament_highlights()
    _render_statistics()
    _render_ai_insight()
    _render_quotes()
    _render_facts()
    _render_stadium_gallery()
    _render_sponsors()
    _render_footer()
    _apply_scroll_anchor()
