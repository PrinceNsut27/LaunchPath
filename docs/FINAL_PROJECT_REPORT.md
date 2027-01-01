# LaunchPath — Final Project Report

**Version:** 1.0 (MVP Software Complete)  
**Stack:** Python 3.11+, FastAPI, Streamlit, PostgreSQL 16, Pandas, NumPy, Plotly, LLM API  

---

## 1. What Was Built

**LaunchPath** is a complete, full-stack venture-building workspace engineered for student founders and early-stage teams. Across Phases 1 through 8, the project delivered:

- **Modular FastAPI Backend (`backend/app/`):** Cleanly separated routers, Pydantic v2 validation schemas, deterministic Pandas/NumPy analytics services, Argon2 + JWT authentication, owner-scoped multi-tenant isolation, eager-loaded SQLAlchemy 2.0 queries (`get_owned_venture_full`), and standardized JSON error handling.
- **Normalized PostgreSQL 16 Schema (`backend/alembic/`):** 25 relational tables and strict enums managed via 5 sequential Alembic migrations (`0001_initial_schema` through `0005_phase6_7_finance_incubation`), enforcing `evidence_status` and `evidence_source` provenance at the database level.
- **Thin Streamlit + Plotly Frontend (`frontend/`):** Landing, Login, Registration, persistent Sidebar with Venture Switcher, a unified Founder Dashboard, all 7 guided venture-building stages (Customer Discovery, Market Research, 9-Block Business Model Canvas, MVP Planner, Go-To-Market & 6-Stage Acquisition Experiments, Financial Planning & 3-Scenario Unit Economics, and Incubation Management + Venture Brief Export), plus a dedicated AI Venture Assistant.
- **Guardrailed AI Venture Assistant:** 10 structured coaching actions reading only a privacy-sanitized venture context (redacting owner email and unconsented quotes), separating verified facts from assumptions, never inventing feedback or market stats, supporting `openai`, `gemini`, and deterministic `mock` modes with resilient HTTP failure handling and audit logging.
- **Production & QA Readiness:** Docker Compose dev & production overrides, `.dockerignore`, deployment guide, and a **30-test automated `pytest` suite** verifying functionality, math edge cases, privacy, security, cascade integrity, and scale.

---

## 2. Why It Was Built

Early-stage student founders rarely fail because they cannot write code or build slide decks—they fail because they build solutions to unvalidated problems, confuse assumptions with facts, overscope their MVP, and ignore basic unit economics. Existing tools either scatter notes across generic docs or use LLMs to generate polished fiction. LaunchPath was built to enforce **evidence discipline** and **sequential decision-making** in a single practical workspace.

---

## 3. Key Product Decisions

1. **Evidence Provenance as a First-Class Data Model:** Every discovery finding, market estimate, canvas block, and financial input carries an explicit `evidence_status` (`verified`, `partially_validated`, `assumption`, `unverified`) and `evidence_source`. Synthetic demonstration data is isolated under `is_synthetic_demo=True` and visually badged `synthetic_sample` across every screen and exported brief.
2. **Soft Readiness Gates Instead of Hard Locks:** Founders are never artificially blocked from exploring unit economics or MVP scope early, but the UI clearly surfaces missing discovery evidence (Red/Amber/Green stage indicators and unvalidated assumption lists).
3. **Deterministic Math + Socratic AI:** All unit economics (CAC, LTV, Gross/Contribution Margin, Break-Even, Burn, Runway, 3-Scenario sensitivity), MVP Impact-vs-Effort scoring, recurring pain aggregation, and 6-stage funnel rates are computed deterministically with Pandas and NumPy. The LLM is reserved strictly for Socratic coaching and structured critique.
4. **Honest Empty States (`NULL` vs. `0`):** Acquisition experiment funnel columns default to `NULL` until real numbers are logged, preventing fake conversion charts or inflated traction claims.

---

## 4. Technical Challenges & Solutions

- **Preventing N+1 Queries on the Unified Dashboard:** Because the Founder Dashboard, AI Assistant, and Venture Brief Exporter aggregate data across 20+ child relationships, naive lazy loading would trigger dozens of queries per page load. Implemented `get_owned_venture_full` using SQLAlchemy `joinedload` (1:1 relations) and `selectinload` (1:many collections) to load full venture state efficiently.
- **Portable PostgreSQL Schema + Fast Local Testing:** Used SQLAlchemy 2.0's `ARRAY(Text).with_variant(JSON, "sqlite")` and standard `Uuid` types so production runs natively on PostgreSQL 16 (`psycopg` v3) while automated `pytest` suites execute cleanly in seconds against in-memory SQLite when PostgreSQL is unavailable locally.
- **AI Privacy & Failure Resilience:** Enforced a dedicated `build_sanitized_venture_context()` boundary that excludes user email, password hashes, and any interview quote where `quote_consent=False`. External LLM calls enforce strict timeouts and map HTTP/network errors to structured `502`/`503` responses without exposing API keys.
- **Financial Edge Cases:** Handled `churn_rate = 0` (graceful 36-month lifetime cap to avoid division by zero), `CAC = 0`, and negative contribution margin (`COGS > ARPU`, returning `breakeven_customers = None`).

---

## 5. Business Relevance

LaunchPath directly models the operational toolkit of a university entrepreneurship lab or pre-seed accelerator:
- Translates customer discovery methodology (Mom Test, hypothesis testing, pain severity) into structured records.
- Bridges qualitative research with quantitative business decisions (bottom-up TAM/SAM/SOM, Impact-vs-Effort MVP scoping, 6-stage acquisition funnels, and 3-scenario unit economics).
- Produces an auditable, mentor-ready **Venture Brief** that makes incubator check-ins faster and more grounded.

---

## 6. Honest Limitations (Current State)

In strict adherence to LaunchPath's evidence standard, the following limitations are explicitly stated:
- **No Real Customers, Revenue, or Product-Market Fit Claimed:** LaunchPath is currently a completed, tested software MVP. Real-world customer discovery interviews (10–15 student founders) and a live campus acquisition pilot have **not yet been conducted**.
- **Local PostgreSQL Verification:** PostgreSQL 16 and Docker were not installed on the development machine where tests were executed; automated tests ran against SQLite in-memory, and PostgreSQL compatibility was verified via Alembic's offline PostgreSQL DDL generator (`alembic upgrade head --sql` across all 5 migrations). Live execution against a running PostgreSQL 16 container should be verified as the first deployment step.
- **Single-Founder Scope in v1:** Multi-user co-founder collaboration and live third-party integrations (Stripe, GA4, Notion) were intentionally deferred to v2 to keep v1 focused and maintainable.

---

## 7. Future Scope

1. **Real-World Pilot:** Deploy via Docker Compose + PostgreSQL 16, run a simple landing page / campus cohort pilot with 10–15 student founders, and log actual activation and usability feedback.
2. **Co-Founder & Mentor Portal (v2):** Role-based access so co-founders can collaborate and campus mentors can leave inline feedback directly on a venture workspace.
3. **Incubator Cohort Analytics:** Aggregated readiness dashboard for accelerator directors overseeing 20+ student teams.
4. **Live Experiment Webhooks & PDF Export:** Optional webhook ingestion for landing page sign-ups and styled PDF Venture Brief / pitch-deck outline generation.
