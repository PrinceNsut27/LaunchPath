"""Stage 1: Customer Discovery & Evidence Management Streamlit views."""

from datetime import date
from typing import Any

import plotly.express as px
import streamlit as st

from api_client import APIClientError
from components.badges import render_evidence_badge, render_synthetic_demo_banner
from state import get_client

EVIDENCE_STATUS_OPTIONS = ["verified", "partially_validated", "assumption", "unverified"]
EVIDENCE_SOURCE_OPTIONS = [
    "founder_assumption",
    "customer_interview",
    "external_research",
    "experiment_result",
]
FEEDBACK_CATEGORY_OPTIONS = [
    "pain_point",
    "workaround",
    "feature_request",
    "pricing_signal",
    "objection",
    "other",
]
HYPOTHESIS_STATUS_OPTIONS = ["untested", "testing", "validated", "invalidated"]


def _fmt(val: str) -> str:
    return val.replace("_", " ").title()


def _parse_lines(raw: str) -> list[str]:
    return [line.strip() for line in raw.splitlines() if line.strip()]


def _parse_csv(raw: str) -> list[str]:
    return [item.strip() for item in raw.split(",") if item.strip()]


def render_discovery_module(venture: dict[str, Any]) -> None:
    """Full Stage 1 Customer Discovery & Evidence Management workspace."""
    render_synthetic_demo_banner(venture)
    venture_id = venture["id"]
    client = get_client()

    st.title("Stage 1: Problem & Customer Discovery")
    st.caption(
        "Define the problem, target audience, personas, pain points, interview questions, "
        "and real customer interviews—keeping every finding tagged with its evidence status."
    )

    tab_prob, tab_personas, tab_pains, tab_questions, tab_interviews, tab_hyp = st.tabs(
        [
            "Problem & Audience",
            "Personas",
            "Pain Points & Patterns",
            "Interview Prep",
            "Interviews & Feedback",
            "Hypotheses & Validation",
        ]
    )

    with tab_prob:
        _render_problem_tab(client, venture_id)
    with tab_personas:
        _render_personas_tab(client, venture_id)
    with tab_pains:
        _render_pain_points_and_patterns_tab(client, venture_id)
    with tab_questions:
        _render_questions_tab(client, venture_id)
    with tab_interviews:
        _render_interviews_tab(client, venture_id, venture.get("is_synthetic_demo", False))
    with tab_hyp:
        _render_hypotheses_tab(client, venture_id)


def _render_problem_tab(client, venture_id: str) -> None:
    problem = client.get_problem(venture_id)
    if problem:
        render_evidence_badge(problem["evidence_source"], problem["evidence_status"])
    else:
        st.info("No problem statement saved yet. Define the problem and target audience below.")

    with st.form("problem_statement_form"):
        description = st.text_area(
            "Problem being solved",
            value=(problem or {}).get("problem_description", ""),
            placeholder="Describe the concrete, recurring problem customers experience today.",
            height=110,
        )
        col1, col2 = st.columns(2)
        with col1:
            segment = st.text_input(
                "Target customer segment",
                value=(problem or {}).get("affected_segment", ""),
                placeholder="e.g., Undergraduate students in shared off-campus housing",
            )
            frequency = st.text_input(
                "Problem frequency",
                value=(problem or {}).get("frequency") or "",
                placeholder="e.g., Weekly / Monthly / Every semester",
            )
        with col2:
            severity = st.slider(
                "Estimated pain severity (1 = minor, 5 = acute)",
                min_value=1,
                max_value=5,
                value=int((problem or {}).get("severity_score") or 3),
            )
            ev_status = st.selectbox(
                "Evidence status",
                options=EVIDENCE_STATUS_OPTIONS,
                index=EVIDENCE_STATUS_OPTIONS.index(
                    (problem or {}).get("evidence_status", "assumption")
                ),
                format_func=_fmt,
            )

        audience_details = st.text_area(
            "Target audience definition (demographics, context, triggers)",
            value=(problem or {}).get("target_audience_details") or "",
            height=80,
        )
        workaround = st.text_area(
            "Current workaround / status quo",
            value=(problem or {}).get("current_workaround") or "",
            height=75,
        )

        sc1, sc2 = st.columns(2)
        with sc1:
            current_src = (problem or {}).get("evidence_source", "founder_assumption")
            if current_src not in EVIDENCE_SOURCE_OPTIONS:
                current_src = "founder_assumption"
            ev_source = st.selectbox(
                "Evidence source",
                options=EVIDENCE_SOURCE_OPTIONS,
                index=EVIDENCE_SOURCE_OPTIONS.index(current_src),
                format_func=_fmt,
            )
        with sc2:
            source_url = st.text_input(
                "Source link (optional)",
                value=(problem or {}).get("source_url") or "",
                placeholder="https://...",
            )
        source_notes = st.text_area(
            "Evidence & source notes",
            value=(problem or {}).get("source_notes") or "",
            placeholder="Note which interviews, observations, or assumptions back this statement.",
            height=70,
        )
        saved = st.form_submit_button("Save Problem Statement", type="primary")

    if saved:
        if len(description.strip()) < 10 or len(segment.strip()) < 2:
            st.error("Please provide a clear problem description (10+ chars) and target segment.")
            return
        try:
            client.upsert_problem(
                venture_id,
                {
                    "problem_description": description.strip(),
                    "affected_segment": segment.strip(),
                    "target_audience_details": audience_details.strip() or None,
                    "frequency": frequency.strip() or None,
                    "severity_score": severity,
                    "current_workaround": workaround.strip() or None,
                    "evidence_status": ev_status,
                    "evidence_source": ev_source,
                    "source_url": source_url.strip() or None,
                    "source_notes": source_notes.strip() or None,
                },
            )
            st.success("Problem statement & target audience saved.")
            st.rerun()
        except APIClientError as exc:
            st.error(exc.message)


