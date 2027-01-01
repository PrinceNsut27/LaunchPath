"""AI Venture Assistant Streamlit view (10 Structured, Guardrailed Coaching Actions)."""

from typing import Any

import streamlit as st

from api_client import APIClientError
from components.badges import render_synthetic_demo_banner
from state import get_client

AI_ACTIONS: list[tuple[str, str]] = [
    ("evaluate_idea", "1. Evaluate Startup Idea"),
    ("improve_problem", "2. Improve Problem Statement"),
    ("interview_questions", "3. Prepare Customer Interview Questions"),
    ("analyze_feedback", "4. Analyse Recorded Customer Feedback"),
    ("weak_assumptions", "5. Identify Weak Business Assumptions"),
    ("competitor_positioning", "6. Review Competitor Positioning"),
    ("improve_business_model", "7. Improve Business Model Canvas"),
    ("prioritize_mvp", "8. Prioritise MVP Features"),
    ("gtm_strategy", "9. Develop Go-To-Market Strategy"),
    ("unit_economics", "10. Understand Unit Economics"),
]


def render_ai_assistant_module(venture: dict[str, Any]) -> None:
    """Interactive AI Venture Assistant grounded in the founder's saved workspace."""
    render_synthetic_demo_banner(venture)
    venture_id = venture["id"]
    client = get_client()

    st.title("AI Venture Assistant")
    st.info(
        "**Reliability & privacy:** The assistant reads only a sanitized snapshot of your saved "
        "workspace (no personal email or unconsented quotes), separates facts from assumptions, "
        "and asks for missing information instead of guessing."
    )

    action_keys = [a[0] for a in AI_ACTIONS]
    action_labels = dict(AI_ACTIONS)

    with st.form("ai_assist_form"):
        selected_action = st.selectbox(
            "Choose a coaching task",
            options=action_keys,
            format_func=lambda k: action_labels[k],
        )
        user_question = st.text_area(
            "Optional specific question or context",
            placeholder="e.g., Which assumption should I test first before writing code?",
            height=75,
        )
        run_clicked = st.form_submit_button("Ask AI Venture Coach", type="primary")

    if run_clicked:
        with st.spinner("Analyzing your saved venture context..."):
            try:
                response = client.run_ai_assistant(venture_id, selected_action, user_question)
                st.session_state["last_ai_response"] = response
            except APIClientError as exc:
                st.error(exc.message)

    res = st.session_state.get("last_ai_response")
    if res:
        with st.container(border=True):
            st.subheader(res["summary"])
            st.caption(f"Provider: `{res['provider']}` · Model: `{res['model_name']}`")
            st.warning(res["disclaimer"])

            c1, c2 = st.columns(2)
            with c1:
                st.markdown("#### Facts & Saved Evidence Referenced")
                if res["facts_referenced"]:
                    for item in res["facts_referenced"]:
                        st.markdown(f"- {item}")
                else:
                    st.caption("_No verified facts found in saved records for this area yet._")

                st.markdown("#### Unvalidated Assumptions Flagged")
                if res["assumptions_flagged"]:
                    for item in res["assumptions_flagged"]:
                        st.markdown(f"- {item}")
                else:
                    st.caption("_None flagged._")

            with c2:
                st.markdown("#### Missing Information Needed")
                if res["missing_information"]:
                    for item in res["missing_information"]:
                        st.markdown(f"- {item}")
                else:
                    st.caption("_Core inputs are present._")

                st.markdown("#### Actionable Recommendations")
                for rec in res["recommendations"]:
                    st.markdown(f"- {rec}")

            st.markdown("#### Reasoning")
            st.write(res["reasoning"])

    st.divider()
    with st.expander("Recent AI Coach Audit History", expanded=False):
        logs = client.list_ai_logs(venture_id)
        if not logs:
            st.caption("No AI coaching sessions logged yet.")
        else:
            for log in logs[:10]:
                st.markdown(
                    f"- **{log['action_type'].replace('_', ' ').title()}** "
                    f"(`{log['provider']}`) — {log['prompt_summary']} · _{log['created_at'][:19]}_"
                )
