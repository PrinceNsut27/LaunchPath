"""Subtle SaaS styling and typography polish for LaunchPath."""

import streamlit as st


def inject_saas_theme() -> None:
    """Apply restrained, modern SaaS spacing, card borders, and typography."""
    st.markdown(
        """
        <style>
        /* Clean typography and balanced page spacing */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1220px;
        }
        h1, h2, h3 {
            letter-spacing: -0.02em;
            color: #0F172A;
            font-weight: 600;
        }
        p, li {
            color: #334155;
            line-height: 1.55;
        }
        /* Metric card polish */
        div[data-testid="stMetric"] {
            background-color: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 14px 16px;
        }
        div[data-testid="stMetricLabel"] {
            color: #475569;
            font-size: 0.82rem;
            font-weight: 500;
        }
        div[data-testid="stMetricValue"] {
            color: #0F172A;
            font-size: 1.45rem;
            font-weight: 600;
        }
        /* Sidebar refinement */
        section[data-testid="stSidebar"] {
            background-color: #F8FAFC;
            border-right: 1px solid #E2E8F0;
        }
        section[data-testid="stSidebar"] .stButton > button {
            text-align: left;
            justify-content: flex-start;
            border-radius: 8px;
            font-weight: 500;
        }
        /* Tabs */
        button[data-baseweb="tab"] {
            font-weight: 500;
            color: #475569;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #1D4ED8;
        }
        /* Subtle divider */
        hr {
            border-color: #E2E8F0;
            margin: 1.25rem 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
