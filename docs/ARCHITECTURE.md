# LaunchPath — System Architecture

**Version:** 1.0  
**Stack:** Python 3.11+, FastAPI, Streamlit, PostgreSQL 16, Pandas, NumPy, Plotly, Provider-Agnostic LLM API  

---

## 1. Architectural Goals & Design Principles

1. **Clean Separation of UI and Business Logic:** Streamlit acts purely as a presentation and interaction layer communicating with FastAPI over HTTP/JSON. All persistence, validation, financial modeling, readiness scoring, and LLM orchestration live in FastAPI. This keeps the codebase testable and allows swapping or adding a React/Next.js frontend in v2 without rewriting core logic.
2. **Deterministic Analytics:** All unit economics, scenario modeling, MVP prioritization, and readiness scores are computed deterministically with **Pandas** and **NumPy** inside pure Python service modules—never by an LLM.
3. **Evidence Provenance by Construction:** Every domain schema requires an explicit `evidence_source` enum field (`customer_interview`, `external_research`, `experiment_result`, `founder_assumption`, `synthetic_sample`), enforced at both Pydantic and PostgreSQL levels.
4. **Solo-Developer Simplicity:** Modular monolith backend (FastAPI) + single database (PostgreSQL) + thin UI (Streamlit), runnable locally with one `docker compose up` command.

---

## 2. High-Level System Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend Layer (Streamlit + Plotly)"]
        ST_NAV["Multi-Page Workspace Router"]
        ST_VIEWS["7 Stage Views + Venture Overview"]
        ST_CHARTS["Plotly Visualizations\n(Runway, Sensitivity, Priority Matrix, Funnel)"]
        ST_CLIENT["Typed HTTP API Client (httpx)"]
    end

    subgraph Backend["Backend Layer (FastAPI Modular Monolith)"]
        API["REST API Routers\n(/api/v1/* + Pydantic v2)"]
        AUTH["Auth & Session Middleware\n(JWT + Argon2)"]

        subgraph Services["Domain & Analytical Services"]
            CRUD["Venture & Stage CRUD Services"]
            FIN["Unit Economics & Scenario Engine\n(Pandas + NumPy)"]
            SCORE["MVP Priority & Readiness Scorer\n(Pandas + NumPy)"]
            EXPORT["Venture Brief Export Engine\n(Jinja2 Markdown / HTML)"]
            COACH["AI Coach Service\n(Anti-Fabrication Guardrails)"]
        end

        ORM["SQLAlchemy 2.0 ORM + Alembic"]
    end

    subgraph Data["Persistence & External Services"]
        PG[("PostgreSQL 16\n(Normalized Relational Store)")]
        LLM["External LLM API\n(OpenAI / Gemini / Anthropic)"]
    end

    ST_NAV --> ST_VIEWS
    ST_VIEWS --> ST_CHARTS
    ST_VIEWS --> ST_CLIENT
    ST_CLIENT -- "HTTPS / JSON + Bearer JWT" --> API
    API --> AUTH
    API --> CRUD
    API --> FIN
    API --> SCORE
    API --> EXPORT
    API --> COACH
    CRUD --> ORM
    FIN --> ORM
    SCORE --> ORM
    EXPORT --> ORM
    COACH --> ORM
    ORM --> PG
    COACH -- "HTTPS (Server-Side Key)" --> LLM
