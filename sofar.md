# LaunchPath --- Work So Far

## Project direction

The project is planned as a guided venture-building workspace for
student founders. It follows the early journey from idea exploration to
customer validation, MVP planning, and first-customer acquisition.

## Current concept

LaunchPath will bring the main early-stage startup activities into one
organised workflow:

-   **Problem and customer discovery:** define the problem, target
    users, customer personas, and interview questions.
-   **Market understanding:** map alternatives and competitors, estimate
    the addressable market, and record market assumptions.
-   **Business model:** outline the value proposition, customer
    segments, channels, revenue streams, costs, and pricing.
-   **MVP planning:** identify the core features, prioritise them, and
    define what needs to be tested first.
-   **Go-to-market planning:** choose an initial customer segment,
    channels, messaging, and a first-customer experiment.
-   **Business health:** model basic CAC, LTV, gross margin,
    contribution margin, burn, and runway using clearly labelled
    assumptions.
-   **Incubation progress:** track milestones, blockers, mentor
    feedback, and next actions.

## What has been decided

1.  The product should guide founders through decisions rather than
    simply generate long AI-written reports.
2.  Customer discovery and validation should come before detailed
    scaling or fundraising plans.
3.  Every important conclusion should show whether it comes from a
    customer conversation, external research, a founder assumption, or
    sample data.
4.  The first version should be manageable for one developer and should
    focus on a useful end-to-end founder journey.
5.  The project should demonstrate real execution wherever possible, not
    just a polished interface.
6.  **Technical stack locked for v1:** Python 3.11+, FastAPI (REST API
    and services), Streamlit (multi-page UI), PostgreSQL 16 (relational
    store with SQLAlchemy 2.0 & Alembic), Pandas & NumPy (deterministic
    unit economics, scenario modeling, and MVP scoring), Plotly
    (interactive visualizations), and a provider-agnostic LLM API
    (Socratic coach with anti-fabrication guardrails).

## Completed planning & architecture deliverables

The product definition and technical design phase is complete and
awaiting approval before implementation begins:

-   `docs/PRD.md` — Product Requirements Document, target personas, use
    cases, evidence integrity rules, MVP scope, and explicit non-goals.
-   `docs/USER_JOURNEY.md` — End-to-end 7-stage founder journey, soft
    evidence readiness gates, and mentor review loop.
-   `docs/ARCHITECTURE.md` — FastAPI + Streamlit + PostgreSQL layered
    architecture, Pandas/NumPy modeling engine, guardrailed LLM coach,
    and REST API design.
-   `docs/DATABASE_SCHEMA.md` — Normalized PostgreSQL schema (17 tables
    and strict enums enforcing `evidence_source` provenance and
    `is_synthetic_demo` isolation).
-   `docs/UI_UX_PLAN.md` — Evidence badge system, navigation shell, and
    screen-by-screen wireframes for all 8 application views.
-   `docs/ROADMAP.md` — 6-milestone solo-developer build plan and v1.0
    vs. v1.1/v2.0 feature matrix.

## Completed implementation (Phases 2 & 3)

### Phase 2 — Platform Foundation & Authentication
-   **FastAPI Backend (`backend/app/`):** Modular configuration
    (`pydantic-settings`), PostgreSQL/SQLAlchemy 2.0 connection layer,
    standardized JSON error handling, Argon2 password hashing, JWT
    Bearer session auth (`/api/v1/auth/register`, `/login`, `/logout`,
    `/me`), health check (`/api/v1/health`), and strict user-scoped
    venture isolation.
-   **Database Schema & Migrations (`backend/alembic/`):** All core
    SQLAlchemy 2.0 models created with PostgreSQL migrations
    (`0001_initial_schema` and `0002_phase3_discovery_evidence`) and
    `docker-compose.yml` for PostgreSQL 16 + FastAPI + Streamlit.
-   **Streamlit Frontend (`frontend/`):** Cleanly separated REST client
    (`api_client.py`), Landing page, Login page, Registration page,
    persistent Sidebar navigation with Venture Switcher, Startup
    Workspace entry point, and clearly badged `synthetic_sample` demo
    sandbox.

### Phase 3 — Core Founder Workspace, Customer Discovery & Evidence Management
-   **Startup Workspace:** Full create/edit support for startup name,
    industry, one-liner, business idea, stage, problem definition, and
    overall progress tracking.
-   **Customer Discovery Module (`/api/v1/ventures/{id}/discovery/*` &
    `frontend/components/discovery_views.py`):** Problem & target
    audience definition, customer personas, pain-point documentation,
    non-leading interview question preparation, interview recording &
    notes, feedback categorisation, Pandas-powered recurring problem
    detection (strictly from logged interviews), and hypothesis
    validation tracking with interview links.
