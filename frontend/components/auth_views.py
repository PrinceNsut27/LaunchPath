"""Unauthenticated views: Landing Page, Sign In, and Registration."""

import streamlit as st

from api_client import APIClientError, LaunchPathClient
from state import set_authenticated_session


def _render_top_nav() -> None:
    col_brand, col_spacer, col_login, col_register = st.columns([3, 3.2, 1.2, 1.5])
    with col_brand:
        st.markdown(
            "<div style='font-size:1.25rem;font-weight:700;color:#0F172A;padding-top:4px;'>"
            "LaunchPath <span style='font-weight:400;color:#64748B;font-size:0.95rem;'>"
            "· From Idea to First Customers</span></div>",
            unsafe_allow_html=True,
        )
    with col_login:
        if st.button("Sign In", use_container_width=True, key="top_nav_login"):
            st.session_state["auth_view"] = "login"
            st.rerun()
    with col_register:
        if st.button("Create Account", type="primary", use_container_width=True, key="top_nav_register"):
            st.session_state["auth_view"] = "register"
            st.rerun()
    st.divider()


def render_landing_page() -> None:
    """Clean SaaS landing page written in a calm, practical tone."""
    _render_top_nav()

    hero_left, hero_right = st.columns([1.35, 1], gap="large")
    with hero_left:
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        st.title("Move from an early startup idea to your first customers.")
        st.markdown(
            "LaunchPath is a structured workspace for student founders and early-stage teams. "
            "It keeps customer interviews, market research, business model assumptions, MVP priorities, "
            "acquisition experiments, and basic unit economics in one place—while clearly separating "
            "real customer evidence from unvalidated assumptions."
        )
        st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
        cta1, cta2, _ = st.columns([1.2, 1.2, 1])
        with cta1:
            if st.button("Start a Workspace", type="primary", use_container_width=True):
                st.session_state["auth_view"] = "register"
                st.rerun()
        with cta2:
            if st.button("Sign In", use_container_width=True):
                st.session_state["auth_view"] = "login"
                st.rerun()

    with hero_right:
        with st.container(border=True):
            st.markdown("#### Guided 7-Stage Workflow")
            st.markdown(
                """
                1. **Customer Discovery** — Problem definition, personas, pain points, and interview notes.
                2. **Market Research** — Industry trends, competitors, and bottom-up TAM / SAM / SOM.
                3. **Business Model Canvas** — All 9 building blocks tagged by evidence status.
                4. **MVP Planner** — Feature backlog with an Impact vs. Effort prioritisation matrix.
                5. **Go-To-Market & Experiments** — Acquisition channels and a 6-stage funnel tracker.
                6. **Unit Economics** — Editable CAC, LTV, burn, runway, and 3-scenario projections.
                7. **Incubation & Venture Brief** — 30/60/90 milestones, blockers, mentor notes, and export.
                """
            )

    st.divider()
    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        with st.container(border=True):
            st.markdown("#### Separate Evidence from Guesses")
            st.write(
                "Every claim is labelled Verified, Partially Validated, Assumption, or Unverified, "
                "so you always know what has been tested with real users."
            )
    with c2:
        with st.container(border=True):
            st.markdown("#### Decide What to Build Next")
            st.write(
                "Link MVP features to customer hypotheses, compare channels with real funnel counts, "
                "and stress-test pricing before writing months of code."
            )
    with c3:
        with st.container(border=True):
            st.markdown("#### Walk Into Mentor Reviews Prepared")
            st.write(
                "Export a concise Venture Brief summarizing your interviews, assumptions, "
                "financial scenarios, and 30/60/90-day milestones in one click."
            )


def render_login_page() -> None:
    """Clean founder sign-in page."""
    _render_top_nav()
    _, center, _ = st.columns([1, 1.35, 1])
    with center:
        with st.container(border=True):
            st.subheader("Sign in to LaunchPath")
            st.caption("Continue working on your startup workspaces and validation notes.")

            with st.form("login_form"):
                email = st.text_input("Email address", placeholder="name@university.edu")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign In", type="primary", use_container_width=True)

            if submitted:
                if not email.strip() or not password:
                    st.error("Please enter both your email address and password.")
                else:
                    client = LaunchPathClient()
                    try:
                        token_data = client.login(email=email.strip(), password=password)
                        set_authenticated_session(token_data)
                        st.rerun()
                    except APIClientError as exc:
                        st.error(exc.message)

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Create an account", use_container_width=True):
                st.session_state["auth_view"] = "register"
                st.rerun()
        with b2:
            if st.button("Back to Home", use_container_width=True):
                st.session_state["auth_view"] = "landing"
                st.rerun()


def render_register_page() -> None:
    """Founder registration view with clear validation messages."""
    _render_top_nav()
    _, center, _ = st.columns([1, 1.35, 1])
    with center:
        with st.container(border=True):
            st.subheader("Create your LaunchPath account")
            st.caption("Set up a workspace to organize customer discovery and product planning.")

            with st.form("register_form"):
                full_name = st.text_input("Full name", placeholder="e.g., Maya Patel")
                email = st.text_input("Email address", placeholder="maya@university.edu")
                affiliation = st.text_input(
                    "University or Incubator (optional)",
                    placeholder="e.g., Campus Entrepreneurship Cell",
                )
                password = st.text_input(
                    "Password",
                    type="password",
                    help="At least 8 characters, including one letter and one number.",
                )
                confirm_password = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button(
                    "Create Account", type="primary", use_container_width=True
                )

            if submitted:
                if len(full_name.strip()) < 2:
                    st.error("Please enter your full name (at least 2 characters).")
                elif not email.strip() or "@" not in email:
                    st.error("Please enter a valid email address.")
                elif len(password) < 8:
                    st.error("Password must be at least 8 characters long.")
                elif password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    client = LaunchPathClient()
                    try:
                        token_data = client.register(
                            email=email.strip(),
                            password=password,
                            full_name=full_name.strip(),
                            affiliation=affiliation.strip() or None,
                        )
                        set_authenticated_session(token_data)
                        st.rerun()
                    except APIClientError as exc:
                        if exc.details:
                            for item in exc.details:
                                st.error(f"{item.get('field', 'Input')}: {item.get('message')}")
                        else:
                            st.error(exc.message)

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        with b1:
            if st.button("Already have an account? Sign in", use_container_width=True):
                st.session_state["auth_view"] = "login"
                st.rerun()
        with b2:
            if st.button("Back to Home", use_container_width=True):
                st.session_state["auth_view"] = "landing"
                st.rerun()
