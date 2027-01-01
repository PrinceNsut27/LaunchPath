"""Stage 2: Market Research & Competitive Landscape Streamlit views."""

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from api_client import APIClientError
from components.badges import render_evidence_badge, render_synthetic_demo_banner
from state import get_client

EVIDENCE_STATUS_OPTIONS = ["verified", "partially_validated", "assumption", "unverified"]
EVIDENCE_SOURCE_OPTIONS = [
    "external_research",
    "customer_interview",
    "experiment_result",
    "founder_assumption",
]
COMPETITOR_TYPE_OPTIONS = ["direct", "indirect", "workaround"]


def _fmt(val: str) -> str:
    return val.replace("_", " ").title()


def _parse_lines(raw: str) -> list[str]:
    return [line.strip() for line in raw.splitlines() if line.strip()]


def render_market_module(venture: dict[str, Any]) -> None:
    """Full Stage 2 Market Research workspace."""
    render_synthetic_demo_banner(venture)
    venture_id = venture["id"]
    client = get_client()

    st.title("Stage 2: Market Research & Competitive Landscape")
    st.caption(
        "Analyze your industry, map direct & indirect competitors, evaluate customer segments, "
        "and build an evidence-backed bottom-up TAM / SAM / SOM estimate."
    )

    tab_ind, tab_seg, tab_comp, tab_sizing = st.tabs(
        [
            "Industry Analysis",
            "Customer Segments",
            "Competitors & Comparison",
            "TAM / SAM / SOM Sizing",
        ]
    )

    with tab_ind:
        _render_industry_tab(client, venture_id, venture.get("industry") or "")
    with tab_seg:
        _render_segments_tab(client, venture_id)
    with tab_comp:
        _render_competitors_tab(client, venture_id)
    with tab_sizing:
        _render_sizing_tab(client, venture_id)


def _render_industry_tab(client, venture_id: str, default_industry: str) -> None:
    ind = client.get_industry_analysis(venture_id)
    if ind:
        render_evidence_badge(ind["evidence_source"], ind["evidence_status"])
    else:
        st.info("Document your industry trends, growth drivers, opportunities, and research sources below.")

    with st.form("industry_analysis_form"):
        c1, c2 = st.columns(2)
        with c1:
            industry_name = st.text_input(
                "Industry / Sector",
                value=(ind or {}).get("industry_name") or default_industry,
                placeholder="e.g., EdTech / Campus Operations",
            )
            ev_status = st.selectbox(
                "Evidence status",
                options=EVIDENCE_STATUS_OPTIONS,
                index=EVIDENCE_STATUS_OPTIONS.index((ind or {}).get("evidence_status", "assumption")),
                format_func=_fmt,
            )
        with c2:
            cur_src = (ind or {}).get("evidence_source", "external_research")
            if cur_src not in EVIDENCE_SOURCE_OPTIONS:
                cur_src = "external_research"
            ev_source = st.selectbox(
                "Evidence source",
                options=EVIDENCE_SOURCE_OPTIONS,
                index=EVIDENCE_SOURCE_OPTIONS.index(cur_src),
                format_func=_fmt,
            )
        market_trends = st.text_area(
            "Key industry trends & market dynamics",
            value=(ind or {}).get("market_trends", ""),
            height=95,
        )
        col_g, col_b = st.columns(2)
        with col_g:
            growth_drivers = st.text_area(
                "Growth drivers",
                value=(ind or {}).get("growth_drivers") or "",
                height=80,
            )
        with col_b:
            barriers = st.text_area(
                "Barriers to entry & risks",
                value=(ind or {}).get("barriers_to_entry") or "",
                height=80,
            )
        opportunities_raw = st.text_area(
            "Market opportunities (one per line)",
            value="\n".join((ind or {}).get("market_opportunities") or []),
            height=80,
        )
        sources_raw = st.text_area(
            "Research sources & links (one per line)",
            value="\n".join((ind or {}).get("research_sources") or []),
            height=75,
        )
        assumptions = st.text_area(
            "Explicit market assumptions",
            value=(ind or {}).get("market_assumptions") or "",
            height=75,
        )
        saved = st.form_submit_button("Save Industry Analysis", type="primary")

    if saved:
        if len(industry_name.strip()) < 2 or len(market_trends.strip()) < 10:
            st.error("Industry name and market trends (10+ characters) are required.")
            return
        try:
            client.upsert_industry_analysis(
                venture_id,
                {
                    "industry_name": industry_name.strip(),
                    "market_trends": market_trends.strip(),
                    "growth_drivers": growth_drivers.strip() or None,
                    "barriers_to_entry": barriers.strip() or None,
                    "market_opportunities": _parse_lines(opportunities_raw),
                    "research_sources": _parse_lines(sources_raw),
                    "market_assumptions": assumptions.strip() or None,
                    "evidence_status": ev_status,
                    "evidence_source": ev_source,
                },
            )
            st.success("Industry analysis saved.")
            st.rerun()
        except APIClientError as exc:
            st.error(exc.message)


