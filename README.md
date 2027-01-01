# LaunchPath – From Idea to First Customers

## Project Overview

LaunchPath is a structured workspace built for student founders and early-stage teams working on their first venture. It brings customer discovery, market research, business modelling, MVP prioritisation, acquisition experiments, unit economics, and milestone tracking into one application. The central design rule is simple: every claim or metric in the workspace must declare whether it comes from a real customer conversation, external research, an experiment, a founder assumption, or synthetic sample data.

---

## Problem Statement

Most student founders do not struggle with writing code or making slides—they struggle with deciding what to validate first. Early notes usually end up scattered across docs, spreadsheets, and group chats. It becomes easy to confuse unverified guesses with real customer demand, build too many features into a first version, or walk into a mentor meeting without a clear picture of what has actually been tested.

---

## The Solution

LaunchPath organizes early venture building into seven sequential stages backed by a relational PostgreSQL database, deterministic Pandas/NumPy calculations, Plotly charts, and an optional AI Venture Assistant. Instead of generating long, ungrounded business plans, the app tracks individual hypotheses, interviews, competitors, features, experiments, and financial assumptions—highlighting where evidence is still missing so founders know what to work on next.

---

## Key Features

- **User Accounts and Isolated Workspaces:** Email/password registration and login using Argon2 password hashing and JWT sessions. Each founder can manage multiple startups with strict per-user data isolation, plus a one-click `CampusSplit` sample workspace where every record is explicitly labelled `synthetic_sample`.
- **Founder Dashboard:** A single overview showing startup progress, customer personas, logged interviews, key pain points, competitor landscape, bottom-up market opportunity, business model completeness, MVP completion, acquisition funnel counts, projected financial health, upcoming milestones, and next recommended actions.
- **Stage 1 — Customer Discovery and Evidence Management:** Define the core problem and target audience, build customer personas, document pain points, prepare non-leading interview questions, log customer interviews with quote-consent tracking, categorise feedback, detect recurring problem tags with Pandas, and link interviews to hypotheses. Every finding carries an evidence status (`Verified`, `Partially Validated`, `Assumption`, or `Unverified`).
- **Stage 2 — Market Research:** Document industry trends, growth drivers, barriers, and opportunities; analyse target customer segments; compare direct, indirect, and workaround competitors in a table; and calculate bottom-up TAM, SAM, and SOM with required assumption notes and a Plotly funnel.
- **Stage 3 — Business Model Canvas:** Edit all nine building blocks (Customer Segments, Value Propositions, Channels, Customer Relationships, Revenue Streams, Key Resources, Key Activities, Key Partnerships, and Cost Structure), track block completeness, and filter down to unvalidated assumptions.
- **Stage 4 — MVP Planner:** Define the MVP scope and success criteria, manage product features with descriptions, dependencies, MoSCoW priorities, and development statuses (`Backlog`, `In Progress`, `In Review`, `Done`), and plot features on an Impact-vs-Effort matrix with scope-creep warnings.
- **Stage 5 — Go-To-Market and Acquisition Experiments:** Build an eight-part go-to-market plan and log acquisition experiments with budget, expected vs. actual outcomes, learnings, channel performance, and a six-stage funnel (`Awareness → Interest → Leads → Qualified Leads → Conversion → Retention`). Funnel charts only appear once actual numbers are recorded.
- **Stage 6 — Financial Planning and Unit Economics:** Interactive calculators for CAC, LTV, LTV/CAC, ARPU, retention, churn, Gross Margin, Contribution Margin, Break-Even, Monthly Burn, Cash Runway, and Initial Capital Requirements across Optimistic, Base, and Conservative 12-month scenarios, visualised with Plotly and clearly marked as hypothetical projections.
- **Stage 7 — Incubation Management and Venture Brief Export:** Plan 30-, 60-, and 90-day milestones, track founder tasks and startup blockers, record mentor feedback, review a fundraising readiness checklist, and download a Markdown Venture Brief summarizing all seven stages.
- **AI Venture Assistant:** Ten structured coaching actions (idea evaluation, problem refinement, Mom-Test interview questions, feedback synthesis, assumption audits, competitor review, business model critique, MVP scoping, GTM review, and unit economics checks). It reads only a privacy-sanitized snapshot of saved data (excluding owner email and non-consented quotes) and supports OpenAI, Gemini, or an offline deterministic mode.

---

## Application Screenshots

