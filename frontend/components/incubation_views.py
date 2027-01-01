"""Stage 7: Incubation Management (30/60/90 Milestones, Tasks, Blockers, Mentor Feedback, Fundraising & Brief)."""

from datetime import date
from typing import Any

import streamlit as st

from api_client import APIClientError
from components.badges import render_synthetic_demo_banner
from state import get_client

HORIZONS = ["30_day", "60_day", "90_day"]
MS_STATUSES = ["not_started", "in_progress", "blocked", "done"]
TASK_STATUSES = ["todo", "in_progress", "done"]
BLOCKER_STATUSES = ["open", "mitigated", "resolved"]
EVIDENCE_STATUS_OPTIONS = ["verified", "partially_validated", "assumption", "unverified"]


def _fmt(val: str) -> str:
    return val.replace("_", " ").title()


def render_incubation_module(venture: dict[str, Any]) -> None:
    """Full Stage 7 Incubation Management & Venture Brief Export workspace."""
    render_synthetic_demo_banner(venture)
    venture_id = venture["id"]
    client = get_client()

    st.title("Stage 7: Incubation Management & Venture Brief")
    st.caption(
        "Plan 30/60/90-day milestones, track founder tasks and blockers, record mentor feedback, "
        "assess fundraising readiness, and export an evidence-based Venture Brief."
    )

    t_ms, t_tasks, t_block, t_mentor, t_fund, t_brief = st.tabs(
        [
            "30/60/90 Milestones",
            "Founder Tasks",
            "Blockers",
            "Mentor Feedback",
            "Fundraising Readiness",
            "Venture Brief Export",
        ]
    )

    with t_ms:
        _render_milestones_tab(client, venture_id)
    with t_tasks:
        _render_tasks_tab(client, venture_id)
    with t_block:
        _render_blockers_tab(client, venture_id)
    with t_mentor:
        _render_mentor_tab(client, venture_id)
    with t_fund:
        _render_fundraising_tab(client, venture_id)
    with t_brief:
        _render_brief_tab(client, venture_id)


def _render_milestones_tab(client, venture_id: str) -> None:
    milestones = client.list_milestones(venture_id)
    with st.expander("+ Add 30 / 60 / 90-Day Milestone", expanded=(len(milestones) == 0)):
        with st.form("create_ms_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                horizon = st.selectbox("Horizon", HORIZONS, format_func=_fmt)
            with c2:
                category = st.selectbox("Category", ["validation", "product", "acquisition", "finance"])
            with c3:
                target_dt = st.date_input("Target Date", value=date.today())
            title = st.text_input("Milestone Title", placeholder="e.g., Complete 10 student customer interviews")
            metric = st.text_input("Measurable Success Metric", placeholder="e.g., 10 logged interviews with pain >= 4/5")
            submitted = st.form_submit_button("Add Milestone", type="primary")

        if submitted and len(title.strip()) >= 3 and len(metric.strip()) >= 3:
            try:
                client.create_milestone(
                    venture_id,
                    {
                        "horizon": horizon,
                        "category": category,
                        "title": title.strip(),
                        "success_metric": metric.strip(),
                        "target_date": target_dt.isoformat(),
                    },
                )
                st.rerun()
            except APIClientError as exc:
                st.error(exc.message)

    cols = st.columns(3)
    for idx, h in enumerate(HORIZONS):
        with cols[idx]:
            st.subheader(f"{h.replace('_', '-').title()}")
            h_items = [m for m in milestones if m["horizon"] == h]
            if not h_items:
                st.caption("_No milestones yet._")
            for m in h_items:
                with st.container(border=True):
                    st.markdown(f"**{m['title']}**")
                    st.caption(f"Metric: {m['success_metric']} · Due: {m.get('target_date') or 'TBD'}")
                    new_st = st.selectbox(
                        "Status",
                        MS_STATUSES,
                        index=MS_STATUSES.index(m["status"]),
                        key=f"ms_s_{m['id']}",
                        format_func=_fmt,
                    )
                    b1, b2 = st.columns(2)
                    with b1:
                        if st.button("Save", key=f"ms_u_{m['id']}", use_container_width=True):
                            client.update_milestone(venture_id, m["id"], {"status": new_st})
                            st.rerun()
                    with b2:
                        if st.button("Delete", key=f"ms_d_{m['id']}", use_container_width=True):
                            client.delete_milestone(venture_id, m["id"])
                            st.rerun()


def _render_tasks_tab(client, venture_id: str) -> None:
    tasks = client.list_tasks(venture_id)
    done_cnt = sum(1 for t in tasks if t["status"] == "done")
    st.caption(f"Task Progress: **{done_cnt} / {len(tasks)} completed**")

    with st.expander("+ Add Founder Task", expanded=(len(tasks) == 0)):
        with st.form("create_task_form"):
            c1, c2 = st.columns(2)
            with c1:
                title = st.text_input("Task title", placeholder="e.g., Message 5 robotics club leads")
                priority = st.selectbox("Priority", ["high", "medium", "low"], index=1)
            with c2:
                due_dt = st.date_input("Due date", value=date.today())
            desc = st.text_area("Details (optional)", height=65)
            submitted = st.form_submit_button("Add Task", type="primary")
        if submitted and len(title.strip()) >= 2:
            client.create_task(
                venture_id,
                {
                    "title": title.strip(),
                    "description": desc.strip() or None,
                    "priority": priority,
                    "due_date": due_dt.isoformat(),
                },
            )
            st.rerun()

    for t in tasks:
        with st.container(border=True):
            c1, c2 = st.columns([3.5, 1.5])
            with c1:
                st.markdown(f"**{t['title']}** · Priority: `{t['priority']}` · Due: {t.get('due_date') or '—'}")
                if t.get("description"):
                    st.caption(t["description"])
            with c2:
                new_st = st.selectbox(
                    "Status", TASK_STATUSES, index=TASK_STATUSES.index(t["status"]), key=f"ts_{t['id']}", format_func=_fmt
                )
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Update", key=f"tu_{t['id']}", use_container_width=True):
                        client.update_task(venture_id, t["id"], {"status": new_st})
                        st.rerun()
                with b2:
                    if st.button("Delete", key=f"td_{t['id']}", use_container_width=True):
                        client.delete_task(venture_id, t["id"])
                        st.rerun()


def _render_blockers_tab(client, venture_id: str) -> None:
    blockers = client.list_blockers(venture_id)
    with st.expander("+ Log Startup Blocker", expanded=(len(blockers) == 0)):
        with st.form("create_blocker_form"):
            c1, c2 = st.columns(2)
            with c1:
                title = st.text_input("Blocker title", placeholder="e.g., Slow response rate from student interviewees")
            with c2:
                severity = st.selectbox("Severity", ["critical", "high", "medium", "low"], index=1)
            desc = st.text_area("Blocker description", height=70)
            mitigation = st.text_area("Mitigation plan (optional)", height=65)
            submitted = st.form_submit_button("Log Blocker", type="primary")
        if submitted and len(title.strip()) >= 3 and len(desc.strip()) >= 5:
            client.create_blocker(
                venture_id,
                {
                    "title": title.strip(),
                    "description": desc.strip(),
                    "severity": severity,
                    "mitigation_plan": mitigation.strip() or None,
                },
            )
            st.rerun()

    for b in blockers:
        with st.container(border=True):
            c1, c2 = st.columns([3.5, 1.5])
            with c1:
                st.markdown(f"**[{b['severity'].upper()}] {b['title']}** · Status: `{_fmt(b['status'])}`")
                st.write(b["description"])
                if b.get("mitigation_plan"):
                    st.caption(f"Mitigation: {b['mitigation_plan']}")
            with c2:
                new_st = st.selectbox(
                    "Status", BLOCKER_STATUSES, index=BLOCKER_STATUSES.index(b["status"]), key=f"bs_{b['id']}", format_func=_fmt
                )
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Save", key=f"bu_{b['id']}", use_container_width=True):
                        client.update_blocker(venture_id, b["id"], {"status": new_st})
                        st.rerun()
                with b2:
                    if st.button("Delete", key=f"bd_{b['id']}", use_container_width=True):
                        client.delete_blocker(venture_id, b["id"])
                        st.rerun()


def _render_mentor_tab(client, venture_id: str) -> None:
    logs = client.list_mentor_feedback(venture_id)
    with st.expander("+ Record Mentor Feedback Session", expanded=(len(logs) == 0)):
        with st.form("create_mentor_form"):
            c1, c2 = st.columns(2)
            with c1:
                mentor_name = st.text_input("Mentor / Advisor Name", placeholder="e.g., Dr. Elena Rostova")
            with c2:
                session_date = st.date_input("Session Date", value=date.today())
            summary = st.text_area("Feedback summary", height=80)
            risks = st.text_area("Key risks flagged (optional)", height=65)
            actions_raw = st.text_area("Action items (one per line)", height=65)
            submitted = st.form_submit_button("Save Mentor Feedback", type="primary")
        if submitted and len(mentor_name.strip()) >= 2 and len(summary.strip()) >= 5:
            client.create_mentor_feedback(
                venture_id,
                {
                    "mentor_name": mentor_name.strip(),
                    "session_date": session_date.isoformat(),
                    "feedback_summary": summary.strip(),
                    "risks_flagged": risks.strip() or None,
                    "action_items": [x.strip() for x in actions_raw.splitlines() if x.strip()],
                },
            )
            st.rerun()

    for fb in logs:
        with st.container(border=True):
            c1, c2 = st.columns([4.5, 1])
            with c1:
                st.markdown(f"**{fb['mentor_name']}** · {fb['session_date']}")
                st.write(fb["feedback_summary"])
                if fb.get("risks_flagged"):
                    st.warning(f"Risks Flagged: {fb['risks_flagged']}")
                if fb.get("action_items"):
                    st.markdown("**Action Items:**")
                    for act in fb["action_items"]:
                        st.markdown(f"- {act}")
            with c2:
                if st.button("Delete", key=f"mfd_{fb['id']}", use_container_width=True):
                    client.delete_mentor_feedback(venture_id, fb["id"])
                    st.rerun()


def _render_fundraising_tab(client, venture_id: str) -> None:
    items = client.list_fundraising_checklist(venture_id)
    done = sum(1 for i in items if i["is_completed"])
    pct = round((done / len(items)) * 100.0, 1) if items else 0.0
    st.metric("Fundraising & Incubator Readiness", f"{done} / {len(items)} ({pct}%)")
    st.progress(min(max(pct / 100.0, 0.0), 1.0))

    for item in items:
        with st.container(border=True):
            c1, c2, c3 = st.columns([3.5, 1.2, 0.8])
            with c1:
                checked = st.checkbox(
                    f"[{item['category'].upper()}] {item['item_title']}",
                    value=item["is_completed"],
                    key=f"fr_c_{item['id']}",
                )
            with c2:
                ev = st.selectbox(
                    "Evidence",
                    EVIDENCE_STATUS_OPTIONS,
                    index=EVIDENCE_STATUS_OPTIONS.index(item["evidence_status"]),
                    key=f"fr_e_{item['id']}",
                    format_func=_fmt,
                    label_visibility="collapsed",
                )
            with c3:
                if st.button("Save", key=f"fr_s_{item['id']}", use_container_width=True):
                    client.update_fundraising_item(
                        venture_id, item["id"], {"is_completed": checked, "evidence_status": ev}
                    )
                    st.rerun()


def _render_brief_tab(client, venture_id: str) -> None:
    brief = client.export_venture_brief(venture_id)
    st.download_button(
        label="Download Venture Brief (.md)",
        data=brief["markdown"],
        file_name=f"{brief['venture_name'].lower().replace(' ', '_')}_venture_brief.md",
        mime="text/markdown",
        type="primary",
    )
    st.divider()
    st.markdown(brief["markdown"])
