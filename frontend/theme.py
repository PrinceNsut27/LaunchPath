"""Centralised LaunchPath Design System — single source of truth for all frontend tokens."""

from typing import Any

import streamlit as st

# ---- Colour Tokens ----
PRIMARY = "#2457D6"
PRIMARY_HOVER = "#1947B8"
NAVY = "#172033"
TEXT = "#344054"
MUTED = "#667085"
BACKGROUND = "#F8FAFC"
SURFACE = "#FFFFFF"
BORDER = "#E4E7EC"
SUCCESS = "#12A36D"
WARNING = "#E9A23B"
DANGER = "#D92D20"
INFO = "#2E90FA"

# ---- Typography Tokens ----
FONT_FAMILY = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
FONT_SIZE_XS = "12px"
FONT_SIZE_SM = "14px"
FONT_SIZE_BASE = "16px"
FONT_SIZE_LG = "18px"
FONT_SIZE_XL = "24px"
FONT_SIZE_2XL = "32px"
FONT_SIZE_HERO = "46px"

FONT_WEIGHT_NORMAL = 400
FONT_WEIGHT_MEDIUM = 500
FONT_WEIGHT_SEMIBOLD = 600
FONT_WEIGHT_BOLD = 700

# ---- Spacing Tokens (4px scale) ----
SPACE_1 = "4px"
SPACE_2 = "8px"
SPACE_3 = "12px"
SPACE_4 = "16px"
SPACE_5 = "20px"
SPACE_6 = "24px"
SPACE_8 = "32px"
SPACE_10 = "40px"
SPACE_12 = "48px"
SPACE_16 = "64px"

# ---- Radius, Shadow & Layout Tokens ----
RADIUS_SM = "6px"
RADIUS_MD = "10px"
RADIUS_LG = "14px"
RADIUS_XL = "18px"

SHADOW_CARD = "0 1px 2px rgba(16, 24, 40, 0.05)"
SHADOW_HOVER = "0 4px 12px rgba(16, 24, 40, 0.08)"

CONTENT_MAX_WIDTH = "1200px"
SIDEBAR_WIDTH = "260px"

# ---- Shared Plotly Chart Theme ----
PLOTLY_LAYOUT_DEFAULTS: dict[str, Any] = {
    "font": {"family": FONT_FAMILY, "color": TEXT, "size": 13},
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "margin": {"l": 16, "r": 16, "t": 32, "b": 16},
    "xaxis": {"gridcolor": BORDER, "zerolinecolor": BORDER},
    "yaxis": {"gridcolor": BORDER, "zerolinecolor": BORDER},
}


def inject_global_theme() -> None:
    """Inject the single-source-of-truth CSS stylesheet built from design tokens."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: {FONT_FAMILY};
            color: {TEXT};
        }}

        .stApp {{
            background-color: {BACKGROUND};
        }}

        .block-container {{
            max-width: {CONTENT_MAX_WIDTH};
            padding-top: {SPACE_8};
            padding-bottom: {SPACE_12};
        }}

        h1 {{
            color: {NAVY};
            font-size: {FONT_SIZE_2XL};
            font-weight: {FONT_WEIGHT_BOLD};
            letter-spacing: -0.025em;
            line-height: 1.2;
        }}

        h2 {{
            color: {NAVY};
            font-size: {FONT_SIZE_XL};
            font-weight: {FONT_WEIGHT_SEMIBOLD};
            letter-spacing: -0.02em;
        }}

        h3, h4 {{
            color: {NAVY};
            font-size: {FONT_SIZE_LG};
            font-weight: {FONT_WEIGHT_SEMIBOLD};
        }}

        p, li {{
            color: {TEXT};
            font-size: {FONT_SIZE_SM};
            line-height: 1.6;
        }}

        /* Sidebar */
        section[data-testid="stSidebar"] {{
            background-color: {SURFACE};
            border-right: 1px solid {BORDER};
            min-width: {SIDEBAR_WIDTH};
        }}

        section[data-testid="stSidebar"] .stButton > button {{
            text-align: left;
            justify-content: flex-start;
            border-radius: {RADIUS_MD};
            font-size: {FONT_SIZE_SM};
            font-weight: {FONT_WEIGHT_MEDIUM};
            padding: {SPACE_2} {SPACE_3};
        }}

        /* Bordered cards / containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {SURFACE};
            border: 1px solid {BORDER};
            border-radius: {RADIUS_LG};
            box-shadow: {SHADOW_CARD};
            transition: box-shadow 0.15s ease;
        }}

        div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
            box-shadow: {SHADOW_HOVER};
        }}

        /* Metric cards */
        div[data-testid="stMetric"] {{
            background-color: {SURFACE};
            border: 1px solid {BORDER};
            border-radius: {RADIUS_MD};
            padding: {SPACE_4};
            box-shadow: {SHADOW_CARD};
        }}

        div[data-testid="stMetricLabel"] {{
            color: {MUTED};
            font-size: {FONT_SIZE_XS};
            font-weight: {FONT_WEIGHT_MEDIUM};
        }}

        div[data-testid="stMetricValue"] {{
            color: {NAVY};
            font-size: {FONT_SIZE_XL};
            font-weight: {FONT_WEIGHT_SEMIBOLD};
        }}

        /* Buttons */
        .stButton > button {{
            border-radius: {RADIUS_MD};
            font-weight: {FONT_WEIGHT_MEDIUM};
            font-size: {FONT_SIZE_SM};
        }}

        .stButton > button[kind="primary"] {{
            background-color: {PRIMARY};
            border-color: {PRIMARY};
            color: {SURFACE};
        }}

        .stButton > button[kind="primary"]:hover {{
            background-color: {PRIMARY_HOVER};
            border-color: {PRIMARY_HOVER};
        }}

        /* Tabs */
        button[data-baseweb="tab"] {{
            font-size: {FONT_SIZE_SM};
            font-weight: {FONT_WEIGHT_MEDIUM};
            color: {MUTED};
        }}

        button[data-baseweb="tab"][aria-selected="true"] {{
            color: {PRIMARY};
            font-weight: {FONT_WEIGHT_SEMIBOLD};
        }}

        hr {{
            border-color: {BORDER};
            margin: {SPACE_5} 0;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
