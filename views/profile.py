"""User Profile page for MatchDay 360."""

from __future__ import annotations

import logging
from typing import Any

import streamlit as st

from services.auth_service import auth_service
from utils.constants import SUPPORTED_LANGUAGES
from utils.ui_components import section_header, user_avatar

logger = logging.getLogger(__name__)

DEMO_MATCH_HISTORY: list[dict[str, str]] = [
    {"date": "Jun 15, 2026", "match": "Brazil vs Argentina", "venue": "MetLife Stadium", "result": "2-1"},
    {"date": "Jun 12, 2026", "match": "Portugal vs Netherlands", "venue": "Hard Rock Stadium", "result": "3-0"},
    {"date": "Jun 18, 2026", "match": "Spain vs England", "venue": "AT&T Stadium", "result": "1-1"},
]


def render_profile_page() -> None:
    """Render the User Profile page."""
    user = st.session_state.get("user", {})
    if not user:
        st.warning("No user data available.")
        return

    name = user.get("name", "Unknown")
    email = user.get("email", "")
    username = user.get("username", "")
    favorite_team = user.get("favorite_team", "")
    language = user.get("language", "en")
    ticket = user.get("ticket", "")
    seat = user.get("seat", "")
    created_date = user.get("created_date", "")
    profile_pic = user.get("profile_pic", "")
    user_id = user.get("id")

    st.markdown(
        """
        <div class="mb-6 animate-fade-in">
            <h1 class="text-3xl font-bold text-white mb-2">
                👤 My <span class="gradient-text">Profile</span>
            </h1>
            <p class="text-gray-400">Manage your match day preferences and personal information.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_avatar, col_info = st.columns([1, 3])
    with col_avatar:
        if profile_pic:
            st.markdown(
                f"""
                <div class="glass-card p-6 text-center">
                    <img src="{profile_pic}" alt="Profile"
                         class="w-24 h-24 rounded-full mx-auto mb-3 border-2 border-fifa-blue"
                         referrerpolicy="no-referrer">
                    <div class="text-white font-semibold text-lg">{name}</div>
                    <div class="text-gray-400 text-sm">@{username}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""
                <div class="glass-card p-6 text-center">
                    <div class="mx-auto mb-3 flex justify-center">
                        {user_avatar(name, "w-24 h-24 text-3xl")}
                    </div>
                    <div class="text-white font-semibold text-lg">{name}</div>
                    <div class="text-gray-400 text-sm">@{username}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_info:
        st.markdown(
            f"""
            <div class="glass-card p-6">
                <h3 class="text-white font-semibold mb-4">Account Information</h3>
                <div class="grid grid-cols-2 gap-4 text-sm">
                    <div>
                        <div class="text-gray-400">Email</div>
                        <div class="text-white">{email}</div>
                    </div>
                    <div>
                        <div class="text-gray-400">Member Since</div>
                        <div class="text-white">{created_date[:10] if created_date else "N/A"}</div>
                    </div>
                    <div>
                        <div class="text-gray-400">Favorite Team</div>
                        <div class="text-fifa-gold font-semibold">{favorite_team or "Not set"}</div>
                    </div>
                    <div>
                        <div class="text-gray-400">Language</div>
                        <div class="text-white">{SUPPORTED_LANGUAGES.get(language, language)}</div>
                    </div>
                    <div>
                        <div class="text-gray-400">Ticket</div>
                        <div class="text-white">{ticket or "Not assigned"}</div>
                    </div>
                    <div>
                        <div class="text-gray-400">Seat</div>
                        <div class="text-white">{seat or "Not assigned"}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(section_header("Update Profile"), unsafe_allow_html=True)

    with st.form("profile_form"):
        col1, col2 = st.columns(2)
        with col1:
            new_name = st.text_input("Full Name", value=name)
            new_team = st.text_input("Favorite Team", value=favorite_team)
            new_ticket = st.text_input("Ticket Number", value=ticket)
        with col2:
            lang_options = list(SUPPORTED_LANGUAGES.keys())
            lang_labels = list(SUPPORTED_LANGUAGES.values())
            current_idx = lang_options.index(language) if language in lang_options else 0
            new_language = st.selectbox("Preferred Language", lang_options, index=current_idx, format_func=lambda x: SUPPORTED_LANGUAGES.get(x, x))
            new_seat = st.text_input("Seat (e.g., Section B, Row D, Seat 12)", value=seat)

        submitted = st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True)
        if submitted and user_id:
            updates: dict[str, Any] = {}
            if new_name != name:
                updates["name"] = new_name
            if new_team != favorite_team:
                updates["favorite_team"] = new_team
            if new_language != language:
                updates["language"] = new_language
            if new_ticket != ticket:
                updates["ticket"] = new_ticket
            if new_seat != seat:
                updates["seat"] = new_seat

            if updates:
                success, msg = auth_service.update_profile(user_id, **updates)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
            else:
                st.info("No changes detected.")

    st.markdown(section_header("Match History", "Your attended matches"), unsafe_allow_html=True)
    history_html = ""
    for match in DEMO_MATCH_HISTORY:
        history_html += f"""
        <div class="glass-card p-4 flex items-center justify-between">
            <div>
                <div class="text-white font-semibold">{match["match"]}</div>
                <div class="text-gray-400 text-xs">{match["venue"]}</div>
            </div>
            <div class="text-right">
                <div class="text-fifa-gold font-bold">{match["result"]}</div>
                <div class="text-gray-500 text-xs">{match["date"]}</div>
            </div>
        </div>
        """
    st.markdown(
        f'<div class="space-y-3 mb-6">{history_html}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="glass-card p-6">
            <h3 class="text-white font-semibold mb-3">⚙️ Preferences</h3>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                <div class="flex items-center justify-between">
                    <span class="text-gray-300">Wheelchair Mode</span>
                    <span class="text-white font-semibold">
        """ + ("Enabled ♿" if st.session_state.get("wheelchair_mode") else "Disabled") + """
                    </span>
                </div>
                <div class="flex items-center justify-between">
                    <span class="text-gray-300">Chat History</span>
                    <span class="text-white font-semibold">
        """ + f"{len(st.session_state.get('chat_history', []))} messages" + """
                    </span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
