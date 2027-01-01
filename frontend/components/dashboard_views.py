"""Authenticated Founder Dashboard, Venture Entry Point, and Stage Placeholders."""

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from api_client import APIClientError
from components.badges import (
    render_evidence_badge,
    render_synthetic_demo_banner,
    status_dot_html,
)
from state import get_client

STAGE_METADATA: dict[str, tuple[str, str]] = {
    "market": (
        "Stage 2: Market & Competitive Landscape",
        "What are customers using today, and how large is the realistic addressable market?",
    ),
    "canvas": (
        "Stage 3: Business Model Canvas",
        "How does the venture create, deliver, and capture value?",
    ),
    "mvp": (
        "Stage 4: MVP Scope & Feature Prioritization",
        "What is the simplest testable version of the product tied to customer pains?",
    ),
    "gtm": (
        "Stage 5: Go-To-Market & First-Customer Experiments",
        "How will you reach and test demand with your first real customers?",
    ),
    "financials": (
        "Stage 6: Business Health & Unit Economics",
        "Do pricing, acquisition costs, margins, and cash runway make sense?",
    ),
    "incubation": (
        "Stage 7: Incubation Progress, Mentor Review & Venture Brief",
        "What should you work on over the next 30/60/90 days, and what evidence supports your brief?",
    ),
}


def render_workspace_entry_point() -> None:
    """First-run launcher when a founder has no ventures yet."""
    st.title("Welcome to Your LaunchPath Workspace")
    st.markdown(
        "Start by creating a workspace for your real startup idea, or explore a clearly labeled "
        "**Synthetic Sample Venture** to see how LaunchPath organizes evidence."
    )

    col_real, col_demo = st.columns([1.4, 1])
    with col_real:
        with st.container(border=True):
            st.subheader("Start Your Real Venture")
            _render_new_venture_form(form_key="onboarding_new_venture")

    with col_demo:
        with st.container(border=True):
            st.subheader("Explore Sample Venture")
            st.markdown(
                "Create a pre-filled sandbox workspace (`CampusSplit`) where every record is "
                "explicitly tagged `synthetic_sample` so you can preview the workflow safely."
            )
            if st.button("Launch Synthetic Demo Venture", use_container_width=True):
                try:
                    demo = get_client().create_demo_venture()
                    st.session_state["active_venture_id"] = demo["id"]
                    st.session_state["active_nav"] = "overview"
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)


def _render_new_venture_form(form_key: str) -> None:
    with st.form(form_key):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Startup name", placeholder="e.g., StudySync")
            industry = st.text_input("Industry", placeholder="e.g., EdTech, FinTech, HealthTech")
        with c2:
            stage = st.selectbox(
                "Current startup stage",
                options=["idea", "discovery", "validation", "mvp", "early_traction"],
                format_func=lambda s: s.replace("_", " ").title(),
            )
            target_segment = st.text_input(
                "Initial target audience (optional)",
                placeholder="e.g., Final-year CS undergraduates",
            )
        one_liner = st.text_input(
            "One-sentence summary",
            placeholder="A lightweight tool helping undergrads coordinate group project deadlines.",
        )
        business_idea = st.text_area(
            "Describe the business idea",
            placeholder="Briefly explain what you plan to build and how it helps your target customer.",
            height=80,
        )
        problem_hunch = st.text_area(
            "Problem being solved (tagged as assumption until validated)",
            placeholder="What specific recurring pain do you believe this group faces today?",
            height=85,
        )
        submitted = st.form_submit_button("Create Startup Workspace", type="primary")

    if submitted:
        if len(name.strip()) < 2:
            st.error("Startup name must be at least 2 characters.")
        elif len(one_liner.strip()) < 5:
            st.error("Please provide a short one-sentence summary (at least 5 characters).")
        else:
            try:
                created = get_client().create_venture(
                    name=name.strip(),
                    one_liner=one_liner.strip(),
                    industry=industry.strip() or None,
                    business_idea=business_idea.strip() or None,
                    stage=stage,
                    initial_problem_hunch=problem_hunch.strip() or None,
                    target_segment_hunch=target_segment.strip() or None,
                )
                st.session_state["active_venture_id"] = created["id"]
                st.session_state["active_nav"] = "overview"
                st.rerun()
            except APIClientError as exc:
                st.error(exc.message)


