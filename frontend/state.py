"""Session state helpers for Streamlit authentication and workspace routing."""

from typing import Any

import streamlit as st

from api_client import LaunchPathClient


def init_session_state() -> None:
    """Initialize required session_state keys once per browser session."""
    defaults: dict[str, Any] = {
        "access_token": None,
        "user": None,
        "auth_view": "landing",  # landing | login | register
        "active_nav": "overview",  # overview | new_venture | discovery | market | canvas | mvp | gtm | financials | incubation
        "active_venture_id": None,
        "ventures_cache": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def is_authenticated() -> bool:
    return bool(st.session_state.get("access_token") and st.session_state.get("user"))


def set_authenticated_session(token_response: dict[str, Any]) -> None:
    st.session_state["access_token"] = token_response["access_token"]
    st.session_state["user"] = token_response["user"]
    st.session_state["active_nav"] = "overview"
    st.session_state["active_venture_id"] = None
    st.session_state["ventures_cache"] = []


def clear_session() -> None:
    st.session_state["access_token"] = None
    st.session_state["user"] = None
    st.session_state["auth_view"] = "landing"
    st.session_state["active_nav"] = "overview"
    st.session_state["active_venture_id"] = None
    st.session_state["ventures_cache"] = []


def get_client() -> LaunchPathClient:
    return LaunchPathClient(token=st.session_state.get("access_token"))
