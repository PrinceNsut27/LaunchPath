# LaunchPath — Product Requirements Document (PRD)

**Status:** Draft for Approval  
**Version:** 1.0  
**Stack:** Python, FastAPI, Streamlit, PostgreSQL, Pandas, NumPy, Plotly, LLM API  

---

## 1. Executive Summary & Product Vision

### 1.1 Problem Statement
Student founders and first-time builders frequently jump straight into coding, pitching, or designing logos before validating whether a real customer problem exists. Their research, interview notes, competitor links, pricing guesses, and mentor feedback end up scattered across Google Docs, Notion pages, spreadsheets, and chat threads. Worse, generic AI startup tools encourage founders to generate polished but ungrounded business plans full of invented numbers and startup jargon—creating an illusion of progress without real evidence.

### 1.2 Product Vision
**LaunchPath** is a guided venture-building workspace that takes student founders from an early business idea to a small, testable venture. Instead of generating long AI-written reports, LaunchPath structures the founder's thinking into the right sequence of decisions:

1. Is this a real problem people care about?
2. Who experiences the problem most acutely?
3. What alternatives are people using today?
4. What is the simplest version of the product we can test?
5. How can we acquire our first customers?
6. Do basic pricing and unit economics make sense?
7. What should the founder work on next?

### 1.3 Core Outcome
At any point—and especially before a mentor meeting or incubator demo—a founder can export a structured, **evidence-based Venture Brief** that clearly separates verified customer findings from unvalidated assumptions.

---

## 2. Product Principles & Evidence Integrity Standard

LaunchPath is built around five non-negotiable product principles:

1. **Evidence Over Hype:** Every key claim, assumption, market figure, and financial input carries an explicit **Evidence Source Tag**:
   - `customer_interview` — Directly supported by a logged customer conversation.
   - `external_research` — Supported by a cited external source (report, competitor pricing page, public filing).
   - `experiment_result` — Supported by a real test (landing page, waitlist, prototype, outreach campaign).
   - `founder_assumption` — Working hypothesis not yet validated.
   - `synthetic_sample` — Demo or template data, visually badged and excluded from real venture metrics.
2. **Never Fabricate Traction:** The platform and its AI assistant must never invent customer quotes, interview counts, sign-ups, revenue, or market traction.
3. **Guided Decisions, Not Blank Canvases:** Each module asks targeted questions, highlights missing evidence, and recommends the next concrete action.
4. **AI as a Socratic Coach:** The LLM API is used to challenge weak assumptions, generate unbiased interview questions (Mom Test style), critique scope creep, and summarize *user-provided* notes—never to fabricate research.
5. **Solo-Developer Pragmatism:** Version 1 focuses on a tight, end-to-end founder workflow that is clean, testable, and maintainable by a single engineer.

---

## 3. Target Users, Personas & Use Cases

### 3.1 Primary Persona: Maya — First-Time Student Founder
- **Profile:** 20–24 years old, undergraduate/graduate student (CS, engineering, or business), building a side project or capstone venture.
- **Goals:** Validate whether her idea solves a real pain point, build a focused MVP in 4–6 weeks, get her first 5–10 real users, and present a credible brief to her campus incubator.
- **Pain Points:** Overwhelmed by conflicting startup advice; doesn't know what to ask in customer interviews; struggles to scope down an MVP; intimidated by unit economics (CAC/LTV/runway); forgets to track what came from real users vs. her own guesses.
- **Tech Comfort:** High with web apps, moderate with spreadsheets, low with formal financial modeling.

### 3.2 Secondary Persona: Arjun & Priya — Early-Stage Co-Founding Team (2–3 People)
- **Profile:** One technical builder and one business/domain co-founder working part-time on an early idea.
- **Goals:** Stay aligned on target customer, interview learnings, MVP priorities, and weekly milestones.
- **Pain Points:** Disagreements about which feature to build next; interview notes live in one founder's head; no single source of truth before mentor check-ins.

### 3.3 Tertiary Persona: Dr. Elena — Campus Incubator Mentor / Advisor
- **Profile:** Startup mentor, entrepreneurship professor, or accelerator coordinator reviewing 10–25 student teams per cohort.
- **Goals:** Quickly assess whether a team has talked to real customers, spot unvalidated assumptions, and give actionable feedback for the next 2 weeks.
- **Pain Points:** Students bring vague slide decks with inflated TAMs and zero customer evidence; hard to track whether teams acted on previous feedback.

