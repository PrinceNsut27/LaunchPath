# LaunchPath — Development Roadmap

**Version:** 1.0  
**Execution Model:** Solo Developer, Iterative Vertical Slices  
**Alignment:** Maps directly to the 6 phases in `task.md`  

---

## 1. Strategic Approach

LaunchPath is scoped so a single developer can build, test, and ship a genuinely useful **Version 1.0 (MVP)** without getting trapped in premature infrastructure or feature bloat. Each milestone delivers a testable vertical slice (Database -> FastAPI -> Streamlit UI -> Tests) so the application stays runnable end-to-end at every checkpoint.

---

## 2. Engineering & Product Build Roadmap

### Milestone 0: Architecture & Product Definition (Current — Complete Pending Approval)
- **Deliverables:** `docs/PRD.md`, `docs/USER_JOURNEY.md`, `docs/ARCHITECTURE.md`, `docs/DATABASE_SCHEMA.md`, `docs/UI_UX_PLAN.md`, `docs/ROADMAP.md`.
- **Gate:** Founder/user approval before writing application code.

---

### Milestone 1: Core Platform & Workspace Foundation (Week 1)
- **Goal:** Working Dockerized stack (PostgreSQL + FastAPI + Streamlit) with Auth, Venture CRUD, and the Synthetic Demo seeder.
- **Key Tasks:**
  - Initialize `backend/`, `frontend/`, `tests/`, `.env.example`, and `docker-compose.yml`.
  - Implement SQLAlchemy 2.0 models and initial Alembic migration for all tables in `DATABASE_SCHEMA.md`.
  - Build FastAPI Auth (`/auth/register`, `/auth/login`, `/auth/me`) with Argon2 hashing and JWT.
  - Build Venture CRUD (`/ventures`) and `seed_demo.py` (creates a clearly tagged `synthetic_sample` venture).
  - Build Streamlit shell (`app.py`, `api_client.py`, `sidebar.py`, `badges.py`) and `01_Overview.py` skeleton.
- **Exit Criteria:** A user can register, log in, create a venture or launch the labeled Demo Venture, and see the sidebar navigation.

---

### Milestone 2: Discovery & Market Intelligence Modules (Week 2)
- **Goal:** Complete Stages 1 and 2 with full evidence linking and market sizing visuals.
- **Key Tasks:**
  - FastAPI routers & schemas for Problem Statement, Customer Personas, Hypotheses, Customer Interviews, and Hypothesis-Interview Links.
  - FastAPI routers for Competitors and Bottom-Up Market Sizing (`tam_usd`, `sam_usd`, `som_usd`).
  - Streamlit pages: `02_Discovery.py` (with pain severity Plotly chart) and `03_Market.py` (with TAM/SAM/SOM Plotly funnel).
  - Unit & integration tests for interview-to-hypothesis evidence linking.
- **Exit Criteria:** Founder can log real interviews, link them to hypotheses, map competitors, and compute bottom-up TAM/SAM/SOM with provenance tags.

---

### Milestone 3: Business Model Canvas & MVP Prioritization (Week 3)
- **Goal:** Complete Stages 3 and 4 with Pandas prioritization and scope guardrails.
- **Key Tasks:**
  - FastAPI routers for 9-block Business Model Canvas (`canvas_items`) and MVP Features (`mvp_features`).
  - Build `mvp_scoring.py` (Pandas priority score, scope creep warning if `Must` > 5, ungrounded feature detection).
  - Streamlit pages: `04_Business_Model.py` (3x3 evidence-colored canvas with assumption filter) and `05_MVP_Scope.py` (Plotly Effort-vs-Impact quadrant).
- **Exit Criteria:** Founder can map their business model, prioritize MVP features linked to customer pains, and spot unvalidated assumptions.

---

