"""Modular, SaaS-grade homepage components built strictly on frontend/theme.py tokens."""

import streamlit as st

import theme

# Clean monochrome SVG icons (18x18 stroke icons, Linear/Stripe style)
_ICONS: dict[str, str] = {
    "logo": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20L10 14"/><path d="M14 4h6v6"/><path d="M20 4L10 14"/></svg>',
    "discovery": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>',
    "market": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
    "canvas": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/></svg>',
    "mvp": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "gtm": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
    "finance": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" x2="12" y1="2" y2="22"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "incubation": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" x2="8" y1="13" y2="13"/><line x1="16" x2="8" y1="17" y2="17"/></svg>',
    "shield": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>',
    "cpu": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M15 2v2"/><path d="M15 20v2"/><path d="M2 15h2"/><path d="M20 15h2"/></svg>',
}

WORKFLOW_STAGES: list[tuple[str, str, str, str]] = [
    ("01", "discovery", "Customer Discovery", "Document problems, personas, pain points, and interview notes."),
    ("02", "market", "Market Research", "Map direct and indirect alternatives with bottom-up TAM, SAM, and SOM."),
    ("03", "canvas", "Business Model Canvas", "Structure all 9 building blocks and flag unvalidated assumptions."),
    ("04", "mvp", "MVP Planner", "Prioritise features on an Impact-vs-Effort matrix with scope guardrails."),
    ("05", "gtm", "Go-To-Market & Experiments", "Plan acquisition channels and track a 6-stage conversion funnel."),
    ("06", "finance", "Unit Economics", "Model CAC, LTV, burn, runway, and 3-scenario financial projections."),
    ("07", "incubation", "Incubation & Venture Brief", "Manage 30/60/90 milestones, mentor feedback, and one-click brief export."),
]


def _pill(label: str, color: str) -> str:
    return (
        f'<span style="background:{color}16;color:{color};border:1px solid {color}38;'
        f'padding:2px 9px;border-radius:999px;font-size:{theme.FONT_SIZE_XS};'
        f'font-weight:{theme.FONT_WEIGHT_SEMIBOLD};white-space:nowrap;">{label}</span>'
    )


def TopNavigation() -> None:
    """Clean, balanced SaaS top navigation header."""
    col_brand, _, col_login, col_register = st.columns([3.6, 2.8, 1.15, 1.45], vertical_alignment="center")
    with col_brand:
        st.markdown(
            f"<div style='display:flex;align-items:center;gap:{theme.SPACE_3};'>"
            f"<div style='width:34px;height:34px;border-radius:{theme.RADIUS_MD};"
            f"background:{theme.PRIMARY};color:{theme.SURFACE};display:flex;align-items:center;"
            f"justify-content:center;flex-shrink:0;'>{_ICONS['logo']}</div>"
            f"<div><div style='font-size:{theme.FONT_SIZE_BASE};font-weight:{theme.FONT_WEIGHT_BOLD};"
            f"color:{theme.NAVY};line-height:1.15;'>LaunchPath</div>"
            f"<div style='font-size:{theme.FONT_SIZE_XS};color:{theme.MUTED};line-height:1.2;'>"
            f"From Idea to First Customers</div></div></div>",
            unsafe_allow_html=True,
        )
    with col_login:
        if st.button("Sign In", type="secondary", use_container_width=True, key="top_nav_login"):
            st.session_state["auth_view"] = "login"
            st.rerun()
    with col_register:
        if st.button("Create Account", type="primary", use_container_width=True, key="top_nav_register"):
            st.session_state["auth_view"] = "register"
            st.rerun()
    st.markdown(
        f"<div style='border-bottom:1px solid {theme.BORDER};margin:{theme.SPACE_3} 0 {theme.SPACE_6} 0;'></div>",
        unsafe_allow_html=True,
    )


