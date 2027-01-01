"""Standardised, reusable LaunchPath UI components using centralised theme tokens."""

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import theme


# ---- Feedback & Status Components ----
def StatusBadge(label: str, color: str) -> str:
    """Return HTML pill markup styled exclusively from design tokens."""
    return (
        f'<span style="background-color:{color}16;color:{color};border:1px solid {color}40;'
        f'padding:2px {theme.SPACE_2};border-radius:999px;font-size:{theme.FONT_SIZE_XS};'
        f'font-weight:{theme.FONT_WEIGHT_SEMIBOLD};margin-right:{theme.SPACE_2};'
        f'display:inline-block;">{label}</span>'
    )


def EmptyState(title: str, description: str) -> None:
    """Clean, consistent empty state box when no user data exists yet."""
    st.markdown(
        f'<div style="background:{theme.SURFACE};border:1px dashed {theme.BORDER};'
        f'border-radius:{theme.RADIUS_MD};padding:{theme.SPACE_5};text-align:left;">'
        f'<div style="color:{theme.NAVY};font-weight:{theme.FONT_WEIGHT_SEMIBOLD};'
        f'font-size:{theme.FONT_SIZE_SM};margin-bottom:{theme.SPACE_1};">{title}</div>'
        f'<div style="color:{theme.MUTED};font-size:{theme.FONT_SIZE_SM};">{description}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def SuccessAlert(message: str) -> None:
    st.success(message)


def WarningAlert(message: str) -> None:
    st.warning(message)


def ErrorAlert(message: str) -> None:
    st.error(message)


def ProgressIndicator(value_pct: float, label: str | None = None) -> None:
    if label:
        st.caption(label)
    st.progress(min(max(float(value_pct) / 100.0, 0.0), 1.0))


# ---- Layout & Navigation Components ----
def TopNavigation() -> None:
    """Consistent top bar for unauthenticated landing and auth screens."""
    col_brand, _, col_login, col_register = st.columns([3.2, 3.0, 1.2, 1.5])
    with col_brand:
        st.markdown(
            f"<div style='font-size:{theme.FONT_SIZE_LG};font-weight:{theme.FONT_WEIGHT_BOLD};"
            f"color:{theme.NAVY};padding-top:{theme.SPACE_1};'>"
            f"LaunchPath <span style='font-weight:{theme.FONT_WEIGHT_NORMAL};color:{theme.MUTED};"
            f"font-size:{theme.FONT_SIZE_SM};'>· From Idea to First Customers</span></div>",
            unsafe_allow_html=True,
        )
    with col_login:
        if st.button("Sign In", use_container_width=True, key="top_nav_login"):
            st.session_state["auth_view"] = "login"
            st.rerun()
    with col_register:
        if st.button("Create Account", type="primary", use_container_width=True, key="top_nav_register"):
            st.session_state["auth_view"] = "register"
            st.rerun()
    st.divider()


def PageHeader(title: str, subtitle: str | None = None) -> None:
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def ModuleHeader(stage_label: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"<div style='color:{theme.PRIMARY};font-size:{theme.FONT_SIZE_XS};"
        f"font-weight:{theme.FONT_WEIGHT_SEMIBOLD};text-transform:uppercase;"
        f"letter-spacing:0.06em;margin-bottom:{theme.SPACE_1};'>{stage_label}</div>",
        unsafe_allow_html=True,
    )
    st.title(title)
    st.caption(subtitle)


def AppFooter() -> None:
    st.divider()
    st.markdown(
        f"<div style='color:{theme.MUTED};font-size:{theme.FONT_SIZE_XS};text-align:center;"
        f"padding:{theme.SPACE_2} 0;'>LaunchPath — Structured Venture-Building Workspace for Student Founders</div>",
        unsafe_allow_html=True,
    )


# ---- Homepage Components ----
def HeroSection() -> None:
    st.markdown(
        f"<div style='font-size:{theme.FONT_SIZE_HERO};font-weight:{theme.FONT_WEIGHT_BOLD};"
        f"color:{theme.NAVY};line-height:1.12;letter-spacing:-0.03em;margin-bottom:{theme.SPACE_4};'>"
        f"Move from an early idea to your first customers.</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<p style='font-size:{theme.FONT_SIZE_BASE};color:{theme.TEXT};margin-bottom:{theme.SPACE_6};'>"
        "LaunchPath is a structured workspace for student founders and early-stage teams. "
        "Organise customer interviews, market research, business model assumptions, MVP priorities, "
        "acquisition experiments, and basic unit economics in one place—while keeping verified "
        "evidence clearly separated from assumptions.</p>",
        unsafe_allow_html=True,
    )
    cta1, cta2, _ = st.columns([1.2, 1.2, 1.0])
    with cta1:
        if st.button("Start a Workspace", type="primary", use_container_width=True, key="hero_primary_cta"):
            st.session_state["auth_view"] = "register"
            st.rerun()
    with cta2:
        if st.button("Sign In", use_container_width=True, key="hero_secondary_cta"):
            st.session_state["auth_view"] = "login"
            st.rerun()


def WorkflowStageCard(title: str, description: str) -> None:
    with st.container(border=True):
        st.markdown(f"#### {title}")
        st.write(description)


def WorkflowOverview() -> None:
    with st.container(border=True):
        st.markdown("#### Guided 7-Stage Workflow")
        st.markdown(
            """
            1. **Customer Discovery** — Problem statement, personas, pain points, and interview notes.
            2. **Market Research** — Industry analysis, competitors, and bottom-up TAM / SAM / SOM.
            3. **Business Model Canvas** — All 9 building blocks tagged by evidence status.
            4. **MVP Planner** — Feature backlog with an Impact-vs-Effort prioritisation matrix.
            5. **Go-To-Market & Experiments** — Acquisition channels and a 6-stage funnel tracker.
            6. **Unit Economics** — Editable CAC, LTV, burn, runway, and 3-scenario projections.
            7. **Incubation & Venture Brief** — 30/60/90 milestones, blockers, mentor notes, and export.
            """
        )


# ---- Dashboard Components ----
def WelcomeHeader(venture: dict[str, Any], overall_progress_pct: float) -> None:
    header_left, header_right = st.columns([3, 1])
    with header_left:
        st.title(venture["name"])
        meta_bits = []
        if venture.get("industry"):
            meta_bits.append(f"**Industry:** {venture['industry']}")
        meta_bits.append(f"**Stage:** {venture['stage'].replace('_', ' ').title()}")
        st.caption(" · ".join(meta_bits))
        st.markdown(f"*{venture['one_liner']}*")
        if venture.get("business_idea"):
            st.write(venture["business_idea"])
    with header_right:
        MetricCard("Startup Progress", f"{overall_progress_pct}%")
        ProgressIndicator(overall_progress_pct)


def MetricCard(label: str, value: Any) -> None:
    st.metric(label=label, value=value)


def KPIGrid(items: list[tuple[str, Any]]) -> None:
    cols = st.columns(len(items))
    for col, (label, val) in zip(cols, items):
        with col:
            MetricCard(label, val)


def PendingTasksPanel(activities: list[str]) -> None:
    if not activities:
        SuccessAlert("Core discovery checklist complete. Ready for Market and MVP stages.")
    else:
        for item in activities:
            st.markdown(f"- [ ] {item}")


def MilestoneCard(milestone: dict[str, Any]) -> None:
    horizon = milestone["horizon"].replace("_", "-")
    status_label = milestone["status"].replace("_", " ").title()
    st.markdown(f"- **[{horizon}]** {milestone['title']} (`{status_label}`)")


# ---- Data Visualisation Components ----
def DataTable(rows: list[dict[str, Any]]) -> None:
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def AnalyticsChart(fig: go.Figure, height: int = 240) -> None:
    layout = dict(theme.PLOTLY_LAYOUT_DEFAULTS)
    layout["height"] = height
    fig.update_layout(**layout)
    st.plotly_chart(fig, use_container_width=True)


def FunnelChart(stages: list[str], values: list[float | int], height: int = 240) -> None:
    fig = go.Figure(
        go.Funnel(
            y=stages,
            x=values,
            textinfo="value",
            marker={"color": [theme.PRIMARY, theme.INFO, theme.SUCCESS, theme.WARNING, theme.NAVY, theme.MUTED][: len(stages)]},
        )
    )
    AnalyticsChart(fig, height=height)
