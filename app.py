"""MatchDay 360 — AI Match Day Companion for FIFA World Cup 2026.

Main application entry point with routing, session state, and sidebar navigation.
"""

from __future__ import annotations

import logging
from typing import Any

import streamlit as st

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="MatchDay 360",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

from utils.styles import inject_global_styles


def _init_session_state() -> None:
    """Initialize all required session state variables."""
    defaults: dict[str, Any] = {
        "authenticated": False,
        "user": None,
        "user_id": None,
        "chat_history": [],
        "wheelchair_mode": False,
        "language": "en",
        "current_page": "Dashboard",
        "show_login": False,
        "show_register": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _handle_oauth_callback() -> None:
    """Handle Google OAuth callback if present in query params."""
    params = st.query_params
    code = params.get("code")
    state = params.get("state")
    if code and state:
        from services.auth_service import auth_service

        success, msg = auth_service.handle_google_callback(code, state)
        if success:
            st.success(msg)
            st.query_params.clear()
            st.rerun()
        else:
            st.error(msg)
            st.query_params.clear()


def _render_sidebar() -> str:
    """Render the sidebar with user info and navigation menu."""
    from streamlit_option_menu import option_menu

    from utils.constants import MENU_ICONS, MENU_LABELS

    user = st.session_state.get("user", {})
    name = user.get("name", "User") if user else "User"
    email = user.get("email", "") if user else ""
    profile_pic = user.get("profile_pic", "") if user else ""

    with st.sidebar:
        initials = "".join(w[0].upper() for w in name.split()[:2]) if name else "U"
        if profile_pic:
            st.markdown(
                f"""<div style="text-align:center;margin-bottom:1rem;">
                    <img src="{profile_pic}" alt="Profile"
                         style="width:64px;height:64px;border-radius:50%;margin:0 auto;display:block;
                                border:2px solid #326295;"
                         referrerpolicy="no-referrer">
                    <div style="color:white;font-weight:600;margin-top:8px;">{name}</div>
                    <div style="color:#9CA3AF;font-size:12px;">{email}</div>
                </div>""",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""<div style="text-align:center;margin-bottom:1rem;">
                    <div style="width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,#326295,#00A651);
                                display:flex;align-items:center;justify-content:center;margin:0 auto;
                                color:#fff;font-weight:700;font-size:1.25rem;">{initials}</div>
                    <div style="color:white;font-weight:600;margin-top:8px;">{name}</div>
                    <div style="color:#9CA3AF;font-size:12px;">{email}</div>
                </div>""",
                unsafe_allow_html=True,
            )

        st.markdown("---")

        selected = option_menu(
            menu_title=None,
            options=MENU_LABELS,
            icons=MENU_ICONS,
            default_index=0,
            styles={
                "container": {"padding": "0", "background-color": "transparent"},
                "icon": {"color": "#326295", "font-size": "16px"},
                "nav-link": {
                    "font-size": "14px",
                    "text-align": "left",
                    "margin": "2px 0",
                    "padding": "8px 12px",
                    "border-radius": "8px",
                    "color": "#D1D5DB",
                    "--hover-color": "rgba(50, 98, 149, 0.15)",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(135deg, rgba(50,98,149,0.3), rgba(0,166,81,0.2))",
                    "color": "white",
                    "font-weight": "600",
                },
            },
        )

        st.markdown("---")

        if st.button("🚪 Logout", use_container_width=True, key="sidebar_logout"):
            from services.auth_service import auth_service

            auth_service.logout()
            st.rerun()

        st.markdown(
            """
            <div style="text-align: center; margin-top: 20px;">
                <div style="font-size: 12px; color: #6B7280;">
                    MatchDay 360 v1.0<br>
                    Powered by MatchDay 360 AI
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return selected


def _route_to_page(page_name: str) -> None:
    """Route to the appropriate page based on selection."""
    page_map = {
        "Dashboard": "views.dashboard",
        "AI Assistant": "views.assistant",
        "Route to Stadium": "views.route_to_stadium",
        "Indoor Navigation": "views.indoor_navigation",
        "Seat Finder": "views.seat_finder",
        "Crowd Management": "views.crowd",
        "Transport": "views.transport",
        "Tournament Hub": "views.tournament",
        "Accessibility": "views.accessibility",
        "Stadium Guide": "views.stadium_guide",
        "Profile": "views.profile",
    }

    render_functions = {
        "Dashboard": "render_dashboard_page",
        "AI Assistant": "render_assistant_page",
        "Route to Stadium": "render_route_page",
        "Indoor Navigation": "render_indoor_navigation_page",
        "Seat Finder": "render_seat_finder_page",
        "Crowd Management": "render_crowd_page",
        "Transport": "render_transport_page",
        "Tournament Hub": "render_tournament_page",
        "Accessibility": "render_accessibility_page",
        "Stadium Guide": "render_stadium_guide_page",
        "Profile": "render_profile_page",
    }

    module_name = page_map.get(page_name)
    func_name = render_functions.get(page_name)

    if not module_name or not func_name:
        st.error(f"Page '{page_name}' not found.")
        return

    try:
        import importlib

        module = importlib.import_module(module_name)
        render_func = getattr(module, func_name)
        render_func()
    except Exception:
        logger.exception("Failed to render page: %s", page_name)
        st.error(f"Failed to load {page_name}. Please try again.")
        st.markdown(
            """
            <div class="glass-card p-6 text-center mt-4">
                <div class="text-4xl mb-3">⚠️</div>
                <p class="text-gray-400">An error occurred while loading this page.
                Check the console logs for details.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def main() -> None:
    """Application entry point."""
    _init_session_state()
    _handle_oauth_callback()

    if not st.session_state.get("authenticated"):
        inject_global_styles(mode="landing")
        from views.landing import render_landing_page

        render_landing_page()
    else:
        inject_global_styles(mode="app")
        selected = _render_sidebar()
        st.session_state["current_page"] = selected
        _route_to_page(selected)


if __name__ == "__main__":
    main()
