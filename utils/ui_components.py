"""Reusable Tailwind-styled UI components for MatchDay 360."""

from __future__ import annotations

import html
from typing import Any


def kpi_card(
    title: str,
    value: str,
    subtitle: str = "",
    icon: str = "📊",
    color: str = "fifa-blue",
    theme: str = "dark",
) -> str:
    """Render a KPI metric card."""
    safe_title = html.escape(title)
    safe_value = html.escape(value)
    safe_subtitle = html.escape(subtitle)
    if theme == "light":
        accent = "#00A651" if color == "fifa-green" else ("#326295" if color == "fifa-blue" else "#D4AF37")
        return f"""
        <div class="light-card p-6 animate-fade-in" style="border-top: 4px solid {accent};">
            <div class="flex items-center justify-between mb-3">
                <span class="text-2xl">{icon}</span>
                <span class="text-xs text-slate-500 uppercase tracking-wider font-semibold">{safe_title}</span>
            </div>
            <div class="text-3xl font-bold text-slate-900 mt-2">{safe_value}</div>
            <div class="text-sm mt-2 font-medium" style="color: {accent};">{safe_subtitle}</div>
        </div>
        """
    return f"""
    <div class="glass-card p-6 animate-fade-in hover:border-{color}/50">
        <div class="flex items-center justify-between mb-3">
            <span class="text-2xl">{icon}</span>
            <span class="text-xs text-gray-400 uppercase tracking-wider">{safe_title}</span>
        </div>
        <div class="text-3xl font-bold text-white mt-2">{safe_value}</div>
        <div class="text-{color} text-sm mt-2">{safe_subtitle}</div>
    </div>
    """


def feature_card(
    title: str,
    description: str,
    icon: str = "⚽",
    theme: str = "dark",
) -> str:
    """Render a feature highlight card."""
    safe_title = html.escape(title)
    safe_desc = html.escape(description)
    if theme == "light":
        return f"""
        <div class="light-card p-6 h-full animate-slide-up hover:shadow-lg transition-shadow">
            <div class="w-12 h-12 bg-emerald-100 rounded-xl flex items-center justify-center text-2xl mb-4">
                {icon}
            </div>
            <h3 class="text-lg font-bold text-slate-900 mb-2">{safe_title}</h3>
            <p class="text-slate-600 text-sm leading-relaxed">{safe_desc}</p>
        </div>
        """
    return f"""
    <div class="glass-card p-6 h-full animate-slide-up hover:scale-[1.02] transition-transform">
        <div class="text-3xl mb-4">{icon}</div>
        <h3 class="text-lg font-semibold text-white mb-2">{safe_title}</h3>
        <p class="text-gray-400 text-sm leading-relaxed">{safe_desc}</p>
    </div>
    """


def section_header(title: str, subtitle: str = "", theme: str = "dark") -> str:
    """Render a section header."""
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    if theme == "light":
        subtitle_html = (
            f'<p class="text-slate-600 mt-3 text-lg max-w-2xl mx-auto">{safe_subtitle}</p>'
            if subtitle
            else ""
        )
        return f"""
        <div class="mb-10 animate-slide-up text-center">
            <h2 class="text-3xl md:text-4xl font-bold text-slate-900">{safe_title}</h2>
            {subtitle_html}
        </div>
        """
    subtitle_html = (
        f'<p class="text-gray-400 mt-2 text-lg">{safe_subtitle}</p>' if subtitle else ""
    )
    return f"""
    <div class="mb-8 animate-slide-up">
        <h2 class="text-3xl font-bold gradient-text">{safe_title}</h2>
        {subtitle_html}
    </div>
    """


def badge(text: str, color: str = "fifa-green", theme: str = "dark") -> str:
    """Render a small badge/pill."""
    safe_text = html.escape(text)
    if theme == "light":
        return f"""
        <span class="inline-flex items-center gap-2 px-4 py-2 bg-emerald-100 text-emerald-800
                     rounded-full text-sm font-semibold border border-emerald-200">
            {safe_text}
        </span>
        """
    return f"""
    <span class="inline-block px-3 py-1 text-xs font-semibold rounded-full
                 bg-{color}/20 text-{color} border border-{color}/30">
        {safe_text}
    </span>
    """