def _render_segments_tab(client, venture_id: str) -> None:
    segments = client.list_market_segments(venture_id)

    with st.expander("+ Add Customer Segment Analysis", expanded=(len(segments) == 0)):
        with st.form("create_segment_form"):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Segment name", placeholder="e.g., Robotics Capstone Teams")
                est_size = st.text_input("Estimated segment size (with basis)", placeholder="e.g., ~1,200 teams across 50 universities")
                wtp = st.text_input("Willingness to pay", placeholder="e.g., $20/semester or Unvalidated")
            with c2:
                urgency = st.slider("Urgency / Pain Level (1-5)", 1, 5, 3)
                ev_status = st.selectbox(
                    "Evidence status", options=EVIDENCE_STATUS_OPTIONS, index=2, format_func=_fmt
                )
                ev_source = st.selectbox(
                    "Evidence source", options=EVIDENCE_SOURCE_OPTIONS, index=3, format_func=_fmt
                )
            description = st.text_area("Segment characteristics & buying behavior", height=80)
            alternatives = st.text_input("Current alternatives used by this segment")
            sources = st.text_input("Research sources (optional)")
            assumptions = st.text_input("Key assumptions (optional)")
            submitted = st.form_submit_button("Add Customer Segment", type="primary")

        if submitted:
            if len(name.strip()) < 2 or len(description.strip()) < 5:
                st.error("Segment name and description are required.")
            else:
                try:
                    client.create_market_segment(
                        venture_id,
                        {
                            "name": name.strip(),
                            "description": description.strip(),
                            "estimated_size": est_size.strip() or None,
                            "urgency_score": urgency,
                            "willingness_to_pay": wtp.strip() or None,
                            "current_alternatives": alternatives.strip() or None,
                            "research_sources": sources.strip() or None,
                            "market_assumptions": assumptions.strip() or None,
                            "evidence_status": ev_status,
                            "evidence_source": ev_source,
                        },
                    )
                    st.success("Customer segment added.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    if not segments:
        st.caption("No customer segments analyzed yet.")
        return

    for seg in segments:
        with st.container(border=True):
            c1, c2 = st.columns([4.5, 1])
            with c1:
                st.markdown(
                    f"#### {seg['name']} · Urgency **{seg['urgency_score']}/5**"
                )
                render_evidence_badge(seg["evidence_source"], seg["evidence_status"])
                st.write(seg["description"])
                meta = []
                if seg.get("estimated_size"):
                    meta.append(f"**Size:** {seg['estimated_size']}")
                if seg.get("willingness_to_pay"):
                    meta.append(f"**WTP:** {seg['willingness_to_pay']}")
                if seg.get("current_alternatives"):
                    meta.append(f"**Alternatives:** {seg['current_alternatives']}")
                if meta:
                    st.markdown(" · ".join(meta))
                if seg.get("market_assumptions"):
                    st.caption(f"Assumptions: {seg['market_assumptions']}")
            with c2:
                if st.button("Delete", key=f"del_seg_{seg['id']}", use_container_width=True):
                    client.delete_market_segment(venture_id, seg["id"])
                    st.rerun()


def _render_competitors_tab(client, venture_id: str) -> None:
    competitors = client.list_competitors(venture_id)

    with st.expander("+ Add Direct / Indirect Competitor or Workaround", expanded=(len(competitors) == 0)):
        with st.form("create_competitor_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                name = st.text_input("Competitor / Alternative name", placeholder="e.g., Splitwise or Excel")
                c_type = st.selectbox("Type", options=COMPETITOR_TYPE_OPTIONS, format_func=_fmt)
            with c2:
                target_seg = st.text_input("Target segment", placeholder="e.g., General consumers")
                pricing = st.text_input("Pricing model", placeholder="e.g., Freemium / $4.99/mo")
            with c3:
                ev_status = st.selectbox(
                    "Evidence status", options=EVIDENCE_STATUS_OPTIONS, index=1, format_func=_fmt
                )
                ev_source = st.selectbox(
                    "Evidence source", options=EVIDENCE_SOURCE_OPTIONS, index=0, format_func=_fmt
                )
            sc1, sc2 = st.columns(2)
            with sc1:
                strengths = st.text_area("Competitor strengths", height=75)
            with sc2:
                weaknesses = st.text_area("Competitor weaknesses / gaps", height=75)
            diff = st.text_area("How we differentiate", height=70)
            u1, u2 = st.columns(2)
            with u1:
                source_url = st.text_input("Research source URL (optional)", placeholder="https://...")
            with u2:
                source_notes = st.text_input("Research notes (optional)")
            submitted = st.form_submit_button("Add Competitor", type="primary")

        if submitted:
            if len(name.strip()) < 2:
                st.error("Competitor name is required.")
            else:
                try:
                    client.create_competitor(
                        venture_id,
                        {
                            "name": name.strip(),
                            "competitor_type": c_type,
                            "target_segment": target_seg.strip() or None,
                            "pricing_model": pricing.strip() or None,
                            "strengths": strengths.strip() or None,
                            "weaknesses": weaknesses.strip() or None,
                            "differentiation": diff.strip() or None,
                            "source_url": source_url.strip() or None,
                            "source_notes": source_notes.strip() or None,
                            "evidence_status": ev_status,
                            "evidence_source": ev_source,
                        },
                    )
                    st.success("Competitor added.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    if not competitors:
        st.caption("No competitors or workarounds mapped yet. Map at least 3 alternatives including status-quo workarounds.")
        return

    # Competitor Comparison Table
    st.subheader("Competitor Comparison Table")
    comp_df = pd.DataFrame(
        [
            {
                "Name": c["name"],
                "Type": _fmt(c["competitor_type"]),
                "Target Segment": c.get("target_segment") or "—",
                "Pricing": c.get("pricing_model") or "—",
                "Strengths": c.get("strengths") or "—",
                "Weaknesses": c.get("weaknesses") or "—",
                "Evidence": _fmt(c["evidence_status"]),
            }
            for c in competitors
        ]
    )
    st.dataframe(comp_df, use_container_width=True, hide_index=True)

    # Detailed cards with delete option
    st.subheader("Competitor Profiles")
    for c in competitors:
        with st.container(border=True):
            left, right = st.columns([4.5, 1])
            with left:
                st.markdown(f"**{c['name']}** (`{_fmt(c['competitor_type'])}`)")
                render_evidence_badge(c["evidence_source"], c["evidence_status"])
                if c.get("differentiation"):
                    st.markdown(f"**Our Differentiation:** {c['differentiation']}")
                if c.get("source_url"):
                    st.caption(f"Source: {c['source_url']}")
            with right:
                if st.button("Delete", key=f"del_comp_{c['id']}", use_container_width=True):
                    client.delete_competitor(venture_id, c["id"])
                    st.rerun()


def _render_sizing_tab(client, venture_id: str) -> None:
    sizing = client.get_market_sizing(venture_id)
    st.caption(
        "Estimate TAM, SAM, and SOM bottom-up using explicit assumptions and research sources. "
        "LaunchPath never invents market figures."
    )

    left, right = st.columns([1.2, 1])
    with left:
        with st.form("market_sizing_form"):
            pop = st.number_input(
                "Total target population (TAM user/org count)",
                min_value=0,
                step=1000,
                value=int((sizing or {}).get("target_population_count", 0)),
            )
            arpu = st.number_input(
                "Estimated Annual Revenue per Customer (USD)",
                min_value=0.0,
                step=5.0,
                value=float((sizing or {}).get("annual_arpu_usd", 0.0)),
            )
            c1, c2 = st.columns(2)
            with c1:
                sam_pct = st.number_input(
                    "SAM % of TAM (reachable segment)",
                    min_value=0.0,
                    max_value=100.0,
                    step=1.0,
                    value=float((sizing or {}).get("sam_percentage", 20.0)),
                )
            with c2:
                som_pct = st.number_input(
                    "SOM % of SAM (realistic Year 1-2 capture)",
                    min_value=0.0,
                    max_value=100.0,
                    step=0.5,
                    value=float((sizing or {}).get("som_percentage", 2.0)),
                )
            ev1, ev2 = st.columns(2)
            with ev1:
                ev_status = st.selectbox(
                    "Evidence status",
                    options=EVIDENCE_STATUS_OPTIONS,
                    index=EVIDENCE_STATUS_OPTIONS.index((sizing or {}).get("evidence_status", "assumption")),
                    format_func=_fmt,
                )
            with ev2:
                cur_src = (sizing or {}).get("evidence_source", "founder_assumption")
                if cur_src not in EVIDENCE_SOURCE_OPTIONS:
                    cur_src = "founder_assumption"
                ev_source = st.selectbox(
                    "Evidence source",
                    options=EVIDENCE_SOURCE_OPTIONS,
                    index=EVIDENCE_SOURCE_OPTIONS.index(cur_src),
                    format_func=_fmt,
                )
            assumptions = st.text_area(
                "Market assumptions & calculation rationale (required)",
                value=(sizing or {}).get("sources_and_assumptions", ""),
                placeholder="Explain how you arrived at population count, ARPU, SAM %, and SOM %.",
                height=85,
            )
            sources_raw = st.text_area(
                "Research sources (one per line)",
                value="\n".join((sizing or {}).get("research_sources") or []),
                height=70,
            )
            opportunities = st.text_area(
                "Key market opportunity takeaway (optional)",
                value=(sizing or {}).get("market_opportunities") or "",
                height=65,
            )
            saved = st.form_submit_button("Calculate & Save Market Sizing", type="primary")

        if saved:
            if len(assumptions.strip()) < 10:
                st.error("Please document your market assumptions & rationale (at least 10 characters).")
            else:
                try:
                    client.upsert_market_sizing(
                        venture_id,
                        {
                            "target_population_count": int(pop),
                            "sam_percentage": sam_pct,
                            "som_percentage": som_pct,
                            "annual_arpu_usd": arpu,
                            "sources_and_assumptions": assumptions.strip(),
                            "research_sources": _parse_lines(sources_raw),
                            "market_opportunities": opportunities.strip() or None,
                            "evidence_status": ev_status,
                            "evidence_source": ev_source,
                        },
                    )
                    st.success("Bottom-up market sizing saved.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    with right:
        st.subheader("Bottom-Up Market Opportunity")
        if not sizing:
            st.info("Enter your bottom-up inputs on the left to calculate TAM, SAM, and SOM.")
        else:
            render_evidence_badge(sizing["evidence_source"], sizing["evidence_status"])
            tam = float(sizing["tam_usd"])
            sam = float(sizing["sam_usd"])
            som = float(sizing["som_usd"])
            m1, m2, m3 = st.columns(3)
            m1.metric("TAM", f"${tam:,.0f}")
            m2.metric("SAM", f"${sam:,.0f}")
            m3.metric("SOM", f"${som:,.0f}")

            fig = go.Figure(
                go.Funnel(
                    y=["TAM (Total)", "SAM (Serviceable)", "SOM (Obtainable)"],
                    x=[tam, sam, som],
                    textinfo="value",
                    marker={"color": ["#2563EB", "#0D9488", "#16A34A"]},
                )
            )
            fig.update_layout(
                height=320,
                margin=dict(l=10, r=10, t=20, b=10),
            )
            st.plotly_chart(fig, use_container_width=True)