def render_new_venture_page() -> None:
    """Dedicated page to create an additional venture or launch a demo workspace."""
    st.title("Create a New Startup Workspace")
    st.caption("Each startup has its own isolated discovery records, business model, and financial assumptions.")
    col1, col2 = st.columns([1.5, 1])
    with col1:
        _render_new_venture_form(form_key="page_new_venture")
    with col2:
        with st.container(border=True):
            st.markdown("#### Want to explore first?")
            st.write("Launch a clearly labeled `synthetic_sample` demo venture.")
            if st.button("Create Synthetic Demo Venture", use_container_width=True):
                try:
                    demo = get_client().create_demo_venture()
                    st.session_state["active_venture_id"] = demo["id"]
                    st.session_state["active_nav"] = "overview"
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)


def render_founder_dashboard(venture: dict[str, Any]) -> None:
    """Main Founder Overview Dashboard displaying core startup & discovery KPIs."""
    render_synthetic_demo_banner(venture)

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
        summary = venture["summary"]
        st.metric("Startup Progress", f"{summary['overall_progress_pct']}%")
        st.progress(min(max(summary["overall_progress_pct"] / 100.0, 0.0), 1.0))

    summary = venture["summary"]

    # Top KPI Strip matching Phase 3 & Phase 4 Dashboard requirements
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Startups", summary["total_startups"])
    k2.metric("Customer Personas", summary["personas_count"])
    k3.metric("Interviews Completed", f"{summary['interviews_logged']} / 5")
    k4.metric("Competitors Mapped", summary["competitors_mapped"])
    k5.metric("Business Model", f"{summary['canvas_blocks_filled']}/9 ({summary['business_model_completeness_pct']}%)")

    st.info(f"**Next recommended action:** {summary['next_recommended_action']}")

    # Phase 4 Market & Business Model Overview Row
    st.divider()
    m_left, m_mid, m_right = st.columns([1.2, 1.1, 1.1])

    with m_left:
        st.subheader("Competitor Landscape")
        comp_by_type = summary["competitors_by_type"]
        if summary["competitors_mapped"] == 0:
            st.caption("No competitors or alternatives mapped yet. Open Stage 2 (Market) to compare alternatives.")
        else:
            fig_comp = go.Figure(
                data=[
                    go.Bar(
                        x=["Direct", "Indirect", "Workaround"],
                        y=[
                            comp_by_type.get("direct", 0),
                            comp_by_type.get("indirect", 0),
                            comp_by_type.get("workaround", 0),
                        ],
                        marker_color=["#2563EB", "#7C3AED", "#6B7280"],
                    )
                ]
            )
            fig_comp.update_layout(height=210, margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Count")
            st.plotly_chart(fig_comp, use_container_width=True)
            comp_rows = [
                {
                    "Competitor": c["name"],
                    "Type": c["competitor_type"].title(),
                    "Pricing": c.get("pricing_model") or "—",
                }
                for c in summary["competitor_highlights"]
            ]
            st.dataframe(pd.DataFrame(comp_rows), use_container_width=True, hide_index=True)

    with m_mid:
        st.subheader("Market Opportunity")
        mo = summary.get("market_opportunity")
        if mo is None:
            st.caption("No bottom-up TAM / SAM / SOM estimate saved yet. LaunchPath never invents market figures.")
        else:
            render_evidence_badge(mo["evidence_source"], mo["evidence_status"])
            st.metric("TAM (Total)", f"${mo['tam_usd']:,.0f}")
            st.metric("SAM (Serviceable)", f"${mo['sam_usd']:,.0f}")
            st.metric("SOM (Obtainable)", f"${mo['som_usd']:,.0f}")
            fig_funnel = go.Figure(
                go.Funnel(
                    y=["TAM", "SAM", "SOM"],
                    x=[mo["tam_usd"], mo["sam_usd"], mo["som_usd"]],
                    textinfo="value",
                    marker={"color": ["#2563EB", "#0D9488", "#16A34A"]},
                )
            )
            fig_funnel.update_layout(height=210, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig_funnel, use_container_width=True)

    with m_right:
        st.subheader("Key Market Insights")
        insights = summary.get("key_market_insights") or []
        if not insights:
            st.caption("No industry trends or market opportunities documented yet.")
        else:
            for ins in insights:
                st.markdown(f"- {ins}")

        st.subheader("Unvalidated Assumptions")
        unval = summary.get("unvalidated_assumptions") or []
        if not unval:
            st.success("No unvalidated assumptions flagged right now.")
        else:
            st.caption(f"{len(unval)} open assumption(s) requiring evidence:")
            unval_df = pd.DataFrame(
                [
                    {
                        "Area": u["area"],
                        "Assumption": u["statement"],
                        "Status": u["evidence_status"].replace("_", " ").title(),
                    }
                    for u in unval[:6]
                ]
            )
            st.dataframe(unval_df, use_container_width=True, hide_index=True)

    st.divider()

    # Phase 5 MVP & Customer Acquisition Row
    p5_left, p5_mid, p5_right = st.columns([1.1, 1.1, 1.2])

    with p5_left:
        st.subheader("MVP Completion & Priorities")
        st.metric(
            "MVP Completion",
            f"{summary['mvp_completion_pct']}% ({summary['mvp_done_features']}/{summary['mvp_features_count']} done)",
        )
        st.progress(min(max(summary["mvp_completion_pct"] / 100.0, 0.0), 1.0))
        pr = summary["mvp_priorities_breakdown"]
        if summary["mvp_features_count"] == 0:
            st.caption("No MVP features defined yet. Open Stage 4 (MVP Scope) to prioritize features.")
        else:
            fig_prio = go.Figure(
                data=[
                    go.Bar(
                        x=["Must", "Should", "Could", "Won't"],
                        y=[pr.get("must", 0), pr.get("should", 0), pr.get("could", 0), pr.get("wont", 0)],
                        marker_color=["#DC2626", "#D97706", "#2563EB", "#6B7280"],
                    )
                ]
            )
            fig_prio.update_layout(height=200, margin=dict(l=10, r=10, t=10, b=10), yaxis_title="Features")
            st.plotly_chart(fig_prio, use_container_width=True)

    with p5_mid:
        st.subheader("Acquisition Experiments & Funnel")
        exp_status = summary["gtm_experiments_by_status"]
        e1, e2, e3 = st.columns(3)
        e1.metric("Planned", exp_status.get("planned", 0))
        e2.metric("Running", exp_status.get("running", 0))
        e3.metric("Completed", exp_status.get("completed", 0))

        if not summary["gtm_has_measured_results"]:
            st.caption("No actual experiment leads or conversions logged yet.")
        else:
            ft = summary["gtm_funnel_totals"]
            l1, l2, l3 = st.columns(3)
            l1.metric("Leads", ft.get("leads", 0))
            l2.metric("Qualified", ft.get("qualified_leads", 0))
            l3.metric("Conversions", ft.get("conversion", 0))
            if venture.get("is_synthetic_demo"):
                st.caption("Simulated demonstration funnel (`synthetic_sample`).")

    with p5_right:
        st.subheader("Channel Performance")
        ch_perf = summary.get("channel_performance") or []
        if not ch_perf:
            st.caption("No channel performance data yet. Log real experiment results in Stage 5 (GTM).")
        else:
            ch_df = pd.DataFrame(
                [
                    {
                        "Channel": c["channel"],
                        "Leads": c["leads"],
                        "Conversions": c["conversions"],
                        "Conv %": c["lead_to_conversion_pct"] if c["lead_to_conversion_pct"] is not None else "—",
                    }
                    for c in ch_perf
                ]
            )
            st.dataframe(ch_df, use_container_width=True, hide_index=True)

    st.divider()

    # Phase 6 & 7 Overall Health: Financial Health, Upcoming Milestones & Recommendations
    f_left, f_mid, f_right = st.columns([1.2, 1.1, 1.1])

    with f_left:
        st.subheader("Financial Health (Projected)")
        fh = summary.get("financial_health")
        if fh is None:
            st.caption("No financial assumptions saved yet. Open Stage 6 (Unit Economics) to model scenarios.")
        else:
            st.caption("Hypothetical projection based on editable founder assumptions.")
            fc1, fc2 = st.columns(2)
            fc1.metric("LTV : CAC", f"{fh['ltv_cac_ratio']}x" if fh["ltv_cac_ratio"] is not None else "N/A")
            fc2.metric("Gross Margin", f"{fh['gross_margin_pct']}%")
            fc3, fc4 = st.columns(2)
            fc3.metric("Month-1 Net Burn", f"${fh['monthly_net_burn']:,.0f}")
            fc4.metric(
                "Cash Runway",
                f"{fh['cash_runway_months']} mo" if fh["cash_runway_months"] is not None else "12+ mo",
            )

    with f_mid:
        st.subheader("Upcoming Milestones & Blockers")
        st.caption(
            f"Open Blockers: **{summary['open_blockers_count']}** · "
            f"Fundraising Readiness: **{summary['fundraising_readiness_pct']}%**"
        )
        upcoming = summary.get("upcoming_milestones") or []
        if not upcoming:
            st.caption("No upcoming milestones planned yet. Open Stage 7 to plan 30/60/90-day milestones.")
        else:
            for ms in upcoming:
                st.markdown(
                    f"- **[{ms['horizon'].replace('_', '-')}]** {ms['title']} "
                    f"(`{ms['status'].replace('_', ' ').title()}`)"
                )

    with f_right:
        st.subheader("Important Recommendations")
        for rec in summary.get("important_recommendations") or []:
            st.markdown(f"- {rec}")

    st.divider()

    # Main 2-column dashboard body
    left_col, right_col = st.columns([1.25, 1])

    with left_col:
        st.subheader("Key Pain Points")
        if not summary["key_pain_points"]:
            st.caption("No customer pain points documented yet. Open Stage 1 (Discovery) to document pains.")
        else:
            for pp in summary["key_pain_points"]:
                with st.container(border=True):
                    st.markdown(
                        f"**{pp['title']}** — Severity **{pp['severity_score']}/5** · "
                        f"Mentions: **{pp['mentions_count']}**"
                    )
                    render_evidence_badge("founder_assumption", pp["evidence_status"])

        st.subheader("Pending Discovery Activities")
        if not summary["pending_discovery_activities"]:
            st.success("Core discovery checklist complete! Ready for Market & MVP stages.")
        else:
            for item in summary["pending_discovery_activities"]:
                st.markdown(f"- [ ] {item}")

        st.subheader("7-Stage Venture Readiness")
        for stage_item in summary["stage_readiness"]:
            with st.container(border=True):
                c_title, c_btn = st.columns([3.5, 1])
                with c_title:
                    st.markdown(
                        f"{status_dot_html(stage_item['status'])}**{stage_item['label']}**  \n"
                        f"<span style='color:#64748B;font-size:0.88rem;'>{stage_item['summary']}</span>",
                        unsafe_allow_html=True,
                    )
                with c_btn:
                    if st.button("Open", key=f"open_{stage_item['stage_key']}", use_container_width=True):
                        st.session_state["active_nav"] = stage_item["stage_key"]
                        st.rerun()

    with right_col:
        st.subheader("Evidence Status Breakdown")
        status_counts = summary["evidence_status_counts"]
        total_findings = sum(status_counts.values())
        if total_findings == 0:
            st.caption(
                "No discovery findings logged yet. Add a problem statement, personas, pain points, "
                "or interviews to track verified vs. assumed evidence."
            )
        else:
            labels = ["Verified", "Partially Validated", "Assumption", "Unverified"]
            values = [
                status_counts.get("verified", 0),
                status_counts.get("partially_validated", 0),
                status_counts.get("assumption", 0),
                status_counts.get("unverified", 0),
            ]
            colors = ["#16A34A", "#2563EB", "#D97706", "#6B7280"]
            fig = go.Figure(
                data=[go.Bar(x=labels, y=values, marker_color=colors)]
            )
            fig.update_layout(
                height=290,
                margin=dict(l=15, r=15, t=20, b=20),
                yaxis_title="Findings",
            )
            st.plotly_chart(fig, use_container_width=True)

        with st.expander("Edit Startup Details", expanded=False):
            with st.form("edit_venture_meta"):
                new_name = st.text_input("Startup Name", value=venture["name"])
                new_industry = st.text_input("Industry", value=venture.get("industry") or "")
                new_pitch = st.text_input("One-liner", value=venture["one_liner"])
                new_idea = st.text_area(
                    "Business Idea", value=venture.get("business_idea") or "", height=80
                )
                stages = ["idea", "discovery", "validation", "mvp", "early_traction"]
                new_stage = st.selectbox(
                    "Stage",
                    options=stages,
                    index=stages.index(venture["stage"]) if venture["stage"] in stages else 0,
                    format_func=lambda s: s.replace("_", " ").title(),
                )
                save_clicked = st.form_submit_button("Save Startup Details", type="primary")
            if save_clicked:
                try:
                    get_client().update_venture(
                        venture["id"],
                        {
                            "name": new_name.strip(),
                            "industry": new_industry.strip() or None,
                            "one_liner": new_pitch.strip(),
                            "business_idea": new_idea.strip() or None,
                            "stage": new_stage,
                        },
                    )
                    st.success("Startup details updated.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

            if st.button("Delete Startup", type="secondary", use_container_width=True):
                try:
                    get_client().delete_venture(venture["id"])
                    st.session_state["active_venture_id"] = None
                    st.session_state["active_nav"] = "overview"
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)


def render_stage_placeholder(stage_key: str, venture: dict[str, Any]) -> None:
    """Clean workspace entry point for Stages 2-7 until subsequent phases are built."""
    render_synthetic_demo_banner(venture)
    title, question = STAGE_METADATA.get(stage_key, ("Workspace Stage", ""))
    st.title(title)
    st.caption(f"**Guiding Question:** {question}")
    st.info(
        "The PostgreSQL schema and workspace foundation for this module are in place. "
        "Interactive forms, analytics, and AI coaching for this stage will be implemented in the next phase.",
        icon="🛠️",
    )
    if st.button("← Return to Venture Overview"):
        st.session_state["active_nav"] = "overview"
        st.rerun()