Live browser screenshots are not committed yet because this workspace was verified via automated API tests (`pytest`) and headless Streamlit rendering (`AppTest`) rather than a local browser capture session. No placeholder or fabricated screenshots are included.

Once you run the app locally (`streamlit run frontend/app.py`), you can save real screenshots into `docs/screenshots/` and link them here:

- `docs/screenshots/landing.png` — Landing page and workspace entry
- `docs/screenshots/dashboard.png` — Founder Dashboard overview
- `docs/screenshots/discovery.png` — Customer Discovery and Evidence Management
- `docs/screenshots/unit_economics.png` — Unit Economics and 3-scenario Plotly charts
- `docs/screenshots/ai_assistant.png` — Guardrailed AI Venture Assistant

---

## Technology Stack

- **Backend API:** Python 3.11+, FastAPI, Uvicorn, Pydantic v2, `pydantic-settings`
- **Database and Migrations:** PostgreSQL 16, SQLAlchemy 2.0, `psycopg` v3, Alembic
- **Frontend:** Streamlit, `httpx`, Plotly
- **Analytics:** Pandas, NumPy
- **Authentication:** Argon2 (`pwdlib`), JWT (`pyjwt`)
- **AI Integration:** Provider-agnostic REST adapter (`openai`, `gemini`, or offline `mock`)
- **Testing and CI:** Pytest, FastAPI `TestClient`, GitHub Actions, Docker Compose

---

## Project Architecture

```mermaid
flowchart LR
    UI["Streamlit Frontend\n(frontend/app.py + Plotly)"]
    API["FastAPI Backend\n(/api/v1/* + Pydantic v2)"]
    SVC["Services\n(Auth · Pandas/NumPy Analytics · Guardrailed AI)"]
    DB[("PostgreSQL 16\n(25 tables via Alembic)")]
    LLM["External LLM API\n(OpenAI / Gemini / Mock)"]

    UI -- "HTTP/JSON + Bearer JWT" --> API
    API --> SVC
    SVC --> DB
    SVC -- "Server-side key only" --> LLM
```

The Streamlit frontend does not connect to PostgreSQL directly. All persistence, validation, financial calculations, and LLM calls go through the FastAPI backend so business logic stays testable and decoupled from the UI.

---

## Project Structure

```text
LaunchPath/
├── .github/workflows/ci.yml      # Automated syntax, pytest, and Alembic checks
├── .streamlit/
│   ├── config.toml               # Clean SaaS light theme for Streamlit
│   └── secrets.toml.example      # Secrets template for Streamlit Community Cloud
├── backend/
│   ├── alembic/                  # 5 PostgreSQL migrations (0001 through 0005)
│   ├── app/
│   │   ├── main.py               # FastAPI entrypoint
│   │   ├── config.py             # Environment settings & production guardrails
│   │   ├── database.py           # SQLAlchemy 2.0 engine and session dependency
│   │   ├── security.py           # Argon2 hashing and JWT helpers
│   │   ├── dependencies.py       # Auth and eager-loaded tenant isolation
│   │   ├── models/               # SQLAlchemy models (25 tables & enums)
│   │   ├── schemas/              # Pydantic v2 request/response models
│   │   ├── services/             # Domain logic, Pandas/NumPy math, AI coach
│   │   └── routers/              # Versioned /api/v1/* REST endpoints
│   └── requirements.txt
├── frontend/
│   ├── app.py                    # Streamlit entrypoint
│   ├── config.py                 # Reads st.secrets or environment variables
│   ├── theme.py                  # Centralised design tokens & global SaaS theme
│   ├── api_client.py             # Typed httpx client for FastAPI
│   ├── state.py                  # Session state helpers
│   ├── components/
│   │   ├── common/               # Reusable primitives (StatusBadge, KPIGrid, EmptyState, Charts)
│   │   └── *.py                  # Auth, sidebar, dashboard, stages 1-7 & AI assistant
│   └── requirements.txt
├── docs/                         # PRD, User Journey, Architecture, Schema, UI Plan, Deployment, Report
├── tests/                        # 30 automated pytest tests
├── docker-compose.yml            # Local PostgreSQL 16 + FastAPI + Streamlit
├── docker-compose.prod.yml       # Production Docker Compose override
├── requirements.txt              # Root requirements for Streamlit Community Cloud
└── .env.example                  # Environment variable template
```

---

## Installation and Setup

