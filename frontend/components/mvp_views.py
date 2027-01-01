"""Stage 4: MVP Planner & Impact-vs-Effort Prioritisation Streamlit views."""

from datetime import date
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st

from api_client import APIClientError
from components.badges import render_evidence_badge, render_synthetic_demo_banner
from state import get_client

MOSCOW_OPTIONS = ["must", "should", "could", "wont"]
DEV_STATUS_OPTIONS = ["backlog", "in_progress", "in_review", "done"]
EVIDENCE_STATUS_OPTIONS = ["verified", "partially_validated", "assumption", "unverified"]


def _fmt(val: str) -> str:
    return val.replace("_", " ").title()


def _parse_csv(raw: str) -> list[str]:
    return [x.strip() for x in raw.split(",") if x.strip()]


def render_mvp_module(venture: dict[str, Any]) -> None:
    """Full Stage 4 MVP Planner workspace."""
    render_synthetic_demo_banner(venture)
    venture_id = venture["id"]
    client = get_client()

    st.title("Stage 4: MVP Planner & Impact-vs-Effort Prioritisation")
    st.caption(
        "Define the smallest testable MVP, score features on Impact vs. Effort, track dependencies "
        "and development status, and guard against scope creep."
    )

    analysis = client.get_mvp_analysis(venture_id)
    for warning in analysis.get("scope_warnings", []):
        st.warning(warning, icon="⚠️")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("MVP Completion", f"{analysis['completion_pct']}% ({analysis['done_features']}/{analysis['total_features']})")
    m2.metric("Must-Have Features", f"{analysis['must_count']} / 5 max")
    m3.metric("Quick Wins", analysis["quadrant_breakdown"].get("Quick Win", 0))
    m4.metric("In Progress", analysis["status_breakdown"].get("in_progress", 0))

    tab_def, tab_feat, tab_matrix = st.tabs(
        ["MVP Definition", "Features & Dev Status", "Impact vs. Effort Matrix"]
    )

    with tab_def:
        _render_mvp_definition_tab(client, venture_id)
    with tab_feat:
        _render_features_tab(client, venture_id, analysis["ranked_features"])
    with tab_matrix:
        _render_priority_matrix_tab(analysis)


def _render_mvp_definition_tab(client, venture_id: str) -> None:
    mvp_def = client.get_mvp_definition(venture_id)
    if mvp_def:
        render_evidence_badge(mvp_def["evidence_source"], mvp_def["evidence_status"])
    else:
        st.info("Define your MVP scope, core hypothesis to test, and what is deliberately out of scope.")

    with st.form("mvp_definition_form"):
        c1, c2 = st.columns(2)
        with c1:
            mvp_name = st.text_input(
                "MVP Name / Version",
                value=(mvp_def or {}).get("mvp_name", ""),
                placeholder="e.g., CampusSplit v0.1 Concierge Web App",
            )
            ev_status = st.selectbox(
                "Evidence status",
                options=EVIDENCE_STATUS_OPTIONS,
                index=EVIDENCE_STATUS_OPTIONS.index((mvp_def or {}).get("evidence_status", "assumption")),
                format_func=_fmt,
            )
        with c2:
            existing_date = (mvp_def or {}).get("target_launch_date")
            default_date = date.fromisoformat(existing_date) if existing_date else None
            use_date = st.checkbox("Set target launch date", value=default_date is not None)
            launch_date = st.date_input("Target launch date", value=default_date or date.today())

        core_hyp = st.text_area(
            "Core hypothesis this MVP will test",
            value=(mvp_def or {}).get("core_hypothesis", ""),
            height=80,
        )
        scope_summary = st.text_area(
            "MVP scope summary (what users can actually do in v0.1)",
            value=(mvp_def or {}).get("scope_summary", ""),
            height=90,
        )
        success_criteria = st.text_area(
            "Success criteria (how will you know the MVP worked?)",
            value=(mvp_def or {}).get("success_criteria") or "",
            height=75,
        )
        out_of_scope = st.text_area(
            "Deliberately out of scope for v0.1",
            value=(mvp_def or {}).get("out_of_scope_notes") or "",
            height=75,
        )
        saved = st.form_submit_button("Save MVP Definition", type="primary")

    if saved:
        if len(mvp_name.strip()) < 2 or len(core_hyp.strip()) < 10 or len(scope_summary.strip()) < 10:
            st.error("MVP name, core hypothesis (10+ chars), and scope summary (10+ chars) are required.")
            return
        try:
            client.upsert_mvp_definition(
                venture_id,
                {
                    "mvp_name": mvp_name.strip(),
                    "core_hypothesis": core_hyp.strip(),
                    "scope_summary": scope_summary.strip(),
                    "target_launch_date": launch_date.isoformat() if use_date else None,
                    "success_criteria": success_criteria.strip() or None,
                    "out_of_scope_notes": out_of_scope.strip() or None,
                    "evidence_status": ev_status,
                    "evidence_source": "founder_assumption",
                },
            )
            st.success("MVP definition saved.")
            st.rerun()
        except APIClientError as exc:
            st.error(exc.message)


