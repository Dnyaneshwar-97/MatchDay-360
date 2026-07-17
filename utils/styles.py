"""Tailwind CSS and custom style injection for MatchDay 360."""

from __future__ import annotations

import streamlit as st

from utils.constants import FIFA_BLUE, FIFA_CARD, FIFA_DARK, FIFA_GOLD, FIFA_GREEN


def _tailwind_cdn() -> str:
    """Return Tailwind pre-built CSS link (Streamlit blocks <script> tags)."""
    return """<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tailwindcss/ui@latest/dist/tailwind-ui.min.css">"""


def _tailwind_utilities() -> str:
    """Generate CSS for all Tailwind utility classes used in our components.

    Since Streamlit strips <script> tags, the Tailwind CDN JIT won't run.
    We define the utilities we actually use as plain CSS.
    """
    return f"""
          /* ===== Tailwind-equivalent utility classes ===== */

          /* Display & Flex */
          .flex {{ display: flex; }}
          .inline-flex {{ display: inline-flex; }}
          .inline-block {{ display: inline-block; }}
          .grid {{ display: grid; }}
          .hidden {{ display: none; }}
          .block {{ display: block; }}
          .relative {{ position: relative; }}

          .flex-col {{ flex-direction: column; }}
          .flex-wrap {{ flex-wrap: wrap; }}
          .flex-1 {{ flex: 1 1 0%; }}

          .items-center {{ align-items: center; }}
          .items-start {{ align-items: flex-start; }}
          .justify-center {{ justify-content: center; }}
          .justify-between {{ justify-content: space-between; }}

          .gap-2 {{ gap: 0.5rem; }}
          .gap-3 {{ gap: 0.75rem; }}
          .gap-4 {{ gap: 1rem; }}
          .gap-6 {{ gap: 1.5rem; }}
          .gap-8 {{ gap: 2rem; }}
          .gap-10 {{ gap: 2.5rem; }}

          /* Grid columns */
          .grid-cols-1 {{ grid-template-columns: repeat(1, minmax(0, 1fr)); }}
          .grid-cols-2 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}

          @media (min-width: 768px) {{
            .md\\:grid-cols-2 {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
            .md\\:grid-cols-3 {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
            .md\\:grid-cols-4 {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
            .md\\:flex {{ display: flex; }}
            .md\\:text-6xl {{ font-size: 3.75rem; line-height: 1; }}
            .md\\:text-xl {{ font-size: 1.25rem; line-height: 1.75rem; }}
            .md\\:py-24 {{ padding-top: 6rem; padding-bottom: 6rem; }}
            .md\\:px-12 {{ padding-left: 3rem; padding-right: 3rem; }}
            .md\\:py-14 {{ padding-top: 3.5rem; padding-bottom: 3.5rem; }}
            .md\\:p-10 {{ padding: 2.5rem; }}
          }}

          @media (min-width: 1024px) {{
            .lg\\:grid-cols-3 {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
            .lg\\:grid-cols-4 {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
            .lg\\:grid-cols-5 {{ grid-template-columns: repeat(5, minmax(0, 1fr)); }}
            .lg\\:px-8 {{ padding-left: 2rem; padding-right: 2rem; }}
          }}

          /* Spacing */
          .p-0 {{ padding: 0; }}
          .p-4 {{ padding: 1rem; }}
          .p-5 {{ padding: 1.25rem; }}
          .p-6 {{ padding: 1.5rem; }}
          .p-8 {{ padding: 2rem; }}
          .px-2 {{ padding-left: 0.5rem; padding-right: 0.5rem; }}
          .px-3 {{ padding-left: 0.75rem; padding-right: 0.75rem; }}
          .px-4 {{ padding-left: 1rem; padding-right: 1rem; }}
          .px-6 {{ padding-left: 1.5rem; padding-right: 1.5rem; }}
          .py-1 {{ padding-top: 0.25rem; padding-bottom: 0.25rem; }}
          .py-2 {{ padding-top: 0.5rem; padding-bottom: 0.5rem; }}
          .py-10 {{ padding-top: 2.5rem; padding-bottom: 2.5rem; }}
          .py-12 {{ padding-top: 3rem; padding-bottom: 3rem; }}
          .py-16 {{ padding-top: 4rem; padding-bottom: 4rem; }}
          .pt-1 {{ padding-top: 0.25rem; }}
          .pt-6 {{ padding-top: 1.5rem; }}
          .pb-6 {{ padding-bottom: 1.5rem; }}

          .m-0 {{ margin: 0; }}
          .mb-1 {{ margin-bottom: 0.25rem; }}
          .mb-2 {{ margin-bottom: 0.5rem; }}
          .mb-3 {{ margin-bottom: 0.75rem; }}
          .mb-4 {{ margin-bottom: 1rem; }}
          .mb-6 {{ margin-bottom: 1.5rem; }}
          .mb-8 {{ margin-bottom: 2rem; }}
          .mb-10 {{ margin-bottom: 2.5rem; }}
          .mt-1 {{ margin-top: 0.25rem; }}
          .mt-2 {{ margin-top: 0.5rem; }}
          .mt-3 {{ margin-top: 0.75rem; }}
          .mt-4 {{ margin-top: 1rem; }}
          .mt-6 {{ margin-top: 1.5rem; }}
          .mt-8 {{ margin-top: 2rem; }}
          .mt-12 {{ margin-top: 3rem; }}
          .mt-16 {{ margin-top: 4rem; }}
          .mr-2 {{ margin-right: 0.5rem; }}
          .mx-auto {{ margin-left: auto; margin-right: auto; }}

          /* Sizing */
          .w-12 {{ width: 3rem; }}
          .w-full {{ width: 100%; }}
          .h-3 {{ height: 0.75rem; }}
          .h-12 {{ height: 3rem; }}
          .h-40 {{ height: 10rem; }}
          .h-full {{ height: 100%; }}
          .min-w-\\[120px\\] {{ min-width: 120px; }}
          .min-w-\\[140px\\] {{ min-width: 140px; }}
          .max-w-md {{ max-width: 28rem; }}
          .max-w-lg {{ max-width: 32rem; }}
          .max-w-2xl {{ max-width: 42rem; }}
          .max-w-4xl {{ max-width: 56rem; }}
          .max-w-5xl {{ max-width: 64rem; }}
          .max-w-7xl {{ max-width: 80rem; }}

          /* Typography */
          .text-xs {{ font-size: 0.75rem; line-height: 1rem; }}
          .text-sm {{ font-size: 0.875rem; line-height: 1.25rem; }}
          .text-lg {{ font-size: 1.125rem; line-height: 1.75rem; }}
          .text-xl {{ font-size: 1.25rem; line-height: 1.75rem; }}
          .text-2xl {{ font-size: 1.5rem; line-height: 2rem; }}
          .text-3xl {{ font-size: 1.875rem; line-height: 2.25rem; }}
          .text-4xl {{ font-size: 2.25rem; line-height: 2.5rem; }}
          .text-5xl {{ font-size: 3rem; line-height: 1; }}

          .font-medium {{ font-weight: 500; }}
          .font-semibold {{ font-weight: 600; }}
          .font-bold {{ font-weight: 700; }}
          .font-extrabold {{ font-weight: 800; }}
          .italic {{ font-style: italic; }}
          .uppercase {{ text-transform: uppercase; }}
          .tracking-wider {{ letter-spacing: 0.05em; }}
          .leading-tight {{ line-height: 1.25; }}
          .leading-relaxed {{ line-height: 1.625; }}
          .text-center {{ text-align: center; }}
          .text-left {{ text-align: left; }}
          .text-right {{ text-align: right; }}

          /* Colors */
          .text-white {{ color: #ffffff; }}
          .text-slate-400 {{ color: #94a3b8; }}
          .text-slate-500 {{ color: #64748b; }}
          .text-slate-600 {{ color: #475569; }}
          .text-slate-700 {{ color: #334155; }}
          .text-slate-900 {{ color: #0f172a; }}
          .text-gray-300 {{ color: #d1d5db; }}
          .text-gray-400 {{ color: #9ca3af; }}
          .text-gray-500 {{ color: #6b7280; }}
          .text-fifa-green {{ color: {FIFA_GREEN}; }}
          .text-fifa-blue {{ color: {FIFA_BLUE}; }}
          .text-fifa-gold {{ color: {FIFA_GOLD}; }}
          .text-emerald-800 {{ color: #065f46; }}

          .bg-white {{ background-color: #ffffff; }}
          .bg-emerald-100 {{ background-color: #d1fae5; }}
          .bg-slate-50 {{ background-color: #f8fafc; }}

          /* Borders */
          .border {{ border-width: 1px; }}
          .border-t {{ border-top-width: 1px; }}
          .border-l-4 {{ border-left-width: 4px; }}
          .border-slate-200 {{ border-color: #e2e8f0; }}
          .border-emerald-200 {{ border-color: #a7f3d0; }}
          .border-fifa-gold {{ border-color: {FIFA_GOLD}; }}
          .border-fifa-green {{ border-color: {FIFA_GREEN}; }}
          .rounded-full {{ border-radius: 9999px; }}
          .rounded-xl {{ border-radius: 0.75rem; }}
          .rounded-3xl {{ border-radius: 1.5rem; }}

          /* Misc */
          .overflow-hidden {{ overflow: hidden; }}
          .z-10 {{ z-index: 10; }}
          .space-y-2 > * + * {{ margin-top: 0.5rem; }}
          .space-y-3 > * + * {{ margin-top: 0.75rem; }}
          .transition-all {{ transition: all 0.3s ease; }}
          .transition-shadow {{ transition: box-shadow 0.3s ease; }}
          .transition-transform {{ transition: transform 0.3s ease; }}
          .hover\\:shadow-lg:hover {{ box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1), 0 4px 6px -4px rgba(0,0,0,0.1); }}

          /* Animations */
          .animate-fade-in {{ animation: fadeIn 0.5s ease-in-out; }}
          .animate-slide-up {{ animation: slideUp 0.6s ease-out; }}

          @keyframes fadeIn {{
            0% {{ opacity: 0; }}
            100% {{ opacity: 1; }}
          }}
          @keyframes slideUp {{
            0% {{ opacity: 0; transform: translateY(20px); }}
            100% {{ opacity: 1; transform: translateY(0); }}
          }}

          /* Group hover */
          .group:hover .group-hover\\:from-emerald-200 {{ --tw-gradient-from: #a7f3d0; }}

          /* Additional utilities for app pages */
          .w-10 {{ width: 2.5rem; }}
          .w-16 {{ width: 4rem; }}
          .w-32 {{ width: 8rem; }}
          .h-2 {{ height: 0.5rem; }}
          .h-16 {{ height: 4rem; }}
          .whitespace-pre-wrap {{ white-space: pre-wrap; }}
          .rounded-lg {{ border-radius: 0.5rem; }}

          .bg-gray-700\\/50 {{ background-color: rgba(55, 65, 81, 0.5); }}
          .bg-fifa-dark\\/50 {{ background-color: rgba(11, 17, 32, 0.5); }}

          .border-fifa-green\\/20 {{ border-color: rgba(0, 166, 81, 0.2); }}
          .border-fifa-blue\\/20 {{ border-color: rgba(50, 98, 149, 0.2); }}
          .border-fifa-gold\\/20 {{ border-color: rgba(212, 175, 55, 0.2); }}

          .bg-red-500 {{ background-color: #ef4444; }}
          .text-red-500 {{ color: #ef4444; }}
          .bg-fifa-green {{ background-color: {FIFA_GREEN}; }}
          .bg-fifa-blue {{ background-color: {FIFA_BLUE}; }}
          .bg-fifa-gold {{ background-color: {FIFA_GOLD}; }}

          @media (min-width: 1024px) {{
            .lg\\:grid-cols-6 {{ grid-template-columns: repeat(6, minmax(0, 1fr)); }}
          }}
    """