-   **Evidence Management:** Every discovery finding carries an explicit
    evidence status (`verified`, `partially_validated`, `assumption`,
    `unverified`), provenance tag, and optional source URL & notes.
-   **Founder Dashboard:** Displays total startups, customer personas,
    interviews completed, key pain points, validation progress %,
    Plotly evidence-status breakdown, startup progress %, and pending
    discovery activities.
### Phase 4 — Market Research, Business Model Canvas & Dashboard Upgrades
-   **Market Research Module (`/api/v1/ventures/{id}/market/*` &
    `frontend/components/market_views.py`):** Industry analysis (trends,
    growth drivers, barriers, opportunities, sources, assumptions),
    customer segment analysis, direct/indirect/workaround competitor
    mapping & comparison table, and deterministic bottom-up TAM/SAM/SOM
    estimation with Plotly funnel (never fabricating market figures).
-   **Interactive 9-Block Business Model Canvas
    (`/api/v1/ventures/{id}/canvas/*` &
    `frontend/components/canvas_views.py`):** Full add/edit/delete across
    all 9 sections, per-item evidence status & source notes, completeness
    tracking (`X/9`), and unvalidated-assumption filtering.
-   **Database Migration (`0003_phase4_market_canvas`):** Added
    `industry_analyses` and `market_segments` tables and enriched
    `competitors`, `market_sizings`, and `canvas_items` with evidence
    status and research source fields.
-   **Upgraded Founder Dashboard:** Displays Competitor Landscape
    (bar chart + table), Market Opportunity (TAM/SAM/SOM funnel),
    Business Model Completeness (`X/9`), Key Market Insights, and
    Unvalidated Assumptions table alongside Discovery KPIs.
### Phase 5 — MVP Planner, Go-To-Market & Customer Acquisition Experiments
-   **MVP Planner (`/api/v1/ventures/{id}/mvp/*` &
    `frontend/components/mvp_views.py`):** MVP definition, product
    features with descriptions, MoSCoW priorities, effort/impact scores,
    dependencies, development status (`backlog`, `in_progress`,
    `in_review`, `done`), Pandas Impact-vs-Effort prioritisation matrix
    (Quick Win / Major Bet / Fill-In / Defer), and scope creep warnings.
-   **Go-To-Market Planner & Acquisition Experiments
    (`/api/v1/ventures/{id}/gtm/*` &
    `frontend/components/gtm_views.py`):** Structured 8-part GTM
    strategy plus acquisition experiments tracking objective, audience,
    channel, budget, expected/actual outcomes, learnings, and full
    6-stage funnel (`Awareness → Interest → Leads → Qualified Leads →
    Conversion → Retention`) with Pandas channel performance analytics.
-   **Database Migration (`0004_phase5_mvp_gtm`):** Added
    `mvp_definitions` table, `feature_dev_status_enum`, and enriched
    `mvp_features`, `gtm_plans`, and `gtm_experiments`.
-   **Upgraded Founder Dashboard:** Displays MVP completion %, feature
    priority bar chart, acquisition experiment status counts, leads &
    conversions, and channel performance table (strictly from logged
    actuals, with clear `synthetic_sample` labels on demo ventures).
### Phase 6 — Financial Planning & Unit Economics
-   **Deterministic Pandas/NumPy Engine (`backend/app/services/financial_service.py`):**
    Calculates CAC, LTV, LTV:CAC, ARPU, retention/churn, CAC payback,
    Gross Profit/Margin, Contribution Margin, Break-Even point, Monthly
    Burn, Cash Runway, Initial Capital Requirements, and 12-month
    Revenue/Expense/Cash forecasts across **Optimistic**, **Base**, and
    **Conservative** scenarios.
-   **Interactive Streamlit UI (`frontend/components/financial_views.py`):**
    Dynamic assumption controls + 6 Plotly visualizations (Revenue
    projections, Expense projections, Break-even trajectory, CAC vs LTV,
    Cash runway, Scenario comparisons), explicit formula documentation,
    and prominent hypothetical-projection disclaimers.

### Phase 7 — AI Venture Assistant & Incubation Management
-   **Guardrailed AI Venture Assistant (`/api/v1/ventures/{id}/ai/*` &
    `frontend/components/ai_assistant_views.py`):** 10 structured
    coaching actions referencing privacy-sanitized venture context
    (stripping owner email and non-consented quotes), separating
    `facts_referenced`, `assumptions_flagged`, `missing_information`,
    and `recommendations`, supporting `openai`, `gemini`, and grounded
    `mock` modes with resilient error handling and `ai_coach_logs`.