```

---

## 3. Proposed Repository Structure

```text
LaunchPath/
├── docs/
│   ├── PRD.md
│   ├── USER_JOURNEY.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   ├── UI_UX_PLAN.md
│   └── ROADMAP.md
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entrypoint, CORS, exception handlers
│   │   ├── config.py                # Pydantic Settings (DB URL, JWT secret, LLM config)
│   │   ├── database.py              # SQLAlchemy 2.0 engine & session dependency
│   │   ├── models/                  # SQLAlchemy ORM models (mirroring DATABASE_SCHEMA.md)
│   │   ├── schemas/                 # Pydantic v2 request/response DTOs
│   │   ├── routers/                 # Versioned API endpoints (/api/v1/...)
│   │   │   ├── auth.py
│   │   │   ├── ventures.py
│   │   │   ├── discovery.py
│   │   │   ├── market.py
│   │   │   ├── canvas.py
│   │   │   ├── mvp.py
│   │   │   ├── gtm.py
│   │   │   ├── financials.py
│   │   │   ├── incubation.py
│   │   │   ├── ai_coach.py
│   │   │   └── export.py
│   │   ├── services/
│   │   │   ├── unit_economics.py    # Pandas/NumPy CAC, LTV, margin, runway, scenarios
│   │   │   ├── mvp_scoring.py       # Pandas/NumPy priority scoring & scope checks
│   │   │   ├── readiness.py         # Evidence ratio & stage readiness calculator
│   │   │   ├── brief_exporter.py    # Jinja2 Markdown/HTML Venture Brief builder
│   │   │   ├── seed_demo.py         # Clearly tagged synthetic_sample demo venture seeder
│   │   │   └── llm/
│   │   │       ├── base.py          # Abstract LLMProvider interface
│   │   │       ├── providers.py     # OpenAI / Gemini / Anthropic adapters
│   │   │       └── prompts.py       # Guardrailed Socratic prompt templates
│   │   └── templates/
│   │       └── venture_brief.md.j2  # Venture Brief export template
│   ├── alembic/                     # Database migrations
│   └── requirements.txt
├── frontend/
│   ├── app.py                       # Streamlit entrypoint & session bootstrap
│   ├── api_client.py                # httpx wrapper for FastAPI calls
│   ├── components/
│   │   ├── badges.py                # Evidence provenance pills & demo banners
│   │   ├── charts.py                # Reusable Plotly chart builders
│   │   └── sidebar.py               # Venture switcher & stage progress sidebar
│   ├── pages/
│   │   ├── 01_Overview.py
│   │   ├── 02_Discovery.py
│   │   ├── 03_Market.py
│   │   ├── 04_Business_Model.py
│   │   ├── 05_MVP_Scope.py
│   │   ├── 06_GTM_Experiments.py
│   │   ├── 07_Unit_Economics.py
│   │   └── 08_Milestones_Brief.py
│   └── requirements.txt
├── tests/
│   ├── unit/                        # Unit economics math, scoring, prompt guardrails
│   └── integration/                 # FastAPI TestClient + ephemeral PostgreSQL
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 4. Core Component Deep-Dive

### 4.1 FastAPI Backend & REST API Design
All endpoints are prefixed with `/api/v1` and protected by JWT Bearer auth (except `/auth/register`, `/auth/login`, `/health`).

| Domain | Key Endpoints |
|--------|---------------|
| **Auth** | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| **Ventures** | `GET /ventures`, `POST /ventures`, `POST /ventures/demo` (creates `synthetic_sample` venture), `GET /ventures/{id}/readiness` |
| **Discovery** | `GET/PUT /ventures/{id}/problem`, `CRUD /ventures/{id}/personas`, `CRUD /ventures/{id}/hypotheses`, `CRUD /ventures/{id}/interviews`, `POST /ventures/{id}/interviews/{iid}/links` |
| **Market** | `CRUD /ventures/{id}/competitors`, `GET/PUT /ventures/{id}/market-sizing` |
| **Canvas** | `CRUD /ventures/{id}/canvas-items` |
| **MVP** | `CRUD /ventures/{id}/features`, `GET /ventures/{id}/features/analysis` (Pandas priority scores + scope warnings) |
| **GTM** | `GET/PUT /ventures/{id}/gtm-plan`, `CRUD /ventures/{id}/experiments` |
| **Financials** | `GET/PUT /ventures/{id}/financials`, `POST /ventures/{id}/financials/simulate` (returns Base/Best/Downside Pandas/NumPy projections) |
| **Incubation** | `CRUD /ventures/{id}/milestones`, `CRUD /ventures/{id}/mentor-feedback` |
| **AI Coach** | `POST /ventures/{id}/ai/{action}` (`challenge-problem`, `interview-guide`, `synthesize-interviews`, `critique-mvp`, `review-economics`) |
| **Export** | `GET /ventures/{id}/export/brief?format=markdown|html` |

### 4.2 Quantitative Engine (Pandas + NumPy)
Implemented as pure, side-effect-free modules in `backend/app/services/`:

- **Unit Economics (`unit_economics.py`):**
  - Inputs: `arpu_monthly`, `cogs_per_user`, `cac`, `monthly_churn_rate`, `fixed_monthly_burn`, `starting_cash`, `monthly_new_customers`.
  - Core Formulas:
    - $\text{Gross Margin} = \frac{\text{ARPU} - \text{COGS}}{\text{ARPU}}$
    - $\text{Contribution Margin / User} = \text{ARPU} - \text{COGS}$
    - $\text{LTV} = \frac{\text{Contribution Margin / User}}{\max(\text{Monthly Churn Rate}, 0.005)}$ (capped gracefully when churn is 0 to prevent division-by-zero)
    - $\text{LTV:CAC} = \frac{\text{LTV}}{\text{CAC}}$
    - $\text{CAC Payback (months)} = \frac{\text{CAC}}{\text{Contribution Margin / User}}$
  - **12-Month Cashflow & Runway Simulation (NumPy/Pandas DataFrame):** Tracks active customers month-over-month ($N_t = N_{t-1}(1 - c) + \text{new}_t$), monthly revenue, COGS, acquisition spend, fixed burn, net cash flow, and ending cash balance.
  - **3-Scenario Sensitivity Matrix:** Automatically computes **Downside** (e.g., +30% CAC, +50% churn, -25% new users), **Base** (founder's inputs), and **Best** (-20% CAC, -25% churn, +25% new users), returning JSON arrays ready for Plotly rendering.

- **MVP Prioritization (`mvp_scoring.py`):**
  - Computes a weighted priority score: $\text{Score} = \frac{(0.5 \times \text{User Value}) + (0.5 \times \text{Validation Learning})}{\text{Build Effort}} \times 20$ (normalized 0–100).
  - Flags scope creep (`Must` features > 5) and ungrounded features (no linked pain/hypothesis).

- **Evidence Readiness (`readiness.py`):**
  - Aggregates counts of evidence-backed records (`customer_interview`, `external_research`, `experiment_result`) vs. `founder_assumption` across all 7 modules to produce per-stage readiness badges (`red`, `amber`, `green`) and an overall Evidence Ratio.

### 4.3 AI Coach Architecture & Anti-Fabrication Guardrails
- **Provider-Agnostic Adapter:** Controlled via `LLM_PROVIDER` (`openai`, `gemini`, `anthropic`, or `mock` for offline tests) and `LLM_API_KEY` in `.env`.
- **Strict System Prompt Guardrails:**
  1. Never invent customer quotes, interview counts, market numbers, or conversion metrics.
  2. When synthesizing interviews, cite exact logged interview IDs/aliases; if fewer than 3 interviews exist, explicitly warn that the sample size is too small for conclusions.
  3. Challenge leading questions and unvalidated assumptions constructively.
- **Auditability:** Every AI request and response is persisted in `ai_coach_logs` with timestamp, module, and token count, and never auto-written into evidence tables without founder approval.

### 4.4 Frontend Architecture (Streamlit + Plotly)
- **Session Management:** Stores JWT access token and active `venture_id` in `st.session_state`.
- **Consistent Layout:** Left sidebar houses the Venture Switcher, 7-stage navigation with color-coded readiness dots, and an active **Synthetic Demo Banner** whenever `venture.is_synthetic_demo == True`.
- **Interactive Charts (Plotly):**
  - Stage 1: Pain Severity distribution & Hypothesis status bar.
  - Stage 2: TAM / SAM / SOM funnel chart.
  - Stage 4: MVP Effort vs. Value/Learning scatter quadrant.
  - Stage 5: Real GTM Experiment conversion funnel (only rendered when `experiment_result` data exists).
  - Stage 6: 12-Month Cash Runway curve (Downside/Base/Best) + Unit Economics waterfall/bar chart.

---

## 5. Security, Reliability & Deployment

- **Authentication & Authorization:** Passwords hashed with Argon2id (`pwdlib`/`passlib`); short-lived JWT tokens signed with HS256. Every `/ventures/{id}/*` route verifies `venture.owner_id == current_user.id` to prevent cross-tenant data access.
- **Input Validation:** Strict Pydantic v2 schemas enforce numeric bounds (e.g., `0 <= churn_rate <= 1`, `pain_score` in `1..5`), valid enums, and non-empty source notes where required.
- **Error Handling:** FastAPI returns structured JSON errors (`code`, `message`, `details`); Streamlit `api_client.py` surfaces clean user-friendly alerts without raw tracebacks.
- **Deployment (Local & Cloud-Ready):**
  - `docker-compose.yml` spins up 3 containers: `db` (`postgres:16-alpine`), `backend` (Uvicorn + FastAPI), and `frontend` (Streamlit).
  - Alembic migrations run automatically on backend startup in dev or via explicit CLI step in production.

---

## 6. Testing Strategy

- **Unit Tests (`pytest`):**
  - 100% coverage on `unit_economics.py` (edge cases: zero churn, zero CAC, negative contribution margin, immediate cash-out).
  - `mvp_scoring.py` and `readiness.py` edge cases.
  - Mocked LLM provider tests verifying prompt structure and anti-fabrication constraints.
- **Integration Tests (`pytest` + FastAPI `TestClient`):**
  - Full end-to-end founder workflow test: register -> create venture -> log hypothesis & interview -> map competitor -> add canvas -> score MVP -> log experiment -> simulate economics -> export Venture Brief.
  - Authorization tests confirming User B cannot read or modify User A's venture.