def _shared_css() -> str:
    """CSS shared across landing and authenticated modes."""
    return f"""
          @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

          html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
          }}

          .gradient-text {{
            background: linear-gradient(135deg, {FIFA_BLUE}, {FIFA_GREEN});
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
          }}

          .gradient-btn {{
            background: linear-gradient(135deg, {FIFA_BLUE}, {FIFA_GREEN});
            color: white;
            border: none;
            border-radius: 0.75rem;
            padding: 0.75rem 1.5rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
          }}

          .gradient-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(50, 98, 149, 0.4);
          }}

          @keyframes float {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-10px); }}
          }}

          .float-animation {{
            animation: float 3s ease-in-out infinite;
          }}

          .stButton > button {{
            border-radius: 0.75rem;
            font-weight: 600;
            transition: all 0.3s ease;
          }}

          #MainMenu {{visibility: hidden;}}
          footer {{visibility: hidden;}}
          header {{visibility: hidden;}}
    """


def _landing_css() -> str:
    """Light EcoMetrics-style theme for public landing pages."""
    return f"""
          .stApp.landing-mode {{
            background: #ffffff;
          }}

          .landing-mode .block-container {{
            padding-top: 5rem;
            max-width: 100%;
            padding-left: 1rem;
            padding-right: 1rem;
          }}

          .landing-mode div[data-testid="stSidebar"] {{
            display: none;
          }}

          .landing-mode [data-testid="collapsedControl"] {{
            display: none;
          }}

          .light-card {{
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 1rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
            transition: all 0.3s ease;
          }}

          .light-card:hover {{
            box-shadow: 0 10px 25px rgba(15, 23, 42, 0.08);
            border-color: rgba(0, 166, 81, 0.35);
          }}

          .landing-hero {{
            position: relative;
            min-height: 85vh;
            display: flex;
            align-items: center;
            overflow: hidden;
            border-radius: 1.5rem;
            margin-bottom: 2rem;
          }}

          .landing-hero-bg {{
            position: absolute;
            inset: 0;
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
          }}

          .landing-hero-overlay {{
            position: absolute;
            inset: 0;
            background: linear-gradient(
              to bottom,
              rgba(6, 78, 59, 0.55) 0%,
              rgba(6, 95, 70, 0.35) 50%,
              rgba(6, 78, 59, 0.65) 100%
            );
          }}

          .landing-hero-card {{
            background: rgba(248, 250, 252, 0.95);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid rgba(226, 232, 240, 0.8);
            border-radius: 1.5rem;
            box-shadow: 0 25px 50px -12px rgba(15, 23, 42, 0.25);
          }}

          .landing-section {{
            background: #ffffff;
            padding: 3rem 0;
          }}

          .landing-section-alt {{
            background: #f8fafc;
            padding: 3rem 0;
          }}

          .landing-nav-bar {{
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            z-index: 999;
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border-bottom: 1px solid #e2e8f0;
            padding: 0.75rem 1.5rem;
          }}

          .landing-nav-link {{
            color: #334155;
            font-weight: 500;
            font-size: 0.95rem;
            transition: color 0.2s ease;
          }}

          .landing-nav-link:hover {{
            color: {FIFA_GREEN};
          }}

          .landing-nav-link-active {{
            color: {FIFA_GREEN};
            background: #ecfdf5;
            padding: 0.35rem 0.85rem;
            border-radius: 9999px;
            font-weight: 600;
          }}

          .landing-mode .stButton > button[kind="primary"] {{
            background: {FIFA_GREEN};
            border: none;
            color: white;
          }}

          .landing-mode .stButton > button[kind="primary"]:hover {{
            background: #008f47;
            box-shadow: 0 4px 15px rgba(0, 166, 81, 0.35);
          }}

          .landing-mode .stButton > button[kind="secondary"] {{
            background: white;
            border: 2px solid {FIFA_GREEN};
            color: {FIFA_GREEN};
          }}

          .landing-mode .stButton > button[kind="secondary"]:hover {{
            background: #ecfdf5;
          }}

          .landing-cta-primary {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            background: {FIFA_GREEN};
            color: white;
            font-weight: 600;
            padding: 1rem 2rem;
            border-radius: 0.75rem;
            font-size: 1.05rem;
            transition: all 0.2s ease;
          }}

          .landing-cta-secondary {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.5rem;
            background: white;
            color: {FIFA_GREEN};
            font-weight: 600;
            padding: 1rem 2rem;
            border-radius: 0.75rem;
            font-size: 1.05rem;
            border: 2px solid {FIFA_GREEN};
            transition: all 0.2s ease;
          }}

          div[data-testid="stVerticalBlock"] > div:has(.landing-nav-spacer) {{
            margin-top: 0;
          }}

          .landing-nav-spacer {{
            height: 4.5rem;
          }}

          .landing-mode div[data-testid="stHorizontalBlock"]:has(.nav-brand-marker) {{
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            z-index: 999;
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border-bottom: 1px solid #e2e8f0;
            padding: 0.65rem 1.5rem 0.85rem;
            margin: 0;
          }}
    """