def HeroSection() -> None:
    """Balanced two-column SaaS hero with strong visual hierarchy and compact product card."""
    left, right = st.columns([1.22, 1.0], gap="large", vertical_alignment="center")

    with left:
        st.markdown(
            "<div class='lp-eyebrow'>Evidence-first venture workspace for student founders</div>"
            "<h1 class='lp-hero-title'>Move from an early idea to your first customers.</h1>"
            "<p class='lp-hero-sub'>"
            "Organise customer interviews, market sizing, business model assumptions, MVP priorities, "
            "acquisition experiments, and unit economics in one structured workspace—keeping real "
            "evidence strictly separate from unvalidated guesses."
            "</p>",
            unsafe_allow_html=True,
        )
        b1, b2, _ = st.columns([1.25, 1.0, 0.9])
        with b1:
            if st.button("Start a Workspace", type="primary", use_container_width=True, key="hero_primary_cta"):
                st.session_state["auth_view"] = "register"
                st.rerun()
        with b2:
            if st.button("Sign In", type="secondary", use_container_width=True, key="hero_secondary_cta"):
                st.session_state["auth_view"] = "login"
                st.rerun()

        st.markdown(
            f"<div style='margin-top:{theme.SPACE_4};display:flex;align-items:center;flex-wrap:wrap;gap:{theme.SPACE_2};'>"
            f"<span style='font-size:{theme.FONT_SIZE_XS};color:{theme.MUTED};'>Evidence tags built in:</span>"
            f"{_pill('Verified', theme.SUCCESS)}"
            f"{_pill('Partially Validated', theme.INFO)}"
            f"{_pill('Assumption', theme.WARNING)}"
            f"{_pill('Unverified', theme.MUTED)}"
            f"</div>",
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            f"""
            <div class="lp-card" style="padding:{theme.SPACE_5};">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:{theme.SPACE_4};">
                    <div>
                        <div style="font-size:{theme.FONT_SIZE_XS};color:{theme.MUTED};font-weight:{theme.FONT_WEIGHT_MEDIUM};">SAMPLE WORKSPACE SNAPSHOT</div>
                        <div style="font-size:{theme.FONT_SIZE_LG};color:{theme.NAVY};font-weight:{theme.FONT_WEIGHT_BOLD};">CampusSplit</div>
                    </div>
                    {_pill("Synthetic Demo", theme.MUTED)}
                </div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:{theme.SPACE_3};margin-bottom:{theme.SPACE_4};">
                    <div class="lp-kpi-box">
                        <div class="lp-kpi-label">Current Stage</div>
                        <div class="lp-kpi-val" style="font-size:16px;">Discovery</div>
                    </div>
                    <div class="lp-kpi-box">
                        <div class="lp-kpi-label">Interviews Logged</div>
                        <div class="lp-kpi-val" style="font-size:16px;">1 / 5 target</div>
                    </div>
                    <div class="lp-kpi-box">
                        <div class="lp-kpi-label">Business Model</div>
                        <div class="lp-kpi-val" style="font-size:16px;">4 / 9 blocks</div>
                    </div>
                    <div class="lp-kpi-box">
                        <div class="lp-kpi-label">MVP Must-Haves</div>
                        <div class="lp-kpi-val" style="font-size:16px;">3 scoped</div>
                    </div>
                </div>
                <div style="background:{theme.PRIMARY}0D;border:1px solid {theme.PRIMARY}28;border-radius:{theme.RADIUS_MD};padding:{theme.SPACE_3};">
                    <div style="font-size:{theme.FONT_SIZE_XS};font-weight:{theme.FONT_WEIGHT_SEMIBOLD};color:{theme.PRIMARY};margin-bottom:2px;">NEXT RECOMMENDED ACTION</div>
                    <div style="font-size:{theme.FONT_SIZE_SM};color:{theme.NAVY};">
                        Log 4 more real customer interviews before locking in v0.1 MVP scope.
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def WorkflowStageCard(step_num: str, icon_key: str, title: str, description: str) -> None:
    """Single structured workflow stage card with icon, step number, title, and 1-line summary."""
    st.markdown(
        f"""
        <div class="lp-card">
            <div class="lp-step-header">
                <div class="lp-icon-box">{_ICONS[icon_key]}</div>
                <span class="lp-step-num">Step {step_num}</span>
            </div>
            <div class="lp-card-title">{title}</div>
            <p class="lp-card-desc">{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def WorkflowSection() -> None:
    """Compact 7-stage visual workflow grid (4 + 3 balanced rows)."""
    st.markdown(
        f"<div style='margin-top:{theme.SPACE_10};'>"
        "<div class='lp-section-kicker'>THE 7-STAGE WORKFLOW</div>"
        "<h2 class='lp-section-title'>Answer the right startup questions in the right order.</h2>"
        "<p class='lp-section-sub'>"
        "Each stage feeds into the next—so your MVP features trace back to logged customer pains, "
        "and your financial projections clearly label which inputs are still assumptions."
        "</p></div>",
        unsafe_allow_html=True,
    )

    row1 = st.columns(4, gap="medium")
    for col, stage in zip(row1, WORKFLOW_STAGES[:4]):
        with col:
            WorkflowStageCard(*stage)

    st.markdown(f"<div style='height:{theme.SPACE_4};'></div>", unsafe_allow_html=True)

    row2 = st.columns(3, gap="medium")
    for col, stage in zip(row2, WORKFLOW_STAGES[4:]):
        with col:
            WorkflowStageCard(*stage)


def ProductPreview() -> None:
    """Realistic browser-framed preview of the actual LaunchPath dashboard using clearly labelled demo data."""
    st.markdown(
        f"<div style='margin-top:{theme.SPACE_12};'>"
        "<div class='lp-section-kicker'>INSIDE THE WORKSPACE</div>"
        "<h2 class='lp-section-title'>One dashboard connecting discovery, MVP scope, and unit economics.</h2>"
        "<p class='lp-section-sub'>"
        "Preview of the built-in CampusSplit sandbox workspace. All figures below are clearly marked "
        "as synthetic sample data so you can explore the layout before logging your own real venture."
        "</p></div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="lp-preview-frame">
            <div class="lp-preview-bar">
                <div style="display:flex;align-items:center;gap:{theme.SPACE_2};">
                    <span style="width:10px;height:10px;border-radius:50%;background:{theme.BORDER};display:inline-block;"></span>
                    <span style="width:10px;height:10px;border-radius:50%;background:{theme.BORDER};display:inline-block;"></span>
                    <span style="width:10px;height:10px;border-radius:50%;background:{theme.BORDER};display:inline-block;"></span>
                    <span style="margin-left:{theme.SPACE_2};font-size:{theme.FONT_SIZE_XS};font-weight:{theme.FONT_WEIGHT_SEMIBOLD};color:{theme.NAVY};">
                        LaunchPath · Founder Dashboard · CampusSplit
                    </span>
                </div>
                {_pill("Synthetic Sample Data — Not Real Traction", theme.WARNING)}
            </div>
            <div class="lp-preview-body">
                <div class="lp-kpi-grid">
                    <div class="lp-kpi-box">
                        <div class="lp-kpi-label">Venture Progress</div>
                        <div class="lp-kpi-val">42%</div>
                        <div style="height:5px;background:{theme.BORDER};border-radius:999px;margin-top:6px;">
                            <div style="width:42%;height:5px;background:{theme.PRIMARY};border-radius:999px;"></div>
                        </div>
                    </div>
                    <div class="lp-kpi-box">
                        <div class="lp-kpi-label">Startup Stage</div>
                        <div class="lp-kpi-val">Discovery</div>
                        <div style="font-size:{theme.FONT_SIZE_XS};color:{theme.MUTED};margin-top:4px;">1 / 5 interviews logged</div>
                    </div>
                    <div class="lp-kpi-box">
                        <div class="lp-kpi-label">Market Validation</div>
                        <div class="lp-kpi-val" style="font-size:17px;">Bottom-Up Sized</div>
                        <div style="margin-top:4px;">{_pill("Assumption", theme.WARNING)}</div>
                    </div>
                    <div class="lp-kpi-box">
                        <div class="lp-kpi-label">MVP Priorities</div>
                        <div class="lp-kpi-val">3 Must-Have</div>
                        <div style="font-size:{theme.FONT_SIZE_XS};color:{theme.SUCCESS};margin-top:4px;">1 Quick Win in progress</div>
                    </div>
                </div>
                <div class="lp-preview-cols">
                    <div class="lp-subpanel">
                        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:{theme.SPACE_3};">
                            <div style="font-size:{theme.FONT_SIZE_SM};font-weight:{theme.FONT_WEIGHT_SEMIBOLD};color:{theme.NAVY};">Unit Economics (Hypothetical Base Case)</div>
                            {_pill("Projection Only", theme.INFO)}
                        </div>
                        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:{theme.SPACE_2};margin-bottom:{theme.SPACE_3};">
                            <div style="background:{theme.SURFACE};border:1px solid {theme.BORDER};border-radius:{theme.RADIUS_SM};padding:{theme.SPACE_2};">
                                <div style="font-size:11px;color:{theme.MUTED};">ARPU / mo</div>
                                <div style="font-size:15px;font-weight:{theme.FONT_WEIGHT_BOLD};color:{theme.NAVY};">$4.00</div>
                            </div>
                            <div style="background:{theme.SURFACE};border:1px solid {theme.BORDER};border-radius:{theme.RADIUS_SM};padding:{theme.SPACE_2};">
                                <div style="font-size:11px;color:{theme.MUTED};">CAC</div>
                                <div style="font-size:15px;font-weight:{theme.FONT_WEIGHT_BOLD};color:{theme.NAVY};">$8.00</div>
                            </div>
                            <div style="background:{theme.SURFACE};border:1px solid {theme.BORDER};border-radius:{theme.RADIUS_SM};padding:{theme.SPACE_2};">
                                <div style="font-size:11px;color:{theme.MUTED};">LTV : CAC</div>
                                <div style="font-size:15px;font-weight:{theme.FONT_WEIGHT_BOLD};color:{theme.SUCCESS};">5.6x</div>
                            </div>
                        </div>
                        <div style="font-size:{theme.FONT_SIZE_XS};color:{theme.MUTED};">
                            Gross Margin: <strong style="color:{theme.NAVY};">90.0%</strong> ·
                            Monthly Churn: <strong style="color:{theme.NAVY};">8.0%</strong> ·
                            Scenarios: <strong style="color:{theme.NAVY};">Optimistic / Base / Conservative</strong>
                        </div>
                    </div>
                    <div class="lp-subpanel">
                        <div style="font-size:{theme.FONT_SIZE_SM};font-weight:{theme.FONT_WEIGHT_SEMIBOLD};color:{theme.NAVY};margin-bottom:{theme.SPACE_3};">Upcoming 30 / 60 / 90 Milestones</div>
                        <div style="display:flex;flex-direction:column;gap:{theme.SPACE_2};font-size:{theme.FONT_SIZE_SM};">
                            <div style="background:{theme.SURFACE};border:1px solid {theme.BORDER};border-radius:{theme.RADIUS_SM};padding:{theme.SPACE_2} {theme.SPACE_3};display:flex;justify-content:space-between;align-items:center;">
                                <span style="color:{theme.NAVY};"><strong>30-Day:</strong> Log 10 roommate interviews</span>
                                {_pill("In Progress", theme.WARNING)}
                            </div>
                            <div style="background:{theme.SURFACE};border:1px solid {theme.BORDER};border-radius:{theme.RADIUS_SM};padding:{theme.SPACE_2} {theme.SPACE_3};display:flex;justify-content:space-between;align-items:center;">
                                <span style="color:{theme.NAVY};"><strong>60-Day:</strong> Ship recurring bill reminder v0.1</span>
                                {_pill("Planned", theme.MUTED)}
                            </div>
                            <div style="background:{theme.SURFACE};border:1px solid {theme.BORDER};border-radius:{theme.RADIUS_SM};padding:{theme.SPACE_2} {theme.SPACE_3};display:flex;justify-content:space-between;align-items:center;">
                                <span style="color:{theme.NAVY};"><strong>90-Day:</strong> Run campus Discord pilot test</span>
                                {_pill("Planned", theme.MUTED)}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def FeatureSection() -> None:
    """Key platform capabilities in a clean 3-column layout."""
    st.markdown(
        f"<div style='margin-top:{theme.SPACE_12};'>"
        "<div class='lp-section-kicker'>KEY CAPABILITIES</div>"
        "<h2 class='lp-section-title'>Built for evidence discipline, not startup theatre.</h2>"
        "</div>",
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3, gap="medium")
    capabilities = [
        (
            "shield",
            "Explicit Evidence Provenance",
            "Every problem statement, persona, canvas block, and financial input tracks whether it is "
            "Verified, Partially Validated, an Assumption, or Unverified—with attached sources and notes.",
        ),
        (
            "finance",
            "Deterministic Analytics & Scenarios",
            "Pandas and NumPy power recurring-pain detection, Impact-vs-Effort MVP scoring, 6-stage "
            "acquisition funnels, and 3-scenario unit economics without LLM math hallucinations.",
        ),
        (
            "cpu",
            "Guardrailed AI Venture Assistant",
            "10 structured coaching prompts read a privacy-sanitized snapshot of your workspace, "
            "flag weak assumptions, and ask for missing facts instead of inventing traction.",
        ),
    ]
    for col, (icon_key, title, desc) in zip((c1, c2, c3), capabilities):
        with col:
            st.markdown(
                f"""
                <div class="lp-card">
                    <div class="lp-icon-box" style="margin-bottom:{theme.SPACE_3};">{_ICONS[icon_key]}</div>
                    <div class="lp-card-title">{title}</div>
                    <p class="lp-card-desc">{desc}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )


def FounderValueSection() -> None:
    """Practical comparison showing how LaunchPath structures early venture execution."""
    st.markdown(
        f"<div style='margin-top:{theme.SPACE_12};'>"
        "<div class='lp-section-kicker'>HOW LAUNCHPATH HELPS FOUNDERS</div>"
        "<h2 class='lp-section-title'>Replace scattered notes with a traceable decision record.</h2>"
        "</div>",
        unsafe_allow_html=True,
    )
    left, right = st.columns(2, gap="medium")
    with left:
        st.markdown(
            f"""
            <div class="lp-card">
                <div style="font-size:{theme.FONT_SIZE_XS};font-weight:{theme.FONT_WEIGHT_SEMIBOLD};color:{theme.MUTED};text-transform:uppercase;letter-spacing:0.06em;margin-bottom:{theme.SPACE_3};">Without a structured workflow</div>
                <ul style="margin:0;padding-left:18px;color:{theme.TEXT};font-size:{theme.FONT_SIZE_SM};line-height:1.75;">
                    <li>Interview notes sit in random docs without linking back to hypotheses.</li>
                    <li>MVP scope expands before anyone verifies the core customer pain.</li>
                    <li>Market size and pricing guesses get presented alongside real facts.</li>
                    <li>Mentor meetings spend half the hour reconstructing what changed.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            f"""
            <div class="lp-card" style="border-color:{theme.PRIMARY}40;">
                <div style="font-size:{theme.FONT_SIZE_XS};font-weight:{theme.FONT_WEIGHT_SEMIBOLD};color:{theme.PRIMARY};text-transform:uppercase;letter-spacing:0.06em;margin-bottom:{theme.SPACE_3};">Inside LaunchPath</div>
                <ul style="margin:0;padding-left:18px;color:{theme.NAVY};font-size:{theme.FONT_SIZE_SM};line-height:1.75;">
                    <li>Interviews, quotes, and recurring problem tags link directly to hypotheses.</li>
                    <li>Impact-vs-Effort scoring and scope warnings keep v0.1 focused.</li>
                    <li>Every chart and financial scenario separates assumptions from measured results.</li>
                    <li>One-click Venture Brief export gives mentors a clear, honest review packet.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )


def FinalCTA() -> None:
    """Clean, high-contrast closing CTA banner."""
    st.markdown(
        f"""
        <div class="lp-cta-box">
            <div style="font-size:{theme.FONT_SIZE_XS};font-weight:{theme.FONT_WEIGHT_SEMIBOLD};color:{theme.INFO};text-transform:uppercase;letter-spacing:0.08em;margin-bottom:{theme.SPACE_2};">
                GET STARTED
            </div>
            <div style="font-size:{theme.FONT_SIZE_2XL};font-weight:{theme.FONT_WEIGHT_BOLD};color:{theme.SURFACE};letter-spacing:-0.025em;line-height:1.2;margin-bottom:{theme.SPACE_3};">
                Ready to test your startup idea with structure?
            </div>
            <div style="font-size:{theme.FONT_SIZE_BASE};color:{theme.BORDER};max-width:600px;margin-bottom:{theme.SPACE_2};">
                Create a free workspace for your venture or launch the labelled CampusSplit sample
                sandbox to walk through all seven stages in minutes.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(f"<div style='height:{theme.SPACE_3};'></div>", unsafe_allow_html=True)
    c1, c2, _ = st.columns([1.2, 1.0, 2.8])
    with c1:
        if st.button("Create Free Account", type="primary", use_container_width=True, key="final_primary_cta"):
            st.session_state["auth_view"] = "register"
            st.rerun()
    with c2:
        if st.button("Sign In", type="secondary", use_container_width=True, key="final_secondary_cta"):
            st.session_state["auth_view"] = "login"
            st.rerun()


def AppFooter() -> None:
    """Professional SaaS footer."""
    st.markdown(
        f"""
        <div style="border-top:1px solid {theme.BORDER};margin-top:{theme.SPACE_12};padding-top:{theme.SPACE_5};
             display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:{theme.SPACE_3};">
            <div style="font-size:{theme.FONT_SIZE_SM};font-weight:{theme.FONT_WEIGHT_SEMIBOLD};color:{theme.NAVY};">
                LaunchPath <span style="font-weight:{theme.FONT_WEIGHT_NORMAL};color:{theme.MUTED};">· From Idea to First Customers</span>
            </div>
            <div style="font-size:{theme.FONT_SIZE_XS};color:{theme.MUTED};">
                Built with FastAPI, PostgreSQL, Streamlit, Pandas, NumPy &amp; Plotly · For student founders &amp; early-stage teams
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