def progress_bar(label: str, percentage: float, color: str = "fifa-green") -> str:
    """Render a labeled progress bar."""
    safe_label = html.escape(label)
    pct = max(0, min(100, percentage))
    bar_color = "fifa-green" if pct < 60 else ("fifa-gold" if pct < 80 else "red-500")
    return f"""
    <div class="mb-4">
        <div class="flex justify-between text-sm mb-1">
            <span class="text-gray-300">{safe_label}</span>
            <span class="text-{color} font-semibold">{pct:.0f}%</span>
        </div>
        <div class="w-full bg-gray-700/50 rounded-full h-3">
            <div class="bg-{bar_color} h-3 rounded-full transition-all duration-500"
                 style="width: {pct}%"></div>
        </div>
    </div>
    """


def quote_card(quote: str, author: str, theme: str = "dark") -> str:
    """Render an inspirational quote card."""
    safe_quote = html.escape(quote)
    safe_author = html.escape(author)
    if theme == "light":
        return f"""
        <div class="light-card p-6 border-l-4 border-fifa-gold">
            <p class="text-slate-700 italic text-lg leading-relaxed">"{safe_quote}"</p>
            <p class="text-fifa-green font-semibold mt-4">— {safe_author}</p>
        </div>
        """
    return f"""
    <div class="glass-card p-6 border-l-4 border-fifa-gold">
        <p class="text-gray-300 italic text-lg leading-relaxed">"{safe_quote}"</p>
        <p class="text-fifa-gold font-semibold mt-4">— {safe_author}</p>
    </div>
    """


def fact_card(fact: str, category: str = "FIFA", theme: str = "dark") -> str:
    """Render a football fact card."""
    safe_fact = html.escape(fact)
    safe_category = html.escape(category)
    if theme == "light":
        return f"""
        <div class="light-card p-5">
            <span class="text-xs text-fifa-blue uppercase tracking-wider font-semibold">{safe_category}</span>
            <p class="text-slate-700 mt-2 text-sm leading-relaxed">{safe_fact}</p>
        </div>
        """
    return f"""
    <div class="glass-card p-5">
        <span class="text-xs text-fifa-blue uppercase tracking-wider">{safe_category}</span>
        <p class="text-gray-300 mt-2 text-sm leading-relaxed">{safe_fact}</p>
    </div>
    """


def hero_section(title: str, subtitle: str, cta_text: str = "Get Started") -> str:
    """Render the landing page hero section (legacy dark)."""
    safe_title = html.escape(title)
    safe_subtitle = html.escape(subtitle)
    safe_cta = html.escape(cta_text)
    return f"""
    <div class="hero-gradient rounded-3xl p-12 mb-8 text-center animate-fade-in">
        <div class="float-animation inline-block text-6xl mb-6">⚽</div>
        <h1 class="text-5xl font-extrabold text-white mb-4">{safe_title}</h1>
        <p class="text-xl text-gray-300 max-w-2xl mx-auto mb-8">{safe_subtitle}</p>
        <div class="inline-block gradient-btn text-lg">{safe_cta}</div>
    </div>
    """