def _app_css() -> str:
    """Dark FIFA theme for authenticated app pages."""
    return f"""
          .stApp.app-mode {{
            background: linear-gradient(135deg, {FIFA_DARK} 0%, #0f172a 50%, {FIFA_DARK} 100%);
          }}

          .glass-card {{
            background: rgba(26, 35, 50, 0.8);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 1rem;
            transition: all 0.3s ease;
          }}

          .glass-card:hover {{
            border-color: rgba(50, 98, 149, 0.5);
            box-shadow: 0 8px 32px rgba(50, 98, 149, 0.15);
          }}

          .fifa-glow {{
            box-shadow: 0 0 20px rgba(0, 166, 81, 0.3);
          }}

          div[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, {FIFA_DARK} 0%, {FIFA_CARD} 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.05);
          }}

          div[data-testid="stSidebar"] .stMarkdown h1,
          div[data-testid="stSidebar"] .stMarkdown h2,
          div[data-testid="stSidebar"] .stMarkdown h3 {{
            color: white;
          }}

          .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, {FIFA_BLUE}, {FIFA_GREEN});
            border: none;
          }}

          .stButton > button[kind="primary"]:hover {{
            transform: translateY(-1px);
            box-shadow: 0 4px 15px rgba(50, 98, 149, 0.4);
          }}

          .hero-gradient {{
            background: linear-gradient(135deg, rgba(50,98,149,0.3) 0%, rgba(0,166,81,0.2) 50%, rgba(11,17,32,0.9) 100%);
          }}
    """