### Prerequisites
- Python 3.11+ (tested on Python 3.13)
- PostgreSQL 16 (or Docker Desktop to run PostgreSQL via Docker Compose)

### 1. Clone the repository
```bash
git clone https://github.com/PrinceNsut27/LaunchPath.git
cd LaunchPath
```

### 2. Create a virtual environment and install dependencies
```bash
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r backend/requirements.txt -r frontend/requirements.txt
```

### 3. Configure environment variables
```bash
cp .env.example .env
```
Open `.env` and set a strong `JWT_SECRET_KEY` and your PostgreSQL `DATABASE_URL`.

### 4. Run database migrations
```bash
cd backend
alembic upgrade head
cd ..
```

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `APP_ENV` | Yes | `development`, `staging`, or `production` |
| `DEBUG` | Yes | `true` locally; must be `false` in `production` |
| `DATABASE_URL` | Yes | PostgreSQL connection string (`postgresql+psycopg://user:pass@host:5432/launchpath`) |
| `JWT_SECRET_KEY` | Yes | Random secret for signing JWT tokens (32+ chars enforced in production) |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | No | Token lifetime in minutes (default `120`) |
| `CORS_ORIGINS` | Yes | Comma-separated allowed frontend URLs (e.g., `http://localhost:8501`) |
| `API_BASE_URL` | Yes | FastAPI base URL used by Streamlit (default `http://localhost:8000/api/v1`) |
| `LLM_PROVIDER` | No | `mock` (default offline grounded coach), `openai`, or `gemini` |
| `LLM_API_KEY` | Optional | Server-side API key if using `openai` or `gemini` |
| `LLM_MODEL` | Optional | Model override (e.g., `gpt-4o-mini` or `gemini-2.0-flash`) |

Never commit `.env` or `.streamlit/secrets.toml` to GitHub.

---

## Running the Application

### Option 1: Docker Compose (runs PostgreSQL 16, FastAPI, and Streamlit together)
```bash
docker compose up --build
```
- Streamlit app: `http://localhost:8501`
- FastAPI interactive docs: `http://localhost:8000/docs`

### Option 2: Run locally with Python
Start the FastAPI backend in Terminal 1:
```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Start the Streamlit frontend in Terminal 2 (from the repository root):
```bash
streamlit run frontend/app.py --server.port 8501
```

### Running automated tests
```bash
pytest -v
```
Tests run against an isolated in-memory SQLite database by default. To run the suite against PostgreSQL, set `TEST_DATABASE_URL=postgresql+psycopg://...` first.

---

## Deployment

### GitHub + Streamlit Community Cloud
Because LaunchPath separates the Streamlit frontend from the FastAPI + PostgreSQL backend, hosting on Streamlit Community Cloud follows a clean two-part setup:

1. **Host PostgreSQL 16 and FastAPI** on a container/PaaS host (such as Render, Railway, Fly.io, or a VPS running `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build`). Run `alembic upgrade head` on the database and set `CORS_ORIGINS` to your Streamlit Cloud app URL.
2. **Deploy the Frontend on Streamlit Community Cloud:**
   - Connect `PrinceNsut27/LaunchPath` (branch: `main`).
   - Set **Main file path** to `frontend/app.py`.
   - Streamlit Cloud automatically installs root `requirements.txt` and loads `.streamlit/config.toml`.
   - In **App Settings → Secrets**, add:
     ```toml
     API_BASE_URL = "https://your-fastapi-host.example.com/api/v1"
     API_TIMEOUT_SECONDS = "15.0"
     ```

For full production configuration, backups, and TLS notes, see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

---

## Current Limitations

- **No live customer traction or pilot data yet:** LaunchPath is a completed software MVP. Real discovery interviews with student founders and a live campus pilot have not been run yet.
- **PostgreSQL verified via Alembic offline DDL:** Automated tests run cleanly against SQLite in-memory; running the full stack against a live PostgreSQL 16 container should be verified during initial deployment.
- **Single-founder workspaces in v1:** Multi-user team editing and live third-party integrations (Stripe, analytics tools, email webhooks) are not part of v1.

---

## Future Improvements

- Co-founder team collaboration and a read/comment portal for campus incubator mentors.
- Cohort-level dashboard for university accelerators tracking multiple student ventures.
- Direct PDF export for the Venture Brief and pitch-deck outline generation.
- Optional interview audio upload with human-verified quote extraction.
- Webhook support to record real landing-page waitlist sign-ups directly into Stage 5 experiments.