def landing_hero_card(
    badge_text: str,
    headline: str,
    accent_word: str,
    subtitle: str,
    background_url: str,
) -> str:
    """Render EcoMetrics-style hero with full-width background and centered card."""
    safe_badge = html.escape(badge_text)
    safe_headline = html.escape(headline)
    safe_accent = html.escape(accent_word)
    safe_subtitle = html.escape(subtitle)
    safe_bg = html.escape(background_url)
    return f"""
    <section class="landing-hero animate-fade-in">
        <div class="landing-hero-bg" style="background-image: url('{safe_bg}');"></div>
        <div class="landing-hero-overlay" aria-hidden="true"></div>
        <div class="relative z-10 w-full max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-16 md:py-24">
            <div class="landing-hero-card text-center px-6 py-10 md:px-12 md:py-14">
                <div class="mb-6 flex justify-center">
                    <span class="inline-flex items-center gap-2 px-4 py-2 bg-emerald-100 text-emerald-800
                                 rounded-full text-sm font-semibold border border-emerald-200">
                        ⚽ {safe_badge}
                    </span>
                </div>
                <h1 class="text-4xl md:text-6xl font-bold text-slate-900 mb-6 leading-tight">
                    {safe_headline} <span class="text-fifa-green">{safe_accent}</span>
                </h1>
                <p class="text-lg md:text-xl text-slate-700 mb-8 max-w-2xl mx-auto leading-relaxed">
                    {safe_subtitle}
                </p>
            </div>
        </div>
    </section>
    """


def landing_navbar_brand() -> str:
    """Render fixed navbar brand bar (visual shell; actions via Streamlit buttons)."""
    return """
    <div class="landing-nav-spacer" style="height: 4rem;"></div>
    <div class="landing-nav-bar">
        <div class="max-w-7xl mx-auto flex items-center justify-between">
            <div class="flex items-center gap-2 font-bold text-xl text-fifa-green">
                <span class="text-2xl">⚽</span>
                <span>MatchDay 360</span>
            </div>
            <div class="hidden md:flex items-center gap-6 text-sm">
                <span class="landing-nav-link-active">Home</span>
                <span class="landing-nav-link">Features</span>
                <span class="landing-nav-link">About</span>
            </div>
        </div>
    </div>
    """


def footer_section(theme: str = "dark") -> str:
    """Render the app footer."""
    if theme == "light":
        return """
        <footer class="bg-slate-50 border-t border-slate-200 mt-16 py-12 px-6">
            <div class="max-w-7xl mx-auto">
                <div class="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
                    <div>
                        <h4 class="text-slate-900 font-bold mb-3">MatchDay 360</h4>
                        <p class="text-slate-600 text-sm">Your AI Match Day Companion for FIFA World Cup 2026.</p>
                    </div>
                    <div>
                        <h4 class="text-slate-900 font-semibold mb-3">Links</h4>
                        <ul class="space-y-2 text-slate-600 text-sm">
                            <li>About</li>
                            <li>Contact</li>
                            <li>GitHub</li>
                        </ul>
                    </div>
                    <div>
                        <h4 class="text-slate-900 font-semibold mb-3">Legal</h4>
                        <ul class="space-y-2 text-slate-600 text-sm">
                            <li>Privacy Policy</li>
                            <li>Terms of Service</li>
                            <li>Cookie Policy</li>
                        </ul>
                    </div>
                    <div>
                        <h4 class="text-slate-900 font-semibold mb-3">Powered By</h4>
                        <ul class="space-y-2 text-slate-600 text-sm">
                            <li>MatchDay 360 AI</li>
                            <li>Google Maps API</li>
                            <li>ESPN FIFA World Cup API</li>
                            <li>Streamlit</li>
                        </ul>
                    </div>
                </div>
                <div class="border-t border-slate-200 pt-6 text-center">
                    <div class="text-xl font-bold gradient-text mb-2">MatchDay 360</div>
                    <p class="text-slate-500 text-xs">&copy; 2026 MatchDay 360. All rights reserved.</p>
                    <p class="text-slate-400 text-xs mt-1">Made with passion for the beautiful game</p>
                </div>
            </div>
        </footer>
        """
    return """
    <div class="glass-card p-8 mt-12 text-center">
        <div class="text-2xl font-bold gradient-text mb-2">MatchDay 360</div>
        <p class="text-gray-400 text-sm mb-4">AI Match Day Companion for FIFA World Cup 2026</p>
        <div class="flex justify-center gap-6 text-gray-500 text-xs">
            <span>© 2026 MatchDay 360</span>
            <span>•</span>
            <span>Powered by MatchDay 360 AI</span>
            <span>•</span>
            <span>FIFA World Cup 2026</span>
        </div>
    </div>
    """


