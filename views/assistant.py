"""AI Assistant page with RAG-powered chat for MatchDay 360."""

from __future__ import annotations

import logging
from typing import Any

import streamlit as st

from services.gemini_service import gemini_service
from services.rag_service import rag_service
from utils.helpers import get_user_context
from utils.ui_components import section_header

logger = logging.getLogger(__name__)

SUGGESTED_QUESTIONS: list[str] = [
    "What items are prohibited in the stadium?",
    "Where is the nearest food court to my seat?",
    "What accessibility features are available?",
    "How do I get to the stadium from downtown?",
    "What time do the gates open?",
    "Where can I find medical assistance?",
    "What parking options are available?",
    "Is there free WiFi in the stadium?",
]


def _init_chat_history() -> None:
    """Initialize chat history in session state."""
    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []


def _get_ai_response(question: str, user: dict[str, Any] | None) -> str:
    """Get response from RAG service, falling back to OpenRouter."""
    try:
        rag_answer = rag_service.query(question, user)
        if rag_answer and "configure OPENROUTER_API_KEY" not in rag_answer:
            return rag_answer
    except Exception:
        logger.exception("RAG query failed")

    try:
        return gemini_service.generate_response(question, user)
    except Exception:
        logger.exception("OpenRouter response failed")
        return gemini_service._fallback_response(question, user)


def render_assistant_page() -> None:
    """Render the AI Assistant chat interface."""
    user = st.session_state.get("user", {})
    name = user.get("name", "Fan")

    _init_chat_history()

    st.markdown(
        f"""
        <div class="mb-6 animate-fade-in">
            <h1 class="text-3xl font-bold text-white mb-2">
                🤖 AI <span class="gradient-text">Assistant</span>
            </h1>
            <p class="text-gray-400">
                Hi {name}! Ask me anything about the stadium, your match day, or the tournament.
                I'm powered by MatchDay 360 AI with RAG-augmented stadium knowledge.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns([3, 1])
    with col2:
        st.markdown(
            """
            <div class="glass-card p-4">
                <h4 class="text-white font-semibold text-sm mb-3">💡 Try asking</h4>
            </div>
            """,
            unsafe_allow_html=True,
        )
        for q in SUGGESTED_QUESTIONS[:5]:
            if st.button(q, key=f"suggest_{q[:20]}", use_container_width=True):
                st.session_state["chat_history"].append({"role": "user", "content": q})
                with st.spinner("Thinking..."):
                    response = _get_ai_response(q, user)
                st.session_state["chat_history"].append({"role": "assistant", "content": response})
                st.rerun()

        if st.button("🗑️ Clear Chat", use_container_width=True, key="clear_chat"):
            st.session_state["chat_history"] = []
            st.rerun()

        st.markdown(
            f"""
            <div class="glass-card p-4 mt-4">
                <h4 class="text-white font-semibold text-sm mb-2">👤 Your Context</h4>
                <div class="text-gray-400 text-xs space-y-1">
                    <div>Name: {name}</div>
                    <div>Team: {user.get("favorite_team", "Not set")}</div>
                    <div>Seat: {user.get("seat", "Not assigned")}</div>
                    <div>Lang: {user.get("language", "en")}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col1:
        chat_container = st.container()
        with chat_container:
            if not st.session_state["chat_history"]:
                st.markdown(
                    """
                    <div class="glass-card p-8 text-center">
                        <div class="text-5xl mb-4">🤖</div>
                        <h3 class="text-white text-xl font-semibold mb-2">How can I help you today?</h3>
                        <p class="text-gray-400 text-sm">
                            I know about stadium rules, navigation, food options, parking,
                            accessibility, and more. Ask me anything!
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            for message in st.session_state["chat_history"]:
                role = message["role"]
                content = message["content"]
                with st.chat_message(role, avatar="🤖" if role == "assistant" else "👤"):
                    st.markdown(content)

        user_input = st.chat_input("Ask me anything about your match day experience...")
        if user_input:
            st.session_state["chat_history"].append({"role": "user", "content": user_input})
            with st.chat_message("user", avatar="👤"):
                st.markdown(user_input)

            with st.chat_message("assistant", avatar="🤖"):
                with st.spinner("Thinking..."):
                    response = _get_ai_response(user_input, user)
                st.markdown(response)
            st.session_state["chat_history"].append({"role": "assistant", "content": response})