### 3.4 Anti-Personas (Explicitly Out of Scope for v1)
- Growth-stage / Series A+ startups needing ERP, CRM, or multi-entity accounting.
- Founders looking for automated AI pitch-deck generators or investor cold-outreach bots.
- Enterprise corporate innovation teams requiring SSO, RBAC hierarchies, and audit compliance.

### 3.5 Core Use Cases

| ID | Use Case | Actor | Trigger | Expected Outcome |
|----|----------|-------|---------|------------------|
| UC-01 | Create a Venture Workspace | Student Founder | Founder has a new startup idea | Venture created with initial problem hypothesis tagged as `founder_assumption`. |
| UC-02 | Plan & Log Customer Interviews | Student Founder | Founder prepares to talk to target users | Interview guide generated; interview notes, direct quotes, and pain scores logged and linked to hypotheses. |
| UC-03 | Map Competitors & Market Sizing | Student Founder | Founder needs to understand alternatives | Direct/indirect alternatives logged; bottom-up TAM/SAM/SOM calculated with explicit sources/assumptions. |
| UC-04 | Structure Business Model | Student Founder | Founder defines how value is created & captured | Lean/Business Model Canvas populated with evidence tags on each block. |
| UC-05 | Prioritize MVP Scope | Student Founder | Founder has too many feature ideas | Features scored (Impact/Effort/Risk) into Must-Have vs. Defer; linked to validation experiments. |
| UC-06 | Plan First-Customer Acquisition | Student Founder | Founder is ready to test demand | Beachhead segment, channel, messaging, and measurable first-customer experiment defined and tracked. |
| UC-07 | Model Basic Unit Economics | Student Founder | Founder wants to test pricing & viability | CAC, LTV, gross/contribution margin, burn, and runway modeled across Base/Best/Downside scenarios. |
| UC-08 | Track Milestones & Mentor Feedback | Founder / Mentor | Weekly check-in or incubator review | 30/60/90-day milestones updated, blockers logged, mentor feedback recorded with action items. |
| UC-09 | Export Evidence-Based Venture Brief | Student Founder | Preparing for mentor meeting or demo | Clean Markdown/HTML brief exported showing real evidence vs. open assumptions. |

---

## 4. Functional Requirements

Requirements are prioritized using **MVP (v1)** vs. **Post-MVP (v2+)**.

### 4.1 Workspace & Authentication
- **FR-01 (MVP):** User registration and login (email + password, hashed with bcrypt/argon2, JWT session).
- **FR-02 (MVP):** Multi-venture workspace: a founder can create, switch between, and archive multiple ventures.
- **FR-03 (MVP):** Demo / Sandbox Venture mode: optional pre-loaded example venture where every record is strictly badged `synthetic_sample` so new users can explore the workflow without confusing sample data with real work.
- **FR-04 (Post-MVP):** Multi-user collaboration (invite co-founders and read/comment-only mentors to a venture).

### 4.2 Module 1: Problem & Customer Discovery
- **FR-05 (MVP):** Structured Problem Statement editor (problem, who feels it, frequency, severity, current workaround, evidence tag).
- **FR-06 (MVP):** Target Customer Segment & Persona builder (demographics/role, context, top pains, existing tools, willingness-to-pay hypothesis).
- **FR-07 (MVP):** Hypothesis Tracker: explicit list of testable assumptions (e.g., *"Students spend >2 hrs/week finding study partners"*) with status (`untested`, `testing`, `validated`, `invalidated`) and linked evidence.
- **FR-08 (MVP):** Customer Interview Manager:
  - AI-assisted interview question generator (enforcing non-leading, past-behavior questions).
  - Structured interview log: interviewee alias/segment, date, consent flag for quotes, key takeaways, direct quotes, pain severity (1–5), current workaround, and linked hypotheses.
- **FR-09 (MVP):** Discovery Summary Dashboard: total interviews logged, evidence coverage across hypotheses, recurring pain tags.