def sponsor_row(sponsors: list[dict[str, str]], theme: str = "dark") -> str:
    """Render sponsor logos/names row."""
    items = ""
    for sponsor in sponsors:
        name = html.escape(sponsor.get("name", ""))
        tier = html.escape(sponsor.get("tier", ""))
        if theme == "light":
            items += f"""
            <div class="light-card p-5 text-center flex-1 min-w-[140px]">
                <div class="text-fifa-green font-bold text-lg">{name}</div>
                <div class="text-slate-500 text-xs mt-1">{tier}</div>
            </div>
            """
        else:
            items += f"""
            <div class="glass-card p-4 text-center flex-1 min-w-[120px]">
                <div class="text-fifa-gold font-bold text-lg">{name}</div>
                <div class="text-gray-500 text-xs mt-1">{tier}</div>
            </div>
            """
    return f"""
    <div class="flex flex-wrap gap-4 justify-center mt-6">{items}</div>
    """


def alert_box(message: str, alert_type: str = "info") -> str:
    """Render an alert/notification box."""
    colors = {
        "info": ("fifa-blue", "ℹ️"),
        "success": ("fifa-green", "✅"),
        "warning": ("fifa-gold", "⚠️"),
        "error": ("red-500", "❌"),
    }
    color, icon = colors.get(alert_type, colors["info"])
    safe_message = html.escape(message)
    return f"""
    <div class="glass-card p-4 border-l-4 border-{color} mb-4">
        <span class="mr-2">{icon}</span>
        <span class="text-gray-300">{safe_message}</span>
    </div>
    """


def grid_wrapper(items_html: str, columns: int = 3) -> str:
    """Wrap items in a responsive grid."""
    col_class = {
        1: "grid-cols-1",
        2: "grid-cols-1 md:grid-cols-2",
        3: "grid-cols-1 md:grid-cols-2 lg:grid-cols-3",
        4: "grid-cols-1 md:grid-cols-2 lg:grid-cols-4",
        5: "grid-cols-2 md:grid-cols-3 lg:grid-cols-5",
    }
    return f"""
    <div class="grid {col_class.get(columns, 'grid-cols-3')} gap-6 mb-8">
        {items_html}
    </div>
    """


def match_card(
    home: str,
    away: str,
    score: str,
    date: str,
    status: str = "SCHEDULED",
    theme: str = "dark",
) -> str:
    """Render a match fixture card."""
    safe_home = html.escape(home)
    safe_away = html.escape(away)
    safe_score = html.escape(score)
    safe_date = html.escape(date)
    safe_status = html.escape(status)
    status_color = (
        "fifa-green" if status == "FINISHED" else ("fifa-gold" if status == "IN_PLAY" else "fifa-blue")
    )
    card_class = "light-card" if theme == "light" else "glass-card"
    text_home = "text-slate-900" if theme == "light" else "text-white"
    text_date = "text-slate-500" if theme == "light" else "text-gray-500"
    return f"""
    <div class="{card_class} p-5 text-center">
        <div class="text-xs text-{status_color} uppercase mb-3 font-semibold">{safe_status}</div>
        <div class="flex items-center justify-between">
            <div class="flex-1 text-right">
                <div class="{text_home} font-semibold">{safe_home}</div>
            </div>
            <div class="px-4">
                <div class="text-2xl font-bold text-fifa-gold">{safe_score}</div>
                <div class="text-xs {text_date}">{safe_date}</div>
            </div>
            <div class="flex-1 text-left">
                <div class="{text_home} font-semibold">{safe_away}</div>
            </div>
        </div>
    </div>
    """


def user_avatar(name: str, size: str = "w-12 h-12") -> str:
    """Render a user avatar circle with initials."""
    initials = "".join(word[0].upper() for word in name.split()[:2]) if name else "?"
    safe_initials = html.escape(initials)
    return f"""
    <div class="{size} rounded-full bg-gradient-to-br from-fifa-blue to-fifa-green
                flex items-center justify-center text-white font-bold text-lg">
        {safe_initials}
    </div>
    """