-   **Incubation Management (`/api/v1/ventures/{id}/incubation/*` &
    `frontend/components/incubation_views.py`):** 30/60/90-day milestone
    planner, founder task tracker, startup blockers, mentor feedback
    logs, auto-initialized fundraising readiness checklist, and 1-click
    evidence-based Venture Brief Markdown export.
-   **Database Migration (`0005_phase6_7_finance_incubation`):** Added
    `founder_tasks`, `startup_blockers`, `fundraising_checklist_items`,
    and enriched `financial_assumptions`.
-   **Overall Founder Dashboard:** Unified progress overview showing
    validation status, MVP progress, customer acquisition, projected
    financial health, upcoming milestones, open blockers, fundraising
    readiness, and important recommendations.
### Phase 8 — Final QA, Security, Performance, Deployment & Portfolio Presentation
-   **Security & Performance Hardening:** Scanned entire codebase (0
    hardcoded secrets), added production JWT secret & `DEBUG=false`
    validation in `config.py`, and implemented SQLAlchemy eager loading
    (`get_owned_venture_full` with `joinedload`/`selectinload`) to
    eliminate N+1 queries on Dashboard, AI Coach, and Brief Export.
-   **Deployment & DevOps:** Created `.dockerignore`,
    `docker-compose.prod.yml`, and `docs/DEPLOYMENT.md`.
-   **Portfolio Presentation:** Upgraded `README.md` (with Mermaid
    architecture diagram, full feature overview, DB design, setup, and
    testing) and authored `docs/FINAL_PROJECT_REPORT.md`.
-   **Final Automated Verification:** **30 passing `pytest` tests**
    covering all 8 phases (including JWT tampering, cross-tenant
    isolation across all 11 protected route groups, invalid 422 inputs,
    cascade deletion integrity, larger dataset analytics, financial edge
    cases, AI privacy redaction, and LLM failure handling) + Streamlit
    import check + offline PostgreSQL Alembic verification across
    migrations `0001` through `0005`.

### GitHub, Streamlit Cloud & UI Polish
-   **Centralised Design System & Component Primitives:** Replaced
    ad-hoc styles with a single-source-of-truth token file
    (`frontend/theme.py`) defining exact colour, typography (Inter),
    4px spacing, radius, shadow, layout, and Plotly chart tokens;
    aligned `.streamlit/config.toml`; created reusable components in
    `frontend/components/common/ui.py` (`TopNavigation`, `HeroSection`,
    `WorkflowOverview`, `WelcomeHeader`, `KPIGrid`, `StatusBadge`,
    `EmptyState`, `AnalyticsChart`, `FunnelChart`, etc.); and refactored
    all frontend views to eliminate hardcoded hex colours.
-   **Streamlit Community Cloud & GitHub Readiness:** Created root
    `requirements.txt`, `.streamlit/secrets.toml.example`, comprehensive
    `.gitignore`, and `.github/workflows/ci.yml` (syntax check, 30
    pytest tests, and Alembic PostgreSQL offline SQL check).
-   **Developer-Written README:** Rewrote `README.md` with all 15
    sections in a natural, transparent style without exaggerated claims
    or fabricated screenshots.
-   **Repository Maintenance & Hygiene Pass:** Audited all 118
    Git-tracked files (zero secrets or cache artefacts tracked),
    verified all 15 backend and 5 frontend dependencies are actively
    used, removed dead Phase 2 placeholder code (`STAGE_METADATA`,
    `render_stage_placeholder`) and an unused test import
    (`get_settings`), and validated Docker Compose YAML, GitHub Actions
    CI YAML, and Streamlit TOML configurations.
-   **Final Verification:** 30/30 `pytest` tests passing, Python
    `compileall` passing, Streamlit `AppTest` landing-page render
    passing with zero exceptions, and Alembic PostgreSQL offline SQL
    check passing across all 5 migrations.

## What is not completed yet (Real-World Validation)

This document records actual completed work only and does not claim real
customers, revenue, product-market fit, or live external integrations:

-   Live deployment and execution against a running PostgreSQL 16
    instance (ready via `docker-compose.yml` / `docker-compose.prod.yml`;
    not installed on this local machine).
-   Real customer discovery interviews (10–15 student founders) and
    documented findings for LaunchPath itself.
-   Live landing page acquisition experiment and real user activation /
    feedback results.
-   Evidence-backed pitch deck and live pilot demo.

## Evidence standard

Use real customer conversations and real experiment results where
available. If a dataset or example is simulated, label it as synthetic.
Do not claim product-market fit, paying customers, revenue, or
fundraising unless there is evidence to support the claim.