def inject_global_styles(mode: str = "landing") -> None:
    """Inject Tailwind CDN and all theme CSS based on active mode."""
    if mode == "landing":
        override = """
          .stApp, .stApp[class*="st-emotion"] {
              background: #ffffff !important;
              color: #0f172a !important;
              color-scheme: light !important;
          }
          [data-testid="stAppViewContainer"] {
              background: #ffffff !important;
          }
          [data-testid="stHeader"] {
              background: rgba(255,255,255,0.95) !important;
              backdrop-filter: blur(12px);
          }
          section[data-testid="stSidebar"] {
              display: none !important;
          }
          [data-testid="collapsedControl"] {
              display: none !important;
          }
          .block-container {
              padding-top: 1rem !important;
              max-width: 100% !important;
          }
          [data-testid="stMarkdownContainer"] p,
          [data-testid="stMarkdownContainer"] li,
          [data-testid="stMarkdownContainer"] span {
              color: #334155 !important;
          }
          [data-testid="stMarkdownContainer"] h1,
          [data-testid="stMarkdownContainer"] h2,
          [data-testid="stMarkdownContainer"] h3 {
              color: #0f172a !important;
          }
          .stButton > button {
              color: #334155 !important;
              border-color: #e2e8f0 !important;
              background: #ffffff !important;
          }
        """
    else:
        override = f"""
          .stApp, .stApp[class*="st-emotion"] {{
              background: linear-gradient(135deg, {FIFA_DARK} 0%, #0f172a 50%, {FIFA_DARK} 100%) !important;
              color: #F8FAFC !important;
          }}
          [data-testid="stSidebarCollapsedControl"],
          [data-testid="collapsedControl"],
          button[data-testid="stExpandSidebarButton"] {{
              visibility: visible !important;
              opacity: 1 !important;
          }}
        """

    st.markdown(
        f"""
        <style>
        {_tailwind_utilities()}
        {_shared_css()}
        {_landing_css()}
        {_app_css()}
        {override}
        </style>
        """,
        unsafe_allow_html=True,
    )