def _render_personas_tab(client, venture_id: str) -> None:
    personas = client.list_personas(venture_id)
    with st.expander("+ Create Customer Persona", expanded=(len(personas) == 0)):
        with st.form("create_persona_form"):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Persona name", placeholder="e.g., Final-Year CS Student")
                target_audience = st.text_input(
                    "Target audience segment", placeholder="e.g., Undergrads applying to internships"
                )
                wtp = st.text_input("Willingness to pay (if known)", placeholder="e.g., $5/month or Unknown")
            with c2:
                ev_status = st.selectbox(
                    "Evidence status", options=EVIDENCE_STATUS_OPTIONS, index=2, format_func=_fmt
                )
                ev_source = st.selectbox(
                    "Evidence source", options=EVIDENCE_SOURCE_OPTIONS, index=0, format_func=_fmt
                )
                source_url = st.text_input("Source URL (optional)")
            role_context = st.text_area("Role, environment & daily context", height=80)
            pains_raw = st.text_area("Top pains (one per line)", height=75)
            tools_raw = st.text_input("Current tools / workarounds (comma-separated)")
            source_notes = st.text_input("Source notes (optional)")
            submitted = st.form_submit_button("Add Persona", type="primary")

        if submitted:
            if len(name.strip()) < 2 or len(role_context.strip()) < 5:
                st.error("Persona name and role context are required.")
            else:
                try:
                    client.create_persona(
                        venture_id,
                        {
                            "name": name.strip(),
                            "target_audience": target_audience.strip() or None,
                            "role_context": role_context.strip(),
                            "top_pains": _parse_lines(pains_raw),
                            "current_tools": _parse_csv(tools_raw),
                            "willingness_to_pay": wtp.strip() or None,
                            "evidence_status": ev_status,
                            "evidence_source": ev_source,
                            "source_url": source_url.strip() or None,
                            "source_notes": source_notes.strip() or None,
                        },
                    )
                    st.success("Persona added.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    if not personas:
        st.caption("No customer personas documented yet.")
        return

    for p in personas:
        with st.container(border=True):
            top_l, top_r = st.columns([4, 1])
            with top_l:
                st.markdown(f"#### {p['name']}")
                render_evidence_badge(p["evidence_source"], p["evidence_status"])
            with top_r:
                if st.button("Delete", key=f"del_persona_{p['id']}", use_container_width=True):
                    client.delete_persona(venture_id, p["id"])
                    st.rerun()
            if p.get("target_audience"):
                st.markdown(f"**Target Audience:** {p['target_audience']}")
            st.write(p["role_context"])
            if p.get("top_pains"):
                st.markdown("**Top Pains:** " + " · ".join(p["top_pains"]))
            if p.get("current_tools"):
                st.markdown("**Current Tools:** " + ", ".join(p["current_tools"]))
            if p.get("source_notes"):
                st.caption(f"Source notes: {p['source_notes']}")


def _render_pain_points_and_patterns_tab(client, venture_id: str) -> None:
    pains = client.list_pain_points(venture_id)
    analytics = client.get_discovery_analytics(venture_id)

    # Recurring problem detection from real logged interviews
    st.subheader("Recurring Problems Detected from Logged Interviews")
    if analytics["interviews_total"] == 0:
        st.caption(
            "No customer interviews recorded yet. Log interviews with recurring problem tags "
            "to identify real recurring patterns (LaunchPath never fabricates patterns)."
        )
    elif not analytics["recurring_problems"]:
        st.caption("Interviews are logged, but no recurring problem tags have been attached yet.")
    else:
        rec_cols = st.columns(2)
        with rec_cols[0]:
            for item in analytics["recurring_problems"][:6]:
                badge = "🔥 Recurring" if item["is_recurring"] else "Single mention"
                st.markdown(
                    f"- **`{item['tag']}`** — {item['mention_count']} mention(s), "
                    f"avg severity **{item['avg_pain_severity']}/5** ({badge})"
                )
        with rec_cols[1]:
            fig = px.bar(
                analytics["recurring_problems"],
                x="tag",
                y="mention_count",
                color="avg_pain_severity",
                title="Problem Tag Frequency & Avg Severity",
                labels={"tag": "Problem Tag", "mention_count": "Mentions", "avg_pain_severity": "Avg Severity"},
            )
            fig.update_layout(height=260, margin=dict(l=10, r=10, t=35, b=10))
            st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.subheader("Documented Customer Pain Points")
    with st.expander("+ Document Pain Point", expanded=(len(pains) == 0)):
        with st.form("create_pain_form"):
            c1, c2 = st.columns(2)
            with c1:
                title = st.text_input("Pain point title", placeholder="e.g., Forgotten shared receipts")
                category = st.selectbox("Category", options=FEEDBACK_CATEGORY_OPTIONS, format_func=_fmt)
                frequency = st.text_input("Frequency", placeholder="e.g., Weekly")
            with c2:
                severity = st.slider("Severity (1-5)", 1, 5, 4)
                mentions = st.number_input("Observed mentions (real count)", min_value=0, value=0, step=1)
                ev_status = st.selectbox(
                    "Evidence status", options=EVIDENCE_STATUS_OPTIONS, index=2, format_func=_fmt
                )
            description = st.text_area("Detailed description", height=80)
            ec1, ec2 = st.columns(2)
            with ec1:
                ev_source = st.selectbox(
                    "Evidence source", options=EVIDENCE_SOURCE_OPTIONS, index=0, format_func=_fmt
                )
            with ec2:
                source_notes = st.text_input("Source / notes")
            submitted = st.form_submit_button("Save Pain Point", type="primary")

        if submitted:
            if len(title.strip()) < 3 or len(description.strip()) < 5:
                st.error("Title and description are required.")
            else:
                try:
                    client.create_pain_point(
                        venture_id,
                        {
                            "title": title.strip(),
                            "description": description.strip(),
                            "category": category,
                            "severity_score": severity,
                            "frequency": frequency.strip() or None,
                            "mentions_count": int(mentions),
                            "evidence_status": ev_status,
                            "evidence_source": ev_source,
                            "source_notes": source_notes.strip() or None,
                        },
                    )
                    st.success("Pain point saved.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    for pp in pains:
        with st.container(border=True):
            c_left, c_right = st.columns([4, 1])
            with c_left:
                st.markdown(
                    f"**{pp['title']}** — Severity **{pp['severity_score']}/5** · "
                    f"Mentions: **{pp['mentions_count']}** · Category: `{_fmt(pp['category'])}`"
                )
                render_evidence_badge(pp["evidence_source"], pp["evidence_status"])
                st.write(pp["description"])
                if pp.get("source_notes"):
                    st.caption(f"Notes: {pp['source_notes']}")
            with c_right:
                if st.button("Delete", key=f"del_pain_{pp['id']}", use_container_width=True):
                    client.delete_pain_point(venture_id, pp["id"])
                    st.rerun()


def _render_questions_tab(client, venture_id: str) -> None:
    questions = client.list_questions(venture_id)
    st.caption("Prepare open-ended, past-behavior questions (avoid leading questions like 'Would you buy this?').")

    with st.expander("+ Add Interview Question", expanded=(len(questions) == 0)):
        with st.form("create_question_form"):
            q_text = st.text_area(
                "Question",
                placeholder="Tell me about the last time you dealt with [problem]. What did you do?",
                height=75,
            )
            c1, c2 = st.columns(2)
            with c1:
                category = st.selectbox(
                    "Focus area", options=["problem", "behavior", "workaround", "pricing", "general"]
                )
            with c2:
                is_non_leading = st.checkbox("Verified non-leading (asks about past behavior)", value=True)
            rationale = st.text_input("What do you hope to learn from this question? (optional)")
            submitted = st.form_submit_button("Add Question", type="primary")

        if submitted:
            if len(q_text.strip()) < 5:
                st.error("Please enter a complete interview question.")
            else:
                try:
                    client.create_question(
                        venture_id,
                        {
                            "question_text": q_text.strip(),
                            "category": category,
                            "rationale": rationale.strip() or None,
                            "is_non_leading": is_non_leading,
                            "sort_order": len(questions) + 1,
                        },
                    )
                    st.success("Interview question added.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    for idx, q in enumerate(questions, start=1):
        with st.container(border=True):
            c1, c2 = st.columns([5, 1])
            with c1:
                tag = "✅ Non-leading" if q["is_non_leading"] else "⚠️ Review for bias"
                st.markdown(f"**Q{idx}. {q['question_text']}**")
                st.caption(f"Category: `{q['category']}` · {tag}")
                if q.get("rationale"):
                    st.caption(f"Goal: {q['rationale']}")
            with c2:
                if st.button("Delete", key=f"del_q_{q['id']}", use_container_width=True):
                    client.delete_question(venture_id, q["id"])
                    st.rerun()


def _render_interviews_tab(client, venture_id: str, is_demo: bool) -> None:
    interviews = client.list_interviews(venture_id)
    hypotheses = client.list_hypotheses(venture_id)
    personas = client.list_personas(venture_id)

    with st.expander("+ Record Customer Interview", expanded=(len(interviews) == 0)):
        with st.form("create_interview_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                alias = st.text_input("Interviewee alias", placeholder="e.g., Student #01")
                segment = st.text_input("Customer segment", placeholder="e.g., Off-campus undergrad")
            with c2:
                iv_date = st.date_input("Interview date", value=date.today())
                pain_sev = st.slider("Observed pain severity (1-5)", 1, 5, 3)
            with c3:
                fb_cat = st.selectbox(
                    "Feedback category", options=FEEDBACK_CATEGORY_OPTIONS, format_func=_fmt
                )
                ev_status = st.selectbox(
                    "Evidence status", options=EVIDENCE_STATUS_OPTIONS, index=0, format_func=_fmt
                )

            persona_opts = {"None": None} | {p["name"]: p["id"] for p in personas}
            chosen_persona = st.selectbox("Linked Persona (optional)", options=list(persona_opts.keys()))

            workaround = st.text_input("Current workaround mentioned by interviewee")
            takeaways = st.text_area("Key takeaways & interview notes", height=90)
            quotes_raw = st.text_area("Direct quotes (one per line, only with permission)", height=70)
            quote_consent = st.checkbox("Interviewee gave permission to record quotes", value=False)
            tags_raw = st.text_input(
                "Recurring problem tags (comma-separated, e.g., bill-reminders, lost-receipts)"
            )
            source_notes = st.text_input("Source / recording notes (optional)")

            hyp_map = {h["statement"][:80]: h["id"] for h in hypotheses}
            selected_hyps = st.multiselect(
                "Link to hypotheses (optional)", options=list(hyp_map.keys())
            )
            submitted = st.form_submit_button("Save Interview Record", type="primary")

        if submitted:
            if len(alias.strip()) < 2 or len(segment.strip()) < 2 or len(takeaways.strip()) < 5:
                st.error("Alias, segment, and key takeaways are required.")
            else:
                links = [
                    {"hypothesis_id": hyp_map[label], "support_direction": "supports"}
                    for label in selected_hyps
                ]
                try:
                    client.create_interview(
                        venture_id,
                        {
                            "persona_id": persona_opts[chosen_persona],
                            "interviewee_alias": alias.strip(),
                            "segment_label": segment.strip(),
                            "interview_date": iv_date.isoformat(),
                            "pain_severity": pain_sev,
                            "current_workaround": workaround.strip() or None,
                            "key_takeaways": takeaways.strip(),
                            "direct_quotes": _parse_lines(quotes_raw),
                            "quote_consent": quote_consent,
                            "feedback_category": fb_cat,
                            "recurring_problem_tags": _parse_csv(tags_raw),
                            "evidence_status": ev_status,
                            "evidence_source": "synthetic_sample" if is_demo else "customer_interview",
                            "source_notes": source_notes.strip() or None,
                            "hypothesis_links": links,
                        },
                    )
                    st.success("Interview recorded.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    if not interviews:
        st.caption("No interviews recorded yet. Conduct real conversations and log your findings above.")
        return

    filter_cat = st.selectbox(
        "Filter by feedback category",
        options=["all"] + FEEDBACK_CATEGORY_OPTIONS,
        format_func=lambda v: "All Categories" if v == "all" else _fmt(v),
    )
    shown = [i for i in interviews if filter_cat == "all" or i["feedback_category"] == filter_cat]

    for iv in shown:
        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(
                    f"**{iv['interviewee_alias']}** ({iv['segment_label']}) · "
                    f"{iv['interview_date']} · Pain: **{iv['pain_severity']}/5** · "
                    f"Category: `{_fmt(iv['feedback_category'])}`"
                )
                render_evidence_badge(iv["evidence_source"], iv["evidence_status"])
                st.write(iv["key_takeaways"])
                if iv.get("direct_quotes"):
                    for quote in iv["direct_quotes"]:
                        st.markdown(f'> "{quote}"')
                if iv.get("recurring_problem_tags"):
                    st.caption("Tags: " + ", ".join(f"`{t}`" for t in iv["recurring_problem_tags"]))
            with c2:
                if st.button("Delete", key=f"del_iv_{iv['id']}", use_container_width=True):
                    client.delete_interview(venture_id, iv["id"])
                    st.rerun()


def _render_hypotheses_tab(client, venture_id: str) -> None:
    hypotheses = client.list_hypotheses(venture_id)

    with st.expander("+ Add Validation Hypothesis", expanded=(len(hypotheses) == 0)):
        with st.form("create_hyp_form"):
            statement = st.text_area(
                "Testable hypothesis statement",
                placeholder="e.g., At least 60% of shared-house students miss a bill split each semester.",
                height=75,
            )
            c1, c2, c3 = st.columns(3)
            with c1:
                category = st.selectbox("Category", options=["problem", "segment", "solution", "pricing", "channel"])
            with c2:
                h_status = st.selectbox("Validation status", options=HYPOTHESIS_STATUS_OPTIONS, format_func=_fmt)
            with c3:
                ev_status = st.selectbox(
                    "Evidence status", options=EVIDENCE_STATUS_OPTIONS, index=2, format_func=_fmt
                )
            source_notes = st.text_input("Source / validation notes (optional)")
            submitted = st.form_submit_button("Add Hypothesis", type="primary")

        if submitted:
            if len(statement.strip()) < 5:
                st.error("Please enter a clear hypothesis statement.")
            else:
                try:
                    client.create_hypothesis(
                        venture_id,
                        {
                            "statement": statement.strip(),
                            "category": category,
                            "status": h_status,
                            "evidence_status": ev_status,
                            "evidence_source": "founder_assumption",
                            "source_notes": source_notes.strip() or None,
                        },
                    )
                    st.success("Hypothesis added.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    for h in hypotheses:
        with st.container(border=True):
            c1, c2 = st.columns([3.5, 1.5])
            with c1:
                st.markdown(f"**{h['statement']}**")
                render_evidence_badge(h["evidence_source"], h["evidence_status"])
                st.caption(
                    f"Category: `{h['category']}` · Status: **{_fmt(h['status'])}** · "
                    f"Linked Interviews: **{h['linked_interviews_count']}**"
                )
                if h.get("source_notes"):
                    st.caption(f"Notes: {h['source_notes']}")
            with c2:
                new_status = st.selectbox(
                    "Status",
                    options=HYPOTHESIS_STATUS_OPTIONS,
                    index=HYPOTHESIS_STATUS_OPTIONS.index(h["status"]),
                    key=f"hs_{h['id']}",
                    format_func=_fmt,
                )
                new_ev = st.selectbox(
                    "Evidence",
                    options=EVIDENCE_STATUS_OPTIONS,
                    index=EVIDENCE_STATUS_OPTIONS.index(h["evidence_status"]),
                    key=f"he_{h['id']}",
                    format_func=_fmt,
                )
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Update", key=f"upd_h_{h['id']}", use_container_width=True):
                        client.update_hypothesis(
                            venture_id,
                            h["id"],
                            {"status": new_status, "evidence_status": new_ev},
                        )
                        st.rerun()
                with b2:
                    if st.button("Delete", key=f"del_h_{h['id']}", use_container_width=True):
                        client.delete_hypothesis(venture_id, h["id"])
                        st.rerun()
