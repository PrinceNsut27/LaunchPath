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
FONT_SIZE_XL = "26px"
FONT_SIZE_2XL = "32px"
FONT_SIZE_HERO = "52px"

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
            padding-top: {SPACE_5};
            padding-bottom: {SPACE_12};
        }}

        /* Hide default Streamlit chrome header padding gap on landing */
        header[data-testid="stHeader"] {{
            background-color: transparent;
            height: 2.2rem;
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
            font-weight: {FONT_WEIGHT_SEMIBOLD};
            font-size: {FONT_SIZE_SM};
            padding: 0.55rem 1.1rem;
            transition: all 0.15s ease;
        }}

        .stButton > button[kind="secondary"] {{
            background-color: {SURFACE};
            border: 1px solid {BORDER};
            color: {NAVY};
        }}

        .stButton > button[kind="secondary"]:hover {{
            background-color: {BACKGROUND};
            border-color: {MUTED};
            color: {NAVY};
        }}

        .stButton > button[kind="primary"] {{
            background-color: {PRIMARY};
            border: 1px solid {PRIMARY};
            color: {SURFACE};
            box-shadow: 0 1px 2px rgba(36, 87, 214, 0.2);
        }}

        .stButton > button[kind="primary"]:hover {{
            background-color: {PRIMARY_HOVER};
            border-color: {PRIMARY_HOVER};
            box-shadow: 0 4px 10px rgba(36, 87, 214, 0.24);
        }}

        /* Homepage SaaS layout classes */
        .lp-eyebrow {{
            display: inline-flex;
            align-items: center;
            gap: {SPACE_2};
            background: {PRIMARY}12;
            color: {PRIMARY};
            border: 1px solid {PRIMARY}2E;
            border-radius: 999px;
            padding: {SPACE_1} {SPACE_3};
            font-size: {FONT_SIZE_XS};
            font-weight: {FONT_WEIGHT_SEMIBOLD};
            margin-bottom: {SPACE_4};
        }}

        .lp-hero-title {{
            color: {NAVY};
            font-size: {FONT_SIZE_HERO};
            font-weight: {FONT_WEIGHT_BOLD};
            line-height: 1.08;
            letter-spacing: -0.035em;
            margin: 0 0 {SPACE_4} 0;
            max-width: 580px;
        }}

        .lp-hero-sub {{
            color: {TEXT};
            font-size: 17px;
            line-height: 1.6;
            margin: 0 0 {SPACE_6} 0;
            max-width: 540px;
        }}

        .lp-section-kicker {{
            color: {PRIMARY};
            font-size: {FONT_SIZE_XS};
            font-weight: {FONT_WEIGHT_SEMIBOLD};
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: {SPACE_2};
        }}

        .lp-section-title {{
            color: {NAVY};
            font-size: {FONT_SIZE_2XL};
            font-weight: {FONT_WEIGHT_BOLD};
            letter-spacing: -0.025em;
            line-height: 1.2;
            margin: 0 0 {SPACE_2} 0;
        }}

        .lp-section-sub {{
            color: {MUTED};
            font-size: {FONT_SIZE_BASE};
            line-height: 1.55;
            margin: 0 0 {SPACE_6} 0;
            max-width: 680px;
        }}

        .lp-card {{
            background: {SURFACE};
            border: 1px solid {BORDER};
            border-radius: {RADIUS_LG};
            padding: {SPACE_5};
            box-shadow: {SHADOW_CARD};
            height: 100%;
            transition: border-color 0.15s ease, box-shadow 0.15s ease;
        }}

        .lp-card:hover {{
            border-color: {PRIMARY}55;
            box-shadow: {SHADOW_HOVER};
        }}

        .lp-step-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: {SPACE_3};
        }}

        .lp-icon-box {{
            width: 34px;
            height: 34px;
            border-radius: {RADIUS_MD};
            background: {PRIMARY}12;
            color: {PRIMARY};
            display: inline-flex;
            align-items: center;
            justify-content: center;
        }}

        .lp-step-num {{
            font-size: {FONT_SIZE_XS};
            font-weight: {FONT_WEIGHT_SEMIBOLD};
            color: {MUTED};
            background: {BACKGROUND};
            border: 1px solid {BORDER};
            border-radius: 999px;
            padding: 2px {SPACE_2};
        }}

        .lp-card-title {{
            color: {NAVY};
            font-size: 15px;
            font-weight: {FONT_WEIGHT_SEMIBOLD};
            margin: 0 0 {SPACE_1} 0;
        }}

        .lp-card-desc {{
            color: {MUTED};
            font-size: {FONT_SIZE_SM};
            line-height: 1.5;
            margin: 0;
        }}

        .lp-preview-frame {{
            background: {SURFACE};
            border: 1px solid {BORDER};
            border-radius: {RADIUS_XL};
            box-shadow: {SHADOW_HOVER};
            overflow: hidden;
        }}

        .lp-preview-bar {{
            background: {BACKGROUND};
            border-bottom: 1px solid {BORDER};
            padding: {SPACE_3} {SPACE_5};
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: {SPACE_2};
        }}

        .lp-preview-body {{
            padding: {SPACE_5};
        }}

        .lp-kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: {SPACE_3};
            margin-bottom: {SPACE_5};
        }}

        .lp-kpi-box {{
            background: {BACKGROUND};
            border: 1px solid {BORDER};
            border-radius: {RADIUS_MD};
            padding: {SPACE_3} {SPACE_4};
        }}

        .lp-kpi-label {{
            color: {MUTED};
            font-size: {FONT_SIZE_XS};
            font-weight: {FONT_WEIGHT_MEDIUM};
            margin-bottom: {SPACE_1};
        }}

        .lp-kpi-val {{
            color: {NAVY};
            font-size: 20px;
            font-weight: {FONT_WEIGHT_BOLD};
        }}

        .lp-preview-cols {{
            display: grid;
            grid-template-columns: 1.15fr 1fr;
            gap: {SPACE_4};
        }}

        .lp-subpanel {{
            background: {BACKGROUND};
            border: 1px solid {BORDER};
            border-radius: {RADIUS_MD};
            padding: {SPACE_4};
        }}

        .lp-cta-box {{
            background: {NAVY};
            border-radius: {RADIUS_XL};
            padding: {SPACE_10} {SPACE_8};
            color: {SURFACE};
            margin-top: {SPACE_4};
        }}

        @media (max-width: 900px) {{
            .lp-hero-title {{ font-size: 36px; }}
            .lp-kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
            .lp-preview-cols {{ grid-template-columns: 1fr; }}
        }}

        @media (max-width: 600px) {{
            .lp-hero-title {{ font-size: 30px; }}
            .lp-section-title {{ font-size: 24px; }}
            .lp-kpi-grid {{ grid-template-columns: 1fr; }}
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