def set_theme_mode(mode: str) -> None:
    """Apply landing or app theme by overriding background and sidebar visibility."""
    if mode == "landing":
        st.markdown(
            """
            <style>
            .stApp[class*="st-emotion-cache"] {
                background: #ffffff !important;
                color: #0f172a !important;
                color-scheme: light !important;
            }
            [data-testid="stAppViewContainer"] {
                background: #ffffff !important;
            }
            [data-testid="stHeader"] {
                background: rgba(255,255,255,0.95) !important;
                backdrop-filter: blur(12px);
            }
            section[data-testid="stSidebar"] {
                display: none !important;
            }
            [data-testid="collapsedControl"] {
                display: none !important;
            }
            .block-container {
                padding-top: 1rem !important;
                max-width: 100% !important;
            }
            .stButton > button {
                color: #334155 !important;
                border-color: #e2e8f0 !important;
                background: #ffffff !important;
            }
            .stButton > button[kind="primary"] {
                background: #00A651 !important;
                border: none !important;
                color: white !important;
            }
            .stButton > button[kind="primary"]:hover {
                background: #008f47 !important;
            }
            .stMarkdown, .stMarkdown p, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
                color: #0f172a !important;
            }
            [data-testid="stMarkdownContainer"] p {
                color: #334155 !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <style>
            .stApp {{
                background: linear-gradient(135deg, {FIFA_DARK} 0%, #0f172a 50%, {FIFA_DARK} 100%) !important;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )
