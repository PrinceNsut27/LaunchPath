"""Clean SaaS sidebar navigation, startup switcher, and session logout."""

from typing import Any

import streamlit as st

from api_client import APIClientError
from components.badges import status_dot
from state import clear_session, get_client
import theme

STAGE_NAV_ITEMS: list[tuple[str, str]] = [
    ("overview", "Dashboard"),
    ("discovery", "1. Customer Discovery"),
    ("market", "2. Market Research"),
    ("canvas", "3. Business Model"),
    ("mvp", "4. MVP Planner"),
    ("gtm", "5. Go-To-Market"),
    ("financials", "6. Unit Economics"),
    ("incubation", "7. Incubation & Brief"),
    ("ai_assistant", "AI Venture Assistant"),
]


def render_sidebar(
    ventures: list[dict[str, Any]],
    active_venture_detail: dict[str, Any] | None,
) -> None:
    """Render the persistent SaaS workspace sidebar."""
    user = st.session_state.get("user") or {}

    with st.sidebar:
        st.markdown(
            f"<div style='font-size:{theme.FONT_SIZE_LG};font-weight:{theme.FONT_WEIGHT_BOLD};color:{theme.NAVY};'>LaunchPath</div>"
            f"<div style='font-size:{theme.FONT_SIZE_XS};color:{theme.MUTED};margin-bottom:{theme.SPACE_2};'>From Idea to First Customers</div>",
            unsafe_allow_html=True,
        )

        st.divider()
        st.caption("STARTUP WORKSPACE")

        if ventures:
            venture_ids = [v["id"] for v in ventures]
            label_map = {
                v["id"]: (
                    f"{v['name']} (Sample)" if v.get("is_synthetic_demo") else v["name"]
                )
                for v in ventures
            }

            current_id = st.session_state.get("active_venture_id")
            if current_id not in venture_ids:
                current_id = venture_ids[0]
                st.session_state["active_venture_id"] = current_id

            selected_id = st.selectbox(
                "Active startup",
                options=venture_ids,
                index=venture_ids.index(current_id),
                format_func=lambda vid: label_map.get(vid, vid),
                key="sidebar_venture_selector",
                label_visibility="collapsed",
            )
            if selected_id != st.session_state.get("active_venture_id"):
                st.session_state["active_venture_id"] = selected_id
                st.session_state["active_nav"] = "overview"
                st.rerun()
        else:
            st.caption("No startup workspace created yet.")

        if st.button("+ New Startup", use_container_width=True, key="sidebar_new_venture"):
            st.session_state["active_nav"] = "new_venture"
            st.rerun()

        st.divider()
        st.caption("WORKSPACE")

        readiness_map: dict[str, str] = {}
        if active_venture_detail and active_venture_detail.get("summary"):
            for item in active_venture_detail["summary"].get("stage_readiness", []):
                readiness_map[item["stage_key"]] = item["status"]

        active_nav = st.session_state.get("active_nav", "overview")
        for key, label in STAGE_NAV_ITEMS:
            if key in ("overview", "ai_assistant"):
                display = label
            else:
                display = f"{status_dot(readiness_map.get(key, 'red'))}  {label}"
            btn_type = "primary" if active_nav == key else "secondary"
            if st.button(
                display,
                key=f"nav_{key}",
                type=btn_type,
                use_container_width=True,
                disabled=(not ventures and key != "overview"),
            ):
                st.session_state["active_nav"] = key
                st.rerun()

        st.divider()
        st.caption(f"Signed in as **{user.get('full_name', 'Founder')}**")
        if user.get("affiliation"):
            st.caption(user["affiliation"])
        if st.button("Sign Out", use_container_width=True, key="sidebar_logout"):
            try:
                get_client().logout()
            except APIClientError:
                pass
            clear_session()
            st.rerun()
