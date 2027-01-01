"""Unauthenticated views: Landing Page, Sign In, and Registration using central design system."""

import streamlit as st

from api_client import APIClientError, LaunchPathClient
from components.common import (
    AppFooter,
    HeroSection,
    TopNavigation,
    WorkflowOverview,
    WorkflowStageCard,
)
from state import set_authenticated_session


def render_landing_page() -> None:
    """Clean SaaS landing page built with reusable design-system components."""
    TopNavigation()

    hero_left, hero_right = st.columns([1.35, 1], gap="large")
    with hero_left:
        HeroSection()
    with hero_right:
        WorkflowOverview()

    st.divider()
    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        WorkflowStageCard(
            "Separate Evidence from Guesses",
            "Every claim is labelled Verified, Partially Validated, Assumption, or Unverified, "
            "so you always know what has been tested with real users.",
        )
    with c2:
        WorkflowStageCard(
            "Decide What to Build Next",
            "Link MVP features to customer hypotheses, compare channels with real funnel counts, "
            "and stress-test pricing before writing months of code.",
        )
    with c3:
        WorkflowStageCard(
            "Walk Into Mentor Reviews Prepared",
            "Export a concise Venture Brief summarizing your interviews, assumptions, "
            "financial scenarios, and 30/60/90-day milestones in one click.",
        )
    AppFooter()


def render_login_page() -> None:
    """Clean founder sign-in page."""
    TopNavigation()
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

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Create an account", use_container_width=True):
                st.session_state["auth_view"] = "register"
                st.rerun()
        with b2:
            if st.button("Back to Home", use_container_width=True):
                st.session_state["auth_view"] = "landing"
                st.rerun()
    AppFooter()


def render_register_page() -> None:
    """Founder registration view with clear validation messages."""
    TopNavigation()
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

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Already have an account? Sign in", use_container_width=True):
                st.session_state["auth_view"] = "login"
                st.rerun()
        with b2:
            if st.button("Back to Home", use_container_width=True):
                st.session_state["auth_view"] = "landing"
                st.rerun()
    AppFooter()
