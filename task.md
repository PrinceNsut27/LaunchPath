# LaunchPath --- Task Plan

## Phase 1: Understand the problem

-   [x] Choose one clear founder audience, such as student founders
    building their first venture. *(Documented in `docs/PRD.md`.)*
-   [ ] Speak with 10--15 potential users, student founders, or people
    who have recently explored a startup idea.
-   [ ] Ask how they currently validate ideas, find customers, plan an
    MVP, and track progress.
-   [ ] Record recurring problems and useful direct quotes with
    permission.
-   [ ] Summarise the top three problems LaunchPath should solve.
-   [ ] Separate interview findings from personal assumptions.

**Deliverable:** A short problem-discovery report with interview notes
and key findings. *(Pending real customer interviews.)*

## Phase 2: Define the first product

-   [x] Write a clear problem statement and value proposition.
    *(Completed in `docs/PRD.md`.)*
-   [x] Define the main user journey from creating an idea to planning
    the next validation step. *(Completed in `docs/USER_JOURNEY.md`.)*
-   [x] Create a simple product requirements document. *(Completed in
    `docs/PRD.md`.)*
-   [x] Decide which features are essential for the first version.
    *(Completed in `docs/PRD.md` and `docs/ROADMAP.md`.)*
-   [x] Sketch the main screens and navigation. *(Completed in
    `docs/UI_UX_PLAN.md`.)*
-   [x] Define what the product will deliberately not include in version
    one. *(Completed in `docs/PRD.md` and `docs/ROADMAP.md`.)*
-   [x] Design the system architecture and PostgreSQL database schema.
    *(Completed in `docs/ARCHITECTURE.md` and
    `docs/DATABASE_SCHEMA.md`.)*

**Deliverable:** Product brief, user journey, wireframes, architecture,
database schema, and roadmap (`docs/*.md`). **Awaiting approval before
starting Phase 3 implementation.**

## Phase 3: Build the MVP

-   [x] Create a founder workspace for each venture *(FastAPI +
    PostgreSQL/SQLAlchemy + Streamlit auth, dashboard, industry,
    business idea, stage, and progress tracking)*.
-   [x] Add a problem and customer-segment section *(Problem statement,
    target audience, customer personas, and pain-point documentation
    with evidence statuses & source notes)*.
-   [x] Add customer interview notes and evidence tracking *(Interview
    question prep, interview recording, feedback categorisation,
    Pandas recurring problem detection, and hypothesis validation
    links)*.
-   [x] Add competitor and market-research notes *(Industry analysis,
    customer segment analysis, direct/indirect/workaround competitor
    comparison, and bottom-up TAM/SAM/SOM estimation with sources &
    assumptions)*.
-   [x] Add a simple business-model canvas *(Interactive 9-block canvas
    with add/edit/delete, evidence status badges, completeness tracking,
    and unvalidated-assumption filter)*.
-   [x] Add MVP feature prioritisation *(MVP definition, feature
    backlog with descriptions, dependencies, dev status, scope warnings,
    and Plotly Impact-vs-Effort prioritisation framework)*.
-   [x] Add a first-customer and go-to-market planner *(8-part GTM
    strategy, acquisition experiments with budget & learnings, 6-stage
    funnel tracking, and channel performance analytics)*.
-   [x] Add a basic unit-economics calculator with editable assumptions
    *(Pandas/NumPy CAC, LTV, Gross/Contribution Margin, Break-Even,
    Burn, Runway, Optimistic/Base/Conservative scenarios, and 6 Plotly
    visualizations)*.
-   [x] Add milestone tracking and mentor feedback notes *(30/60/90
    milestones, founder task tracker, blockers, mentor feedback,
    fundraising readiness checklist, AI Venture Assistant, and Venture
    Brief Markdown export)*.
-   [x] Test the main user journey from start to finish *(30 passing
    automated pytest tests across all 7 stages, security/isolation,
    cascade integrity, larger dataset analytics, AI privacy & failure
    handling, plus Alembic PostgreSQL migration verification)*.

**Deliverable:** A working MVP with a clear and usable founder workflow.
*(Software MVP, QA hardening, deployment config, portfolio README, and
final report complete through Phase 8; real-world customer interviews
and live pilot remain in Phases 1, 4, 5 & 6.)*

## Phase 4: Test the idea in the real world

-   [ ] Create a simple landing page explaining the product.
-   [ ] Invite a small group of relevant users to try it.
-   [ ] Run one focused acquisition experiment using a suitable channel.
-   [ ] Track visits, sign-ups, activation, and user feedback where
    measurement is available.
-   [ ] Ask users which parts were useful and where they got stuck.
-   [ ] Record what changed because of the feedback.

**Deliverable:** An experiment report with actual results. If no live
experiment is run, state that clearly and do not invent metrics.

## Phase 5: Business and venture analysis

-   [ ] Define the target customer and initial use case.
-   [ ] Map direct and indirect alternatives.
-   [ ] Estimate TAM, SAM, and SOM, documenting the source and
    assumptions.
-   [ ] Outline pricing options and the reasoning behind them.
-   [ ] Model CAC, LTV, gross margin, contribution margin, burn, and
    runway where relevant.
-   [ ] Run simple best-case, base-case, and downside scenarios.
-   [ ] Identify the biggest business risks and unanswered questions.

**Deliverable:** A concise business model and unit-economics report.

## Phase 6: Incubation and founder readiness

-   [ ] Create a milestone roadmap for the next 30, 60, and 90 days.
-   [ ] Define measurable milestones for validation, MVP usage, and
    customer acquisition.
-   [ ] Prepare a mentor-review template.
-   [ ] Create a short pitch deck based on evidence gathered.
-   [ ] List key risks, support needed, and next decisions.
-   [x] Prepare a final project demo and README *(Humanised `README.md`,
    `.streamlit/config.toml`, root `requirements.txt`, GitHub Actions CI,
    repository cleanup & hygiene pass, `docs/DEPLOYMENT.md`, and
    `docs/FINAL_PROJECT_REPORT.md` complete; live browser screenshots
    and real-world pilot demo pending local browser/deployment run)*.

**Deliverable:** Venture brief, milestone roadmap, pitch deck, and demo.

## Working rules

-   Do not mark a task complete until there is a corresponding output or
    evidence.
-   Label sample and synthetic data clearly.
-   Never invent interviews, customers, sign-ups, revenue, or test
    results.
-   Keep the first version focused; build only what supports the founder
    journey.
-   After each phase, review what was learned and update the next tasks.
