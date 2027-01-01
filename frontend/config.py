"""Frontend configuration loaded from Streamlit secrets or environment variables."""

import os

from dotenv import load_dotenv

load_dotenv()


def _get_setting(key: str, default: str) -> str:
    """Read setting from st.secrets (Streamlit Cloud) first, then environment variables."""
    try:
        import streamlit as st

        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.getenv(key, default)


API_BASE_URL: str = _get_setting("API_BASE_URL", "http://localhost:8000/api/v1").rstrip("/")
REQUEST_TIMEOUT_SECONDS: float = float(_get_setting("API_TIMEOUT_SECONDS", "15.0"))