def _render_features_tab(client, venture_id: str, features: list[dict[str, Any]]) -> None:
    hypotheses = client.list_hypotheses(venture_id)
    hyp_map = {"None": None} | {h["statement"][:75]: h["id"] for h in hypotheses}

    with st.expander("+ Add Product Feature", expanded=(len(features) == 0)):
        with st.form("create_mvp_feature_form"):
            c1, c2 = st.columns(2)
            with c1:
                title = st.text_input("Feature title", placeholder="e.g., Automated monthly bill reminder")
                moscow = st.selectbox("Priority (MoSCoW)", options=MOSCOW_OPTIONS, format_func=_fmt)
                dev_status = st.selectbox("Development status", options=DEV_STATUS_OPTIONS, format_func=_fmt)
            with c2:
                user_val = st.slider("User Value / Impact (1-5)", 1, 5, 4)
                learn_val = st.slider("Validation Learning Value (1-5)", 1, 5, 4)
                effort = st.slider("Implementation Effort (1 = trivial, 5 = heavy)", 1, 5, 2)

            description = st.text_area("Feature description & acceptance criteria", height=75)
            deps_raw = st.text_input(
                "Dependencies (comma-separated, e.g., User Auth, Email API)",
            )
            linked_hyp_label = st.selectbox(
                "Linked discovery hypothesis (optional)", options=list(hyp_map.keys())
            )
            ev_status = st.selectbox(
                "Evidence status", options=EVIDENCE_STATUS_OPTIONS, index=2, format_func=_fmt
            )
            submitted = st.form_submit_button("Add Feature", type="primary")

        if submitted:
            if len(title.strip()) < 2:
                st.error("Feature title is required.")
            else:
                try:
                    client.create_mvp_feature(
                        venture_id,
                        {
                            "title": title.strip(),
                            "description": description.strip() or None,
                            "moscow": moscow,
                            "dev_status": dev_status,
                            "user_value_score": user_val,
                            "learning_value_score": learn_val,
                            "build_effort_score": effort,
                            "dependencies": _parse_csv(deps_raw),
                            "linked_hypothesis_id": hyp_map[linked_hyp_label],
                            "evidence_status": ev_status,
                            "evidence_source": "founder_assumption",
                        },
                    )
                    st.success("Feature added.")
                    st.rerun()
                except APIClientError as exc:
                    st.error(exc.message)

    if not features:
        st.caption("No MVP features defined yet.")
        return

    for f in features:
        with st.container(border=True):
            left, right = st.columns([3.5, 1.5])
            with left:
                st.markdown(
                    f"**{f['title']}** · `{_fmt(f['moscow'])}` · **{f['quadrant']}** "
                    f"(Score: **{f['priority_score']}**, Impact: {f['impact_score']}/5, Effort: {f['build_effort_score']}/5)"
                )
                render_evidence_badge(f["evidence_source"], f["evidence_status"])
                if f.get("description"):
                    st.write(f["description"])
                if f.get("dependencies"):
                    st.caption("Dependencies: " + ", ".join(f"`{d}`" for d in f["dependencies"]))
            with right:
                new_status = st.selectbox(
                    "Dev Status",
                    options=DEV_STATUS_OPTIONS,
                    index=DEV_STATUS_OPTIONS.index(f["dev_status"]),
                    key=f"f_stat_{f['id']}",
                    format_func=_fmt,
                )
                new_moscow = st.selectbox(
                    "Priority",
                    options=MOSCOW_OPTIONS,
                    index=MOSCOW_OPTIONS.index(f["moscow"]),
                    key=f"f_mosc_{f['id']}",
                    format_func=_fmt,
                )
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Update", key=f"upd_f_{f['id']}", use_container_width=True):
                        client.update_mvp_feature(
                            venture_id,
                            f["id"],
                            {"dev_status": new_status, "moscow": new_moscow},
                        )
                        st.rerun()
                with b2:
                    if st.button("Delete", key=f"del_f_{f['id']}", use_container_width=True):
                        client.delete_mvp_feature(venture_id, f["id"])
                        st.rerun()


def _render_priority_matrix_tab(analysis: dict[str, Any]) -> None:
    features = analysis.get("ranked_features", [])
    if not features:
        st.info("Add at least one feature to view the Impact-vs-Effort Prioritisation Matrix.")
        return

    df = pd.DataFrame(
        [
            {
                "Feature": f["title"],
                "Impact": f["impact_score"],
                "Effort": f["build_effort_score"],
                "Priority Score": f["priority_score"],
                "MoSCoW": _fmt(f["moscow"]),
                "Quadrant": f["quadrant"],
                "Status": _fmt(f["dev_status"]),
            }
            for f in features
        ]
    )

    fig = px.scatter(
        df,
        x="Effort",
        y="Impact",
        size="Priority Score",
        color="Quadrant",
        hover_name="Feature",
        hover_data=["MoSCoW", "Status", "Priority Score"],
        title="Impact vs. Implementation Effort Matrix",
        range_x=[0.5, 5.5],
        range_y=[0.5, 5.5],
    )
    fig.add_hline(y=3.5, line_dash="dot", line_color="#9CA3AF")
    fig.add_vline(x=2.5, line_dash="dot", line_color="#9CA3AF")
    fig.update_layout(height=380, margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Ranked Feature Backlog")
    st.dataframe(df, use_container_width=True, hide_index=True)