### 4.3 Module 2: Market & Competitive Landscape
- **FR-10 (MVP):** Competitor & Alternative Matrix: track direct competitors, indirect alternatives, and "do nothing / spreadsheet" workarounds (strengths, weaknesses, pricing, differentiation, source URL).
- **FR-11 (MVP):** Bottom-Up Market Sizing (TAM / SAM / SOM) Calculator: structured inputs (target population, segment %, annual price, realistic capture %) with mandatory source/assumption notes and Plotly funnel visualization.

### 4.4 Module 3: Business Model Canvas
- **FR-12 (MVP):** Interactive 9-block Lean/Business Model Canvas (Problem/Key Partners, Solution/Key Activities, Value Proposition, Customer Segments, Channels, Customer Relationships, Revenue Streams, Cost Structure, Key Metrics/Resources).
- **FR-13 (MVP):** Each canvas item carries an evidence tag (`customer_interview`, `external_research`, `founder_assumption`, etc.) and optional link to supporting interviews or research notes.

### 4.5 Module 4: MVP Scope & Feature Prioritization
- **FR-14 (MVP):** Feature Backlog with user story, linked customer pain, MoSCoW category (`Must`, `Should`, `Could`, `Won't`), and numeric scores (User Value 1–5, Validation Learning 1–5, Build Effort 1–5).
- **FR-15 (MVP):** Automated Priority Score calculation (via Pandas/NumPy) and interactive Plotly Effort-vs-Impact matrix.
- **FR-16 (MVP):** Scope Guardrail: warns founder if `Must` features exceed a configurable MVP budget (e.g., >5 core features) and suggests deferring non-essential items.

### 4.6 Module 5: Go-To-Market (GTM) & First-Customer Experiments
- **FR-17 (MVP):** Beachhead Segment & Positioning Statement builder (target user, core message, channel, call-to-action).
- **FR-18 (MVP):** Experiment Tracker: define hypothesis, experiment type (landing page, concierge MVP, cold outreach, waitlist), channel, target metric, actual observed metrics (visits, sign-ups, replies, conversions), start/end dates, and outcome (`validated`, `inconclusive`, `invalidated`).
- **FR-19 (MVP):** Strict honesty rule: conversion rates and funnel charts only compute from logged `experiment_result` records; empty states clearly say *"No experiment results logged yet."*

### 4.7 Module 6: Business Health & Unit Economics
- **FR-20 (MVP):** Editable Assumption Sheet for core financial inputs (ARPU/price, billing cycle, variable cost/COGS per user, CAC by channel, monthly churn rate, fixed monthly burn, starting cash). Every input displays its evidence tag.
- **FR-21 (MVP):** Calculation Engine (Pandas + NumPy) computing:
  - Gross Margin (%) and Contribution Margin per customer
  - Customer Lifetime Value (LTV) and LTV:CAC ratio
  - CAC Payback Period (months)
  - 12-Month Monthly Burn, Net Cash Flow, and Cash Runway projection
- **FR-22 (MVP):** Scenario Comparison: automatic **Downside / Base / Best** sensitivity modeling with interactive Plotly charts (runway curve, LTV vs. CAC bar/sensitivity chart, break-even volume).

### 4.8 Module 7: Incubation Progress, Milestones & Venture Brief
- **FR-23 (MVP):** 30 / 60 / 90-Day Milestone Planner with status (`not_started`, `in_progress`, `blocked`, `done`), target date, success criteria, and blocker notes.
- **FR-24 (MVP):** Mentor Feedback Log: record mentor name, session date, feedback summary, open risks, and linked follow-up action items.
- **FR-25 (MVP):** Venture Readiness Scorecard: calculates evidence completeness across the 7 stages (e.g., % of claims backed by real evidence vs. assumptions).
- **FR-26 (MVP):** One-Click Venture Brief Export: compiles all 7 modules into a clean, downloadable Markdown (and printable HTML) brief with an explicit **Evidence & Assumptions Audit** section.

