"""Authentication service with bcrypt and Google OAuth for MatchDay 360."""

from __future__ import annotations

import logging
import re
import secrets
import urllib.parse
from typing import Any

import bcrypt
import requests
import streamlit as st

from services.database import db
from utils.config import (
    GOOGLE_CLIENT_ID,
    GOOGLE_CLIENT_SECRET,
    GOOGLE_OAUTH_ENABLED,
    GOOGLE_REDIRECT_URI,
)

logger = logging.getLogger(__name__)

EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9_]{3,30}$")


class AuthService:
    """Handles user registration, login, OAuth, and session management."""

    def __init__(self) -> None:
        self._db = db

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """Verify a password against its bcrypt hash."""
        try:
            return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
        except (ValueError, TypeError):
            return False

    def register_user(
        self,
        name: str,
        email: str,
        username: str,
        password: str,
        favorite_team: str = "",
        language: str = "en",
    ) -> tuple[bool, str]:
        """Register a new user with email/password."""
        if not name.strip():
            return False, "Name is required."
        if not EMAIL_PATTERN.match(email):
            return False, "Invalid email address."
        if not USERNAME_PATTERN.match(username):
            return False, "Username must be 3-30 alphanumeric characters."
        if len(password) < 6:
            return False, "Password must be at least 6 characters."

        if self._db.get_user_by_email(email):
            return False, "Email already registered."
        if self._db.get_user_by_username(username):
            return False, "Username already taken."

        password_hash = self.hash_password(password)
        user_id = self._db.create_user(
            name=name.strip(),
            email=email.strip().lower(),
            username=username.strip().lower(),
            password_hash=password_hash,
            favorite_team=favorite_team.strip(),
            language=language,
        )
        if user_id is None:
            return False, "Registration failed. Please try again."

        logger.info("User registered: %s", email)
        return True, "Registration successful! Please log in."

    def login_user(self, identifier: str, password: str) -> tuple[bool, str]:
        """Authenticate user by email or username."""
        identifier = identifier.strip().lower()
        user = self._db.get_user_by_email(identifier) or self._db.get_user_by_username(identifier)

        if not user:
            return False, "Invalid credentials."
        if not user.get("password_hash"):
            return False, "This account uses Google Sign-In. Please use that method."
        if not self.verify_password(password, user["password_hash"]):
            return False, "Invalid credentials."

        self._set_session(user)
        logger.info("User logged in: %s", user["email"])
        return True, f"Welcome back, {user['name']}!"

    def google_oauth_login(self) -> str | None:
        """Generate Google OAuth authorization URL."""
        if not GOOGLE_OAUTH_ENABLED:
            return None
        params = {
            "client_id": GOOGLE_CLIENT_ID,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "state": secrets.token_urlsafe(16),
        }
        st.session_state["oauth_state"] = params["state"]
        return "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)

    def handle_google_callback(self, code: str, state: str) -> tuple[bool, str]:
        """Exchange OAuth code for tokens and create/login user."""
        if not GOOGLE_OAUTH_ENABLED:
            return False, "Google OAuth is not configured."

        stored_state = st.session_state.get("oauth_state")
        if not stored_state or stored_state != state:
            return False, "Invalid OAuth state. Please try again."

        try:
            token_resp = requests.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "redirect_uri": GOOGLE_REDIRECT_URI,
                    "grant_type": "authorization_code",
                },
                timeout=10,
            )
            token_resp.raise_for_status()
            tokens = token_resp.json()

            user_resp = requests.get(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={"Authorization": f"Bearer {tokens['access_token']}"},
                timeout=10,
            )
            user_resp.raise_for_status()
            google_user = user_resp.json()
        except requests.RequestException as exc:
            logger.error("Google OAuth failed: %s", exc)
            return False, "Google authentication failed. Please try again."

        email = google_user.get("email", "")
        google_id = google_user.get("id", "")
        name = google_user.get("name", "Google User")
        profile_pic = google_user.get("picture", "")

        user = self._db.get_user_by_google_id(google_id) or self._db.get_user_by_email(email)
        if not user:
            username = email.split("@")[0] + "_" + secrets.token_hex(3)
            user_id = self._db.create_user(
                name=name,
                email=email,
                username=username,
                google_id=google_id,
                profile_pic=profile_pic,
            )
            if user_id is None:
                return False, "Failed to create Google account."
            user = self._db.get_user_by_id(user_id)
        elif not user.get("google_id"):
            self._db.update_user(user["id"], google_id=google_id, profile_pic=profile_pic)

        if user:
            self._set_session(user)
            return True, f"Welcome, {user['name']}!"

        return False, "Authentication failed."

    def demo_google_login(self) -> tuple[bool, str]:
        """Demo Google login when OAuth credentials are not configured."""
        demo_email = "demo.google@matchday360.com"
        user = self._db.get_user_by_email(demo_email)
        if not user:
            user_id = self._db.create_user(
                name="Demo Google User",
                email=demo_email,
                username="demo_google",
                google_id="demo_google_id",
                favorite_team="Brazil",
                language="en",
                seat="Section B, Row D, Seat 12",
                ticket="WC2026-DEMO-001",
            )
            user = self._db.get_user_by_id(user_id) if user_id else None

        if user:
            self._set_session(user)
            return True, f"Welcome, {user['name']}! (Demo Google Sign-In)"

        return False, "Demo login failed."

    def logout(self) -> None:
        """Clear authentication session state."""
        keys_to_clear = [
            "authenticated",
            "user",
            "user_id",
            "chat_history",
            "oauth_state",
            "current_page",
        ]
        for key in keys_to_clear:
            st.session_state.pop(key, None)
        logger.info("User logged out")

    def is_authenticated(self) -> bool:
        """Check if user is currently authenticated."""
        return st.session_state.get("authenticated", False)

    def get_current_user(self) -> dict[str, Any] | None:
        """Get the currently logged-in user."""
        if not self.is_authenticated():
            return None
        return st.session_state.get("user")

    def update_profile(self, user_id: int, **fields: Any) -> tuple[bool, str]:
        """Update user profile fields."""
        if self._db.update_user(user_id, **fields):
            user = self._db.get_user_by_id(user_id)
            if user:
                st.session_state["user"] = user
            return True, "Profile updated successfully."
        return False, "Failed to update profile."

    def require_auth(self) -> bool:
        """Check authentication and show warning if not logged in."""
        if self.is_authenticated():
            return True
        st.warning("Please log in to access this feature.")
        return False

    @staticmethod
    def _set_session(user: dict[str, Any]) -> None:
        """Set session state for authenticated user."""
        st.session_state["authenticated"] = True
        st.session_state["user"] = user
        st.session_state["user_id"] = user["id"]
        if "chat_history" not in st.session_state:
            st.session_state["chat_history"] = []


auth_service = AuthService()
