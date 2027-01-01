"""LaunchPath Streamlit frontend entrypoint."""

from pathlib import Path
import sys

# Ensure frontend package imports work whether launched from repo root or frontend/
_FRONTEND_DIR = str(Path(__file__).resolve().parent)
if _FRONTEND_DIR not in sys.path:
    sys.path.insert(0, _FRONTEND_DIR)

import streamlit as st

from api_client import APIClientError
from components.ai_assistant_views import render_ai_assistant_module
from components.auth_views import (
    render_landing_page,
    render_login_page,
    render_register_page,
)
from components.canvas_views import render_canvas_module
from components.dashboard_views import (
    render_founder_dashboard,
    render_new_venture_page,
    render_stage_placeholder,
    render_workspace_entry_point,
)
from components.discovery_views import render_discovery_module
from components.financial_views import render_financial_module
from components.gtm_views import render_gtm_module
from components.incubation_views import render_incubation_module
from components.market_views import render_market_module
from components.mvp_views import render_mvp_module
from components.sidebar import render_sidebar
from components.theme import inject_saas_theme
from state import clear_session, get_client, init_session_state, is_authenticated

st.set_page_config(
    page_title="LaunchPath — From Idea to First Customers",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    inject_saas_theme()
    init_session_state()

    if not is_authenticated():
        view = st.session_state.get("auth_view", "landing")
        if view == "login":
            render_login_page()
        elif view == "register":
            render_register_page()
        else:
            render_landing_page()
        return

    client = get_client()
    try:
        ventures = client.list_ventures()
        st.session_state["ventures_cache"] = ventures
    except APIClientError as exc:
        if exc.status_code == 401:
            clear_session()
            st.warning("Your session has expired. Please sign in again.")
            st.rerun()
        st.error(exc.message)
        return

    active_venture_detail = None
    active_venture_id = st.session_state.get("active_venture_id")
    if ventures:
        valid_ids = {v["id"] for v in ventures}
        if active_venture_id not in valid_ids:
            active_venture_id = ventures[0]["id"]
            st.session_state["active_venture_id"] = active_venture_id
        try:
            active_venture_detail = client.get_venture(active_venture_id)
        except APIClientError as exc:
            st.error(exc.message)
            return

    render_sidebar(ventures=ventures, active_venture_detail=active_venture_detail)

    active_nav = st.session_state.get("active_nav", "overview")
    if active_nav == "new_venture":
        render_new_venture_page()
    elif not ventures or active_venture_detail is None:
        render_workspace_entry_point()
    elif active_nav == "overview":
        render_founder_dashboard(active_venture_detail)
    elif active_nav == "discovery":
        render_discovery_module(active_venture_detail)
    elif active_nav == "market":
        render_market_module(active_venture_detail)
    elif active_nav == "canvas":
        render_canvas_module(active_venture_detail)
    elif active_nav == "mvp":
        render_mvp_module(active_venture_detail)
    elif active_nav == "gtm":
        render_gtm_module(active_venture_detail)
    elif active_nav == "financials":
        render_financial_module(active_venture_detail)
    elif active_nav == "incubation":
        render_incubation_module(active_venture_detail)
    elif active_nav == "ai_assistant":
        render_ai_assistant_module(active_venture_detail)
    else:
        render_stage_placeholder(active_nav, active_venture_detail)


if __name__ == "__main__":
    main()
