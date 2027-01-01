"""Restrained evidence provenance badges, readiness dots, and synthetic demo banners."""

import streamlit as st

EVIDENCE_STYLES: dict[str, tuple[str, str]] = {
    "customer_interview": ("Customer Interview", "#15803D"),
    "experiment_result": ("Experiment Result", "#0F766E"),
    "external_research": ("External Research", "#1D4ED8"),
    "founder_assumption": ("Founder Assumption", "#B45309"),
    "synthetic_sample": ("Synthetic Sample", "#475569"),
    "ai_suggestion": ("AI Suggestion", "#6D28D9"),
}

EVIDENCE_STATUS_STYLES: dict[str, tuple[str, str]] = {
    "verified": ("Verified", "#15803D"),
    "partially_validated": ("Partially Validated", "#1D4ED8"),
    "assumption": ("Assumption", "#B45309"),
    "unverified": ("Unverified", "#64748B"),
}

STATUS_COLORS: dict[str, str] = {
    "green": "#16A34A",
    "amber": "#D97706",
    "red": "#CBD5E1",
}

STATUS_PREFIX: dict[str, str] = {
    "green": "●",
    "amber": "◐",
    "red": "○",
}


def status_dot(status: str) -> str:
    return STATUS_PREFIX.get(status, "○")


def status_dot_html(status: str) -> str:
    color = STATUS_COLORS.get(status, "#CBD5E1")
    return (
        f'<span style="display:inline-block;width:9px;height:9px;border-radius:50%;'
        f'background-color:{color};margin-right:8px;vertical-align:middle;"></span>'
    )


def badge_html(label: str, color: str) -> str:
    return (
        f'<span style="background-color:{color}14;color:{color};border:1px solid {color}40;'
        f'padding:2px 9px;border-radius:999px;font-size:0.74rem;font-weight:600;'
        f'letter-spacing:0.01em;margin-right:6px;display:inline-block;">{label}</span>'
    )


def render_evidence_badge(source: str, evidence_status: str | None = None) -> None:
    parts: list[str] = []
    if evidence_status:
        s_label, s_color = EVIDENCE_STATUS_STYLES.get(evidence_status, (evidence_status, "#64748B"))
        parts.append(badge_html(s_label, s_color))
    src_label, src_color = EVIDENCE_STYLES.get(source, (source, "#64748B"))
    parts.append(badge_html(src_label, src_color))
    st.markdown("".join(parts), unsafe_allow_html=True)


def render_synthetic_demo_banner(venture: dict) -> None:
    """Display a clear notice whenever the active venture contains synthetic demo data."""
    if venture.get("is_synthetic_demo"):
        st.warning(
            "**Sample Workspace (`synthetic_sample`):** Every interview, market estimate, "
            "experiment, and financial assumption shown here is synthetic demo data for exploration. "
            "It does not represent real customer validation."
        )