### 4.9 AI Coach Integration (LLM API)
- **FR-27 (MVP):** Context-aware AI Coach actions across modules:
  - *Challenge my problem statement* (identifies vague claims or solution-in-disguise).
  - *Generate Mom-Test interview questions* (based on the founder's hypotheses).
  - *Synthesize logged interviews* (strictly summarizing user-entered interview records, citing interview IDs).
  - *Critique MVP scope* (flags features not tied to logged pains).
  - *Review unit economics assumptions* (highlights unrealistic churn/CAC/pricing assumptions).
- **FR-28 (MVP):** All AI outputs are tagged as `ai_suggestion` (never as evidence) and require explicit founder review before saving.

---

## 5. Non-Functional Requirements

- **Performance:** Standard API CRUD responses < 300ms (p95); Pandas/NumPy unit-economics and scenario calculations < 500ms; LLM calls async/non-blocking with clear loading indicators and 30s timeout.
- **Data Integrity:** PostgreSQL foreign keys, check constraints on enums (`evidence_source`, `hypothesis_status`, etc.), and transactional writes.
- **Security & Privacy:** Password hashing (Argon2/bcrypt), JWT auth with expiration, parameterized ORM queries (SQLAlchemy 2.0), LLM API keys stored strictly in environment variables (never exposed to frontend). Interviewee PII minimized (encourage aliases/codes and explicit quote-consent flags).
- **Maintainability:** Clean modular architecture (FastAPI routers -> service layer -> SQLAlchemy models; Streamlit thin UI client calling FastAPI). Automated unit tests for financial math, API endpoints, and evidence tagging rules.
- **Portability:** Single-command local setup via Docker Compose (PostgreSQL + FastAPI + Streamlit) plus standard Python virtual environment instructions.

---

## 6. MVP Scope vs. Explicit Non-Goals & Future Enhancements

### 6.1 MVP (Version 1) Scope
- Single-founder authentication and multi-venture workspace (+ clearly labeled synthetic demo venture).
- All 7 guided modules with full CRUD persistence in PostgreSQL.
- Evidence source tagging across hypotheses, canvas blocks, market sizing, and financial assumptions.
- Pandas/NumPy unit economics & 3-scenario sensitivity engine with Plotly charts.
- Provider-agnostic LLM Coach (5 targeted coaching prompts with anti-fabrication guardrails).
- Markdown/HTML Venture Brief export.

### 6.2 Deliberate Non-Goals for Version 1
- Real-time collaborative editing (Google Docs style).
- Live third-party integrations (Stripe, Google Analytics, HubSpot, Crunchbase scraping).
- Automated slide-deck (PPTX) design generation or investor matching marketplace.
- Full accounting, cap-table management, or legal incorporation workflows.
- Mobile native apps.

### 6.3 Future Enhancements (Version 2+)
- Multi-founder team workspaces and dedicated Mentor Review Portal (commenting & sign-off).
- Cohort dashboard for university incubators/accelerators.
- Audio transcript upload for customer interviews with automatic quote extraction (human-verified).
- Landing page & waitlist webhook integration to auto-log real `experiment_result` metrics.
- PDF / Pitch Deck outline export and longitudinal venture health history.

---

## 7. Target Success Metrics (Post-Launch Measurement Plan)

*Note: These are target evaluation metrics to be measured after MVP deployment and real user testing; no live metrics exist yet.*

- **Activation:** % of new founders who complete Module 1 (Problem Statement + at least 3 hypotheses) within their first session.
- **Evidence Discipline:** Average number of real `customer_interview` logs recorded per active venture within 14 days.
- **Workflow Completion:** % of active ventures that reach Venture Brief export with ≥50% of core hypotheses linked to evidence.
- **Mentor Utility:** Qualitative feedback score from mentors on whether exported Venture Briefs make review sessions faster and more grounded.

---

## 8. Key Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Founders treat LaunchPath like a form-filling chore | Low retention | Keep forms concise, show immediate visual feedback (Plotly charts, readiness indicators), and tie each step to a clear decision. |
| AI Coach hallucinates facts or encourages confirmation bias | Violates Evidence Standard | Strict system prompts forbidding fabricated data; require citations to user-entered IDs; badge all AI output as `ai_suggestion`. |
| Streamlit UI state complexity across 7 modules | Buggy UX | Keep Streamlit thin and stateless where possible; persist all state via FastAPI/PostgreSQL; use clean multi-page routing. |
| Solo developer scope creep | Delayed MVP | Enforce strict phase gates in `ROADMAP.md`; defer team collaboration and external integrations to v2. |
