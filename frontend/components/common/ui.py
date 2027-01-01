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


# ---- Layout Headers ----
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
