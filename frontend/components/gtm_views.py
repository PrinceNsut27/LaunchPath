"""Stage 5: Go-To-Market Planner & 6-Stage Funnel Acquisition Experiments Streamlit views."""

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from api_client import APIClientError
from components.badges import render_evidence_badge, render_synthetic_demo_banner
from components.common import AnalyticsChart
from state import get_client
import theme

EXP_TYPES = ["landing_page", "cold_outreach", "campus_event", "social_content", "concierge", "waitlist", "paid_ads"]
EXP_STATUSES = ["planned", "running", "completed", "cancelled"]
EXP_OUTCOMES = ["pending", "validated", "inconclusive", "invalidated"]
EVIDENCE_STATUS_OPTIONS = ["verified", "partially_validated", "assumption", "unverified"]


def _fmt(val: str) -> str:
    return val.replace("_", " ").title()


def _parse_csv(raw: str) -> list[str]:
    return [x.strip() for x in raw.split(",") if x.strip()]


def render_gtm_module(venture: dict[str, Any]) -> None:
    """Full Stage 5 Go-To-Market Planner and Acquisition Experiments workspace."""
    render_synthetic_demo_banner(venture)
    venture_id = venture["id"]
    client = get_client()

    st.title("Stage 5: Go-To-Market Planner & Customer Acquisition Experiments")
    st.caption(
        "Structure your go-to-market strategy and run measurable first-customer experiments "
        "tracked across Awareness → Interest → Leads → Qualified Leads → Conversion → Retention."
    )

    tab_plan, tab_exp, tab_funnel = st.tabs(
        ["Go-To-Market Strategy", "Acquisition Experiments", "Funnel & Channel Performance"]
    )

    with tab_plan:
        _render_gtm_plan_tab(client, venture_id)
    with tab_exp:
        _render_experiments_tab(client, venture_id, venture.get("is_synthetic_demo", False))
    with tab_funnel:
        _render_funnel_analytics_tab(client, venture_id)


def _render_gtm_plan_tab(client, venture_id: str) -> None:
    plan = client.get_gtm_plan(venture_id)
    if plan:
        render_evidence_badge(plan["evidence_source"], plan["evidence_status"])
    else:
        st.info("Define your initial beachhead segment, positioning, pricing approach, channels, and onboarding.")

    with st.form("gtm_plan_form"):
        c1, c2 = st.columns(2)
        with c1:
            beachhead = st.text_input(
                "Target customer segment (beachhead)",
                value=(plan or {}).get("beachhead_segment", ""),
                placeholder="e.g., Robotics capstone teams at 3 local universities",
            )
            channels_raw = st.text_input(
                "Acquisition channels (comma-separated)",
                value=", ".join((plan or {}).get("primary_channels") or []),
                placeholder="e.g., Campus Discord, Engineering Club Demos, LinkedIn DMs",
            )
            cta = st.text_input(
                "Primary call to action",
                value=(plan or {}).get("call_to_action") or "",
                placeholder="e.g., Book a 15-minute lab pilot setup",
            )
        with c2:
            ev_status = st.selectbox(
                "Evidence status",
                options=EVIDENCE_STATUS_OPTIONS,
                index=EVIDENCE_STATUS_OPTIONS.index((plan or {}).get("evidence_status", "assumption")),
                format_func=_fmt,
            )
            pricing = st.text_area(
                "Pricing approach",
                value=(plan or {}).get("pricing_approach") or "",
                placeholder="e.g., Free for first 3 student clubs; $15/mo department pilot tier",
                height=95,
            )

        value_prop = st.text_area(
            "Value proposition",
            value=(plan or {}).get("core_value_message", ""),
            height=80,
        )
        positioning = st.text_area(
            "Positioning statement",
            value=(plan or {}).get("positioning_statement") or "",
            height=75,
        )
        col_m, col_s = st.columns(2)
        with col_m:
            marketing = st.text_area(
                "Marketing strategy",
                value=(plan or {}).get("marketing_strategy") or "",
                height=85,
            )
        with col_s:
            sales = st.text_area(
                "Sales strategy",
                value=(plan or {}).get("sales_strategy") or "",
                height=85,
            )
        onboarding = st.text_area(
            "Customer onboarding plan",
            value=(plan or {}).get("customer_onboarding") or "",
            height=75,
        )
        saved = st.form_submit_button("Save Go-To-Market Plan", type="primary")

    if saved:
        if len(beachhead.strip()) < 3 or len(value_prop.strip()) < 10:
            st.error("Target customer segment and value proposition (10+ chars) are required.")
            return
        try:
            client.upsert_gtm_plan(
                venture_id,
                {
                    "beachhead_segment": beachhead.strip(),
                    "core_value_message": value_prop.strip(),
                    "positioning_statement": positioning.strip() or None,
                    "pricing_approach": pricing.strip() or None,
                    "primary_channels": _parse_csv(channels_raw),
                    "marketing_strategy": marketing.strip() or None,
                    "sales_strategy": sales.strip() or None,
                    "customer_onboarding": onboarding.strip() or None,
                    "call_to_action": cta.strip() or None,
                    "evidence_status": ev_status,
                    "evidence_source": "founder_assumption",
                },
            )
            st.success("Go-to-market plan saved.")
            st.rerun()
        except APIClientError as exc:
            st.error(exc.message)