### Milestone 4: GTM Experiments & Unit Economics Engine (Week 4)
- **Goal:** Complete Stages 5 and 6 with deterministic Pandas/NumPy financial modeling and Plotly scenario charts.
- **Key Tasks:**
  - FastAPI routers for GTM Plan and GTM Experiments (enforcing `NULL` vs `0` for unrun tests).
  - Build `unit_economics.py` (Pandas/NumPy engine for Gross Margin, Contribution Margin, LTV, LTV:CAC, Payback, 12-month cash runway, and Downside/Base/Best scenarios).
  - Streamlit pages: `06_GTM_Experiments.py` (real conversion funnel) and `07_Unit_Economics.py` (interactive assumption controls + Plotly runway & scenario charts).
  - Comprehensive unit tests for all financial edge cases (zero churn, zero CAC, negative margin).
- **Exit Criteria:** Founder can plan/log real acquisition experiments and stress-test unit economics across 3 scenarios with every assumption clearly tagged.

---

### Milestone 5: Incubation, AI Coach & Venture Brief Export (Week 5)
- **Goal:** Complete Stage 7, integrate the guardrailed LLM Coach, and ship the one-click Venture Brief export.
- **Key Tasks:**
  - FastAPI routers for 30/60/90 Milestones and Mentor Feedback.
  - Build `readiness.py` (computes Red/Amber/Green stage readiness and overall Evidence Ratio for `01_Overview.py` and sidebar).
  - Build provider-agnostic LLM Coach (`llm/base.py`, `llm/providers.py`, `llm/prompts.py`) with 5 Socratic coaching actions and strict anti-fabrication prompts + `ai_coach_logs` persistence.
  - Build `brief_exporter.py` + `venture_brief.md.j2` for Markdown and printable HTML Venture Brief export.
  - Streamlit page: `08_Milestones_Brief.py` + AI Coach panels wired into Stages 1, 4, and 6.
- **Exit Criteria:** Complete end-to-end founder flow works from idea creation to exporting an evidence-backed Venture Brief.

---

### Milestone 6: Hardening, Real-World Discovery & Pilot Testing (Week 6)
- **Goal:** Validate LaunchPath itself in the real world (aligning with `task.md` Phases 1, 4, and 6).
- **Key Tasks:**
  - Full E2E integration test suite (`pytest`) and manual QA across every screen and empty state.
  - Write clean `README.md` with setup instructions, architecture overview, and screenshots.
  - Conduct real discovery conversations / pilot sessions with 10–15 student founders (logging real findings separately from synthetic data).
  - Run a focused acquisition/pilot experiment (simple landing page or campus founder group invite), record real feedback and activation results, and fix top usability friction points.
- **Exit Criteria:** Verified v1.0 release + honest pilot experiment report (with real results or explicit note if pilot is pending).

---

## 3. MVP (v1.0) vs. Future Enhancements (v1.1 / v2.0)

| Capability | v1.0 (MVP) | v1.1 (Fast Follow) | v2.0 (Scale) |
|------------|------------|--------------------|--------------|
| Single-founder auth & multi-venture workspace | Included | — | — |
| Synthetic Demo Venture (clearly labeled) | Included | — | — |
| 7 Guided Modules + Evidence Provenance Tags | Included | — | — |
| Pandas/NumPy Unit Economics & 3-Scenario Plotly | Included | Custom scenario sliders | Multi-product / cohort P&L |
| Guardrailed LLM Socratic Coach (5 actions) | Included | Interview transcript upload & quote extraction | Custom incubator rubrics |
| Markdown & Printable HTML Venture Brief Export | Included | Direct PDF export | Slide-deck outline generator |
| Co-founder collaboration & Mentor Portal | Deferred | Read-only share link for mentors | Multi-user RBAC & inline mentor comments |
| University Incubator Cohort Dashboard | Deferred | — | Batch readiness tracking across 20+ teams |
| External Integrations (Analytics / Forms) | Deferred | Webhook to log waitlist sign-ups | Stripe / GA4 / Notion sync |

---

## 4. Definition of Done (Per Milestone)

A milestone is only marked complete in `task.md` and `sofar.md` when:
1. Code is implemented, linted, and passes all unit & integration tests.
2. Database migrations apply cleanly from scratch on a fresh PostgreSQL instance.
3. No fabricated data is presented as real anywhere in the UI, API, or docs.
4. End-to-end user flow for the milestone has been manually verified in Streamlit.
