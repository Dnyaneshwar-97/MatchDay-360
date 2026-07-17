"""AI service via LangChain + OpenRouter (Qwen) for MatchDay 360."""

from __future__ import annotations

import logging
from typing import Any

from utils.config import GEMINI_ENABLED, OPENROUTER_API_KEY, OPENROUTER_MODEL
from utils.helpers import get_user_context

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are MatchDay 360, an AI Match Day Companion for the FIFA World Cup 2026.
You help fans navigate stadiums, find seats, understand crowd levels, plan transport,
and enjoy the tournament experience. Be friendly, concise, and knowledgeable about football.

When responding:
- Provide practical, actionable advice for match day
- Reference FIFA World Cup 2026 venues when relevant
- If the user speaks a non-English language, respond in that language
- Include accessibility considerations when asked
- Be enthusiastic but professional

User context:
{user_context}

Preferred language: {language}
"""


class GeminiService:
    """LangChain-powered OpenRouter/Qwen integration."""

    def __init__(self) -> None:
        self._llm = None
        self._initialized = False
        if GEMINI_ENABLED:
            self._initialize()

    def _initialize(self) -> None:
        """Initialize the LLM via LangChain + OpenRouter."""
        try:
            from langchain_openai import ChatOpenAI

            self._llm = ChatOpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=OPENROUTER_API_KEY,
                model=OPENROUTER_MODEL,
                temperature=0.7,
                max_tokens=2048,
            )
            self._initialized = True
            logger.info("LLM service initialized successfully (OpenRouter/Qwen)")
        except Exception as exc:
            logger.error("Failed to initialize LLM: %s", exc)
            self._initialized = False

    @property
    def is_available(self) -> bool:
        """Check if OpenRouter service is available."""
        return self._initialized and self._llm is not None

    def _build_messages(self, prompt: str, user: dict[str, Any] | None = None) -> list[tuple[str, str]]:
        """Build LangChain message list with system prompt."""
        language = user.get("language", "en") if user else "en"
        system = SYSTEM_PROMPT.format(
            user_context=get_user_context(user),
            language=language,
        )
        return [("system", system), ("human", prompt)]

    def generate_response(self, prompt: str, user: dict[str, Any] | None = None) -> str:
        """Generate a general AI response."""
        if not self.is_available:
            return self._fallback_response(prompt, user)

        try:
            from langchain_core.messages import HumanMessage, SystemMessage

            language = user.get("language", "en") if user else "en"
            system = SYSTEM_PROMPT.format(
                user_context=get_user_context(user),
                language=language,
            )
            messages = [SystemMessage(content=system), HumanMessage(content=prompt)]
            response = self._llm.invoke(messages)
            return response.content
        except Exception as exc:
            logger.error("OpenRouter generate_response failed: %s", exc)
            return self._fallback_response(prompt, user)

    def generate_summary(self, data_context: str, user: dict[str, Any] | None = None) -> str:
        """Generate a match day summary from aggregated data."""
        prompt = (
            "Create a comprehensive Match Day Summary for the user based on this data. "
            "Include crowd levels, transport recommendations, seat info, and key tips. "
            "Format with clear sections.\n\n"
            f"Data:\n{data_context}"
        )
        return self.generate_response(prompt, user)

    def generate_insight(self, topic: str, user: dict[str, Any] | None = None) -> str:
        """Generate a brief AI insight on a specific topic."""
        prompt = (
            f"Provide a brief, insightful commentary (2-3 sentences) about: {topic}. "
            "Make it relevant to FIFA World Cup 2026 match day experience."
        )
        return self.generate_response(prompt, user)

    def generate_crowd_recommendation(self, crowd_data: str, user: dict[str, Any] | None = None) -> str:
        """Generate crowd management recommendation."""
        prompt = (
            "Based on this crowd data, recommend the best gate and timing for entry. "
            "Be specific and practical.\n\n"
            f"Crowd data:\n{crowd_data}"
        )
        return self.generate_response(prompt, user)

    def generate_transport_plan(self, transport_data: str, user: dict[str, Any] | None = None) -> str:
        """Generate transport plan recommendation."""
        prompt = (
            "Based on this transport and parking data, create a personalized "
            "transport plan for getting to the stadium.\n\n"
            f"Transport data:\n{transport_data}"
        )
        return self.generate_response(prompt, user)

    @staticmethod
    def _fallback_response(prompt: str, user: dict[str, Any] | None = None) -> str:
        """Provide demo responses when Openrouter API is unavailable."""
        name = user.get("name", "Fan") if user else "Fan"
        team = user.get("favorite_team", "your team") if user else "your team"
        prompt_lower = prompt.lower()

        if "crowd" in prompt_lower or "gate" in prompt_lower:
            return (
                f"Hi {name}! Based on current crowd levels, I recommend entering via "
                "Gate B which has the lowest congestion at 45%. Arrive 90 minutes before "
                "kickoff for the smoothest experience. Food Court A also has shorter lines right now."
            )
        if "transport" in prompt_lower or "parking" in prompt_lower:
            return (
                f"Hi {name}! Parking Lot P2 has 120 spots available and is closest to Gate B. "
                "Consider taking the stadium shuttle from the transit hub — it runs every 10 minutes "
                "and reduces your carbon footprint. Allow 45 minutes for the full journey."
            )
        if "summary" in prompt_lower or "match day" in prompt_lower:
            return (
                f"🏟️ Match Day Summary for {name}\n\n"
                f"**Team:** Cheering for {team}\n"
                "**Crowd:** Gate B recommended (45% capacity)\n"
                "**Parking:** P2 has availability (120 spots)\n"
                "**Tip:** Arrive 90 min early, grab food at Court A\n"
                "**Weather:** Clear, 22°C — perfect match conditions!"
            )
        if "insight" in prompt_lower or "world cup" in prompt_lower:
            return (
                "The FIFA World Cup 2026 will be the first edition hosted across "
                "three nations — USA, Canada, and Mexico — featuring 48 teams and "
                "104 matches. Stadium technology like MatchDay 360 ensures every fan "
                "has an unforgettable experience."
            )
        return (
            f"Hi {name}! I'm MatchDay 360, your AI match day companion. "
            "I can help with stadium navigation, crowd management, transport planning, "
            "and tournament information. (Running in demo mode — configure OPENROUTER_API_KEY for full AI.)"
        )


gemini_service = GeminiService()
