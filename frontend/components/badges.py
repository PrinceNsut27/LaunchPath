"""Evidence provenance badges, readiness dots, and synthetic demo banners using theme.py tokens."""

import streamlit as st

from components.common.ui import StatusBadge
import theme

EVIDENCE_STYLES: dict[str, tuple[str, str]] = {
    "customer_interview": ("Customer Interview", theme.SUCCESS),
    "experiment_result": ("Experiment Result", theme.INFO),
    "external_research": ("External Research", theme.PRIMARY),
    "founder_assumption": ("Founder Assumption", theme.WARNING),
    "synthetic_sample": ("Synthetic Sample", theme.MUTED),
    "ai_suggestion": ("AI Suggestion", theme.PRIMARY),
}

EVIDENCE_STATUS_STYLES: dict[str, tuple[str, str]] = {
    "verified": ("Verified", theme.SUCCESS),
    "partially_validated": ("Partially Validated", theme.INFO),
    "assumption": ("Assumption", theme.WARNING),
    "unverified": ("Unverified", theme.MUTED),
}

STATUS_COLORS: dict[str, str] = {
    "green": theme.SUCCESS,
    "amber": theme.WARNING,
    "red": theme.BORDER,
}

STATUS_PREFIX: dict[str, str] = {
    "green": "●",
    "amber": "◐",
    "red": "○",
}


def status_dot(status: str) -> str:
    return STATUS_PREFIX.get(status, "○")


def status_dot_html(status: str) -> str:
    color = STATUS_COLORS.get(status, theme.BORDER)
    return (
        f'<span style="display:inline-block;width:9px;height:9px;border-radius:50%;'
        f'background-color:{color};margin-right:{theme.SPACE_2};vertical-align:middle;"></span>'
    )


def render_evidence_badge(source: str, evidence_status: str | None = None) -> None:
    parts: list[str] = []
    if evidence_status:
        s_label, s_color = EVIDENCE_STATUS_STYLES.get(evidence_status, (evidence_status, theme.MUTED))
        parts.append(StatusBadge(s_label, s_color))
    src_label, src_color = EVIDENCE_STYLES.get(source, (source, theme.MUTED))
    parts.append(StatusBadge(src_label, src_color))
    st.markdown("".join(parts), unsafe_allow_html=True)


def render_synthetic_demo_banner(venture: dict) -> None:
    """Display a clear notice whenever the active venture contains synthetic demo data."""
    if venture.get("is_synthetic_demo"):
        st.warning(
            "**Sample Workspace (`synthetic_sample`):** Every interview, market estimate, "
            "experiment, and financial assumption shown here is synthetic demo data for exploration. "
            "It does not represent real customer validation."
        )