def _render_experiments_tab(client, venture_id: str, is_demo: bool) -> None:
    experiments = client.list_gtm_experiments(venture_id)

    with st.expander("+ Create Customer Acquisition Experiment", expanded=(len(experiments) == 0)):
        with st.form("create_gtm_exp_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                title = st.text_input("Experiment title", placeholder="e.g., Campus Discord Waitlist Test")
                exp_type = st.selectbox("Experiment type", options=EXP_TYPES, format_func=_fmt)
            with c2:
                channel = st.text_input("Acquisition channel", placeholder="e.g., Campus Discord")
                audience = st.text_input("Target audience", placeholder="e.g., Undergrad CS students")
            with c3:
                budget = st.number_input("Budget (USD)", min_value=0.0, value=0.0, step=10.0)
                status = st.selectbox("Status", options=EXP_STATUSES, format_func=_fmt)

            objective = st.text_area("Experiment objective / hypothesis", height=75)
            expected = st.text_input("Expected outcome / success criteria", placeholder="e.g., >= 15 waitlist signups in 7 days")
            submitted = st.form_submit_button("Create Experiment", type="primary")

        if submitted:
            if len(title.strip()) < 3 or len(channel.strip()) < 2 or len(objective.strip()) < 5 or len(expected.strip()) < 3:
                st.error("Title, channel, objective, and expected outcome are required.")
            else:
                try:
                    client.create_gtm_experiment(
                        venture_id,
                        {
                            "title": title.strip(),
                            "experiment_type": exp_type,
                            "channel": channel.strip(),
                            "target_audience": audience.strip() or None,
                            "hypothesis_text": objective.strip(),
                            "success_criteria": expected.strip(),
                            "budget_usd": budget,
                            "status": status,
                            "evidence_status": "unverified",
                            "evidence_source": "synthetic_sample" if is_demo else "founder_assumption",
                        },
                    )
                    st.success("Experiment created.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    if not experiments:
        st.caption("No acquisition experiments planned or logged yet.")
        return

    for exp in experiments:
        with st.container(border=True):
            top_l, top_r = st.columns([4.2, 1])
            with top_l:
                st.markdown(
                    f"#### {exp['title']} · `{exp['channel']}` · **{_fmt(exp['status'])}** "
                    f"(Budget: ${float(exp['budget_usd']):,.2f})"
                )
                render_evidence_badge(exp["evidence_source"], exp["evidence_status"])
                st.markdown(f"**Objective:** {exp['hypothesis_text']}")
                st.markdown(f"**Expected Outcome:** {exp['success_criteria']}")
                if exp.get("actual_outcome"):
                    st.markdown(f"**Actual Outcome:** {exp['actual_outcome']}")
                if exp.get("qualitative_notes"):
                    st.caption(f"Learnings & Next Steps: {exp['qualitative_notes']}")

                # Show funnel metrics if recorded
                if exp["visits_or_reached"] is not None or exp["signups_or_leads"] is not None:
                    f1, f2, f3, f4, f5, f6 = st.columns(6)
                    f1.metric("Awareness", exp["visits_or_reached"] or 0)
                    f2.metric("Interest", exp["engagements_or_replies"] or 0)
                    f3.metric("Leads", exp["signups_or_leads"] or 0)
                    f4.metric("Qualified", exp["qualified_leads_count"] or 0)
                    f5.metric("Converted", exp["conversions"] or 0)
                    f6.metric("Retained", exp["retention_count"] or 0)
                else:
                    st.caption("_No actual funnel metrics recorded yet._")
            with top_r:
                if st.button("Delete", key=f"del_exp_{exp['id']}", use_container_width=True):
                    client.delete_gtm_experiment(venture_id, exp["id"])
                    st.rerun()

            with st.expander("Log Actual Results, Funnel Metrics & Learnings", expanded=False):
                with st.form(f"log_exp_{exp['id']}"):
                    s1, s2, s3 = st.columns(3)
                    with s1:
                        new_status = st.selectbox(
                            "Status",
                            options=EXP_STATUSES,
                            index=EXP_STATUSES.index(exp["status"]),
                            format_func=_fmt,
                        )
                    with s2:
                        new_outcome = st.selectbox(
                            "Outcome",
                            options=EXP_OUTCOMES,
                            index=EXP_OUTCOMES.index(exp["outcome"]),
                            format_func=_fmt,
                        )
                    with s3:
                        new_ev = st.selectbox(
                            "Evidence status",
                            options=EVIDENCE_STATUS_OPTIONS,
                            index=EVIDENCE_STATUS_OPTIONS.index(exp["evidence_status"]),
                            format_func=_fmt,
                        )

                    m1, m2, m3 = st.columns(3)
                    with m1:
                        awareness = st.number_input("1. Awareness", min_value=0, value=int(exp["visits_or_reached"] or 0))
                        interest = st.number_input("2. Interest", min_value=0, value=int(exp["engagements_or_replies"] or 0))
                    with m2:
                        leads = st.number_input("3. Leads", min_value=0, value=int(exp["signups_or_leads"] or 0))
                        qualified = st.number_input("4. Qualified Leads", min_value=0, value=int(exp["qualified_leads_count"] or 0))
                    with m3:
                        conversions = st.number_input("5. Conversions", min_value=0, value=int(exp["conversions"] or 0))
                        retention = st.number_input("6. Retention", min_value=0, value=int(exp["retention_count"] or 0))

                    actual_out = st.text_area("Actual outcome observed", value=exp.get("actual_outcome") or "", height=65)
                    learnings = st.text_area("Learnings & next steps", value=exp.get("qualitative_notes") or "", height=65)
                    saved_res = st.form_submit_button("Save Observed Results", type="primary")

                if saved_res:
                    try:
                        client.update_gtm_experiment(
                            venture_id,
                            exp["id"],
                            {
                                "status": new_status,
                                "outcome": new_outcome,
                                "evidence_status": new_ev,
                                "evidence_source": "synthetic_sample" if is_demo else "experiment_result",
                                "visits_or_reached": int(awareness),
                                "engagements_or_replies": int(interest),
                                "signups_or_leads": int(leads),
                                "qualified_leads_count": int(qualified),
                                "conversions": int(conversions),
                                "retention_count": int(retention),
                                "actual_outcome": actual_out.strip() or None,
                                "qualitative_notes": learnings.strip() or None,
                            },
                        )
                        st.success("Experiment results saved.")
                        st.rerun()
                    except APIClientError as exc:
                        st.error(exc.message)


def _render_funnel_analytics_tab(client, venture_id: str) -> None:
    analytics = client.get_gtm_analytics(venture_id)
    if not analytics["has_measured_results"]:
        st.info(
            "No actual experiment results logged yet. Run an acquisition experiment and record "
            "observed funnel numbers to view live conversion rates and channel performance."
        )
        return

    if analytics["is_synthetic_demo"]:
        st.warning("Showing simulated demonstration funnel metrics (`synthetic_sample`).", icon="⚠️")

    ft = analytics["funnel_totals"]
    c_left, c_right = st.columns(2)
    with c_left:
        st.subheader("6-Stage Acquisition Funnel")
        fig_funnel = go.Figure(
            go.Funnel(
                y=["Awareness", "Interest", "Leads", "Qualified Leads", "Conversion", "Retention"],
                x=[
                    ft["awareness"],
                    ft["interest"],
                    ft["leads"],
                    ft["qualified_leads"],
                    ft["conversion"],
                    ft["retention"],
                ],
                textinfo="value+percent initial",
            )
        )
        fig_funnel.update_layout(height=360, margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_funnel, use_container_width=True)

    with c_right:
        st.subheader("Channel Performance")
        ch_rows = analytics["channel_performance"]
        ch_df = pd.DataFrame(
            [
                {
                    "Channel": c["channel"],
                    "Experiments": c["experiments_count"],
                    "Budget ($)": c["total_budget_usd"],
                    "Leads": c["leads"],
                    "Conversions": c["conversions"],
                    "Conv %": c["lead_to_conversion_pct"] if c["lead_to_conversion_pct"] is not None else "—",
                    "CPL ($)": c["cost_per_lead_usd"] if c["cost_per_lead_usd"] is not None else "—",
                }
                for c in ch_rows
            ]
        )
        st.dataframe(ch_df, use_container_width=True, hide_index=True)

        fig_ch = go.Figure(
            data=[
                go.Bar(name="Leads", x=[c["channel"] for c in ch_rows], y=[c["leads"] for c in ch_rows], marker_color=theme.PRIMARY),
                go.Bar(name="Conversions", x=[c["channel"] for c in ch_rows], y=[c["conversions"] for c in ch_rows], marker_color=theme.SUCCESS),
            ]
        )
        fig_ch.update_layout(barmode="group")
        AnalyticsChart(fig_ch, height=240)