def landing_about_section() -> str:
    """Render the About section with two-column layout."""
    return """
    <section id="about" class="landing-section-alt px-4 sm:px-6 lg:px-8">
        <div class="max-w-7xl mx-auto">
            <div class="light-card p-8 md:p-10">
                <div class="grid grid-cols-1 md:grid-cols-2 gap-10">
                    <div>
                        <h3 class="text-xl font-bold text-slate-900 mb-4">GenAI-Powered Experience</h3>
                        <p class="text-slate-600 leading-relaxed mb-4">
                            MatchDay 360 leverages OpenRouter's AI model to deliver
                            personalized, context-aware assistance throughout your entire match day journey.
                            From route planning to crowd avoidance to real-time AI insights — every
                            recommendation is tailored to you.
                        </p>
                        <p class="text-slate-500 text-sm leading-relaxed">
                            Our RAG pipeline processes stadium FAQs and documentation, enabling the AI
                            assistant to answer venue-specific questions with grounded, accurate information.
                        </p>
                    </div>
                    <div>
                        <h3 class="text-xl font-bold text-slate-900 mb-4">Complete Stadium Intelligence</h3>
                        <ul class="space-y-3 text-slate-700">
                            <li class="flex items-start gap-2">
                                <span class="text-fifa-green font-bold">✓</span>
                                <span>Real-time crowd density monitoring across all zones</span>
                            </li>
                            <li class="flex items-start gap-2">
                                <span class="text-fifa-green font-bold">✓</span>
                                <span>Indoor graph-based navigation with Dijkstra pathfinding</span>
                            </li>
                            <li class="flex items-start gap-2">
                                <span class="text-fifa-green font-bold">✓</span>
                                <span>Interactive seat maps with nearest amenity discovery</span>
                            </li>
                            <li class="flex items-start gap-2">
                                <span class="text-fifa-green font-bold">✓</span>
                                <span>Accessibility-first design with wheelchair-safe routes</span>
                            </li>
                            <li class="flex items-start gap-2">
                                <span class="text-fifa-green font-bold">✓</span>
                                <span>Live tournament data from ESPN FIFA World Cup API</span>
                            </li>
                            <li class="flex items-start gap-2">
                                <span class="text-fifa-green font-bold">✓</span>
                                <span>Multilingual support: EN, ES, FR, DE, AR</span>
                            </li>
                        </ul>
                    </div>
                </div>
            </div>
        </div>
    </section>
    """


def landing_stadium_card(name: str, location: str, capacity: str) -> str:
    """Render a light-themed stadium gallery card."""
    safe_name = html.escape(name)
    safe_location = html.escape(location)
    safe_capacity = html.escape(capacity)
    return f"""
    <div class="light-card p-0 overflow-hidden group">
        <div class="h-40 bg-gradient-to-br from-emerald-100 to-blue-50
                    flex items-center justify-center text-5xl
                    group-hover:from-emerald-200 group-hover:to-blue-100 transition-all duration-500">
            🏟️
        </div>
        <div class="p-4">
            <h3 class="text-slate-900 font-semibold text-lg">{safe_name}</h3>
            <p class="text-slate-500 text-sm">{safe_location}</p>
            <p class="text-fifa-green text-xs mt-1 font-medium">Capacity: {safe_capacity}</p>
        </div>
    </div>
    """


def landing_ai_insight_card(insight: str) -> str:
    """Render AI insight card in light theme."""
    safe_insight = html.escape(insight)
    return f"""
    <div class="light-card p-6 border-l-4 border-fifa-green max-w-4xl mx-auto">
        <div class="flex items-center gap-3 mb-3">
            <span class="text-2xl">🧠</span>
            <span class="text-fifa-green font-semibold text-sm uppercase tracking-wider">AI Insight</span>
        </div>
        <p class="text-slate-700 leading-relaxed">{safe_insight}</p>
        <p class="text-slate-400 text-xs mt-3">Powered by MatchDay 360 AI</p>
    </div>
    """
