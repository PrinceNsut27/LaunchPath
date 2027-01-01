# LaunchPath — PostgreSQL Database Schema

**Version:** 1.0  
**Database Engine:** PostgreSQL 16  
**ORM & Migrations:** SQLAlchemy 2.0 + Alembic  

---

## 1. Schema Design Principles

1. **First-Class Evidence Provenance:** Every table storing a claim, assumption, market figure, or financial input includes an `evidence_source` column typed with a strict PostgreSQL `ENUM` (`evidence_source_enum`).
2. **Synthetic Data Isolation:** The `ventures` table carries an explicit `is_synthetic_demo BOOLEAN NOT NULL DEFAULT FALSE` flag, and all sample records inside a demo venture are tagged `synthetic_sample` so sample data is never confused with real founder evidence.
3. **Traceable Evidence Links:** Customer interviews link directly to hypotheses via a many-to-many join table (`hypothesis_interview_links`) with a `support_direction` (`supports`, `contradicts`, `neutral`), creating an auditable chain of evidence.
4. **UUID Primary Keys & Audit Timestamps:** All tables use `UUID` primary keys (`gen_random_uuid()`) and UTC `TIMESTAMPTZ` `created_at` / `updated_at` columns.

---

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ VENTURES : owns
    VENTURES ||--o| PROBLEM_STATEMENTS : defines
    VENTURES ||--o{ CUSTOMER_PERSONAS : targets
    VENTURES ||--o{ HYPOTHESES : tests
    VENTURES ||--o{ CUSTOMER_INTERVIEWS : logs
    HYPOTHESES ||--o{ HYPOTHESIS_INTERVIEW_LINKS : linked_to
    CUSTOMER_INTERVIEWS ||--o{ HYPOTHESIS_INTERVIEW_LINKS : evidences
    VENTURES ||--o{ COMPETITORS : analyzes
    VENTURES ||--o| MARKET_SIZINGS : estimates
    VENTURES ||--o{ CANVAS_ITEMS : structures
    VENTURES ||--o{ MVP_FEATURES : prioritizes
    HYPOTHESES ||--o{ MVP_FEATURES : justifies
    VENTURES ||--o| GTM_PLANS : plans
    VENTURES ||--o{ GTM_EXPERIMENTS : runs
    VENTURES ||--o{ FINANCIAL_ASSUMPTIONS : models
    VENTURES ||--o{ MILESTONES : tracks
    VENTURES ||--o{ MENTOR_FEEDBACK : receives
    VENTURES ||--o{ AI_COACH_LOGS : audits
```

---

## 3. PostgreSQL Enums

```sql
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TYPE evidence_source_enum AS ENUM (
    'customer_interview',
    'external_research',
    'experiment_result',
    'founder_assumption',
    'synthetic_sample'
);

CREATE TYPE venture_stage_enum AS ENUM (
    'idea',
    'discovery',
    'validation',
    'mvp',
    'early_traction'
);

CREATE TYPE hypothesis_status_enum AS ENUM (
    'untested',
    'testing',
    'validated',
    'invalidated'
);

CREATE TYPE support_direction_enum AS ENUM (
    'supports',
    'contradicts',
    'neutral'
);

CREATE TYPE competitor_type_enum AS ENUM (
    'direct',
    'indirect',
    'workaround'
);

CREATE TYPE canvas_block_enum AS ENUM (
    'customer_segments',
    'value_proposition',
    'channels',
    'customer_relationships',
    'revenue_streams',
    'key_activities',
    'key_resources',
    'key_partners',
    'cost_structure'
);

CREATE TYPE moscow_priority_enum AS ENUM (
    'must',
    'should',
    'could',
    'wont'
);

CREATE TYPE experiment_status_enum AS ENUM (
    'planned',
    'running',
    'completed',
    'cancelled'
);

CREATE TYPE experiment_outcome_enum AS ENUM (
    'pending',
    'validated',
    'inconclusive',
    'invalidated'
);

CREATE TYPE milestone_horizon_enum AS ENUM (
    '30_day',
    '60_day',
    '90_day'
);

CREATE TYPE milestone_status_enum AS ENUM (
    'not_started',
    'in_progress',
    'blocked',
    'done'
);
```

---

## 4. Core Table Definitions (DDL)

### 4.1 Users & Ventures
```sql
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email           VARCHAR(255) NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    full_name       VARCHAR(150) NOT NULL,
    affiliation     VARCHAR(150), -- e.g. University / Incubator name (optional)
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE ventures (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id            UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name                VARCHAR(150) NOT NULL,
    one_liner           VARCHAR(300) NOT NULL,
    stage               venture_stage_enum NOT NULL DEFAULT 'idea',
    is_synthetic_demo   BOOLEAN NOT NULL DEFAULT FALSE,
    is_archived         BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_ventures_owner ON ventures(owner_id);
```

### 4.2 Stage 1: Problem & Customer Discovery
```sql
CREATE TABLE problem_statements (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL UNIQUE REFERENCES ventures(id) ON DELETE CASCADE,
    problem_description TEXT NOT NULL,
    affected_segment    VARCHAR(255) NOT NULL,
    frequency           VARCHAR(100), -- e.g. daily, weekly, per semester
    severity_score      SMALLINT CHECK (severity_score BETWEEN 1 AND 5),
    current_workaround  TEXT,
    evidence_source     evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE customer_personas (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    name                VARCHAR(120) NOT NULL, -- e.g. "Final-Year CS Student"
    role_context        TEXT NOT NULL,
    top_pains           TEXT[] NOT NULL DEFAULT '{}',
    current_tools       TEXT[] NOT NULL DEFAULT '{}',
    willingness_to_pay  VARCHAR(120),
    evidence_source     evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_personas_venture ON customer_personas(venture_id);

CREATE TABLE hypotheses (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    statement           TEXT NOT NULL,
    category            VARCHAR(50) NOT NULL DEFAULT 'problem', -- problem, segment, solution, pricing, channel
    status              hypothesis_status_enum NOT NULL DEFAULT 'untested',
    evidence_source     evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    validation_notes    TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_hypotheses_venture ON hypotheses(venture_id);

CREATE TABLE customer_interviews (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    persona_id          UUID REFERENCES customer_personas(id) ON DELETE SET NULL,
    interviewee_alias   VARCHAR(120) NOT NULL, -- Encourages privacy (e.g. "Student #04")
    segment_label       VARCHAR(120) NOT NULL,
    interview_date      DATE NOT NULL,
    pain_severity       SMALLINT NOT NULL CHECK (pain_severity BETWEEN 1 AND 5),
    current_workaround  TEXT,
    key_takeaways       TEXT NOT NULL,
    direct_quotes       TEXT[] NOT NULL DEFAULT '{}',
    quote_consent       BOOLEAN NOT NULL DEFAULT FALSE,
    evidence_source     evidence_source_enum NOT NULL DEFAULT 'customer_interview'
                        CHECK (evidence_source IN ('customer_interview', 'synthetic_sample')),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_interviews_venture ON customer_interviews(venture_id);

CREATE TABLE hypothesis_interview_links (
    hypothesis_id       UUID NOT NULL REFERENCES hypotheses(id) ON DELETE CASCADE,
    interview_id        UUID NOT NULL REFERENCES customer_interviews(id) ON DELETE CASCADE,
    support_direction   support_direction_enum NOT NULL DEFAULT 'supports',
    note                TEXT,
    PRIMARY KEY (hypothesis_id, interview_id)
);
```

### 4.3 Stage 2: Market & Competitors
```sql
CREATE TABLE competitors (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    name                VARCHAR(150) NOT NULL,
    competitor_type     competitor_type_enum NOT NULL DEFAULT 'direct',
    pricing_model       VARCHAR(200),
    strengths           TEXT,
    weaknesses          TEXT,
    differentiation     TEXT,
    source_url          VARCHAR(500),
    evidence_source     evidence_source_enum NOT NULL DEFAULT 'external_research',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_competitors_venture ON competitors(venture_id);

CREATE TABLE market_sizings (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id              UUID NOT NULL UNIQUE REFERENCES ventures(id) ON DELETE CASCADE,
    target_population_count BIGINT NOT NULL CHECK (target_population_count >= 0),
    sam_percentage          NUMERIC(5,2) NOT NULL CHECK (sam_percentage BETWEEN 0 AND 100),
    som_percentage          NUMERIC(5,2) NOT NULL CHECK (som_percentage BETWEEN 0 AND 100),
    annual_arpu_usd         NUMERIC(12,2) NOT NULL CHECK (annual_arpu_usd >= 0),
    tam_usd                 NUMERIC(18,2) GENERATED ALWAYS AS (target_population_count * annual_arpu_usd) STORED,
    sam_usd                 NUMERIC(18,2) GENERATED ALWAYS AS (target_population_count * (sam_percentage / 100.0) * annual_arpu_usd) STORED,
    som_usd                 NUMERIC(18,2) GENERATED ALWAYS AS (target_population_count * (sam_percentage / 100.0) * (som_percentage / 100.0) * annual_arpu_usd) STORED,
    sources_and_assumptions TEXT NOT NULL,
    evidence_source         evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### 4.4 Stage 3: Business Model Canvas
```sql
CREATE TABLE canvas_items (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    block               canvas_block_enum NOT NULL,
    content             TEXT NOT NULL,
    evidence_source     evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    evidence_note       TEXT,
    sort_order          INT NOT NULL DEFAULT 0,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_canvas_venture_block ON canvas_items(venture_id, block);
```

### 4.5 Stage 4: MVP Scope & Feature Prioritization
```sql
CREATE TABLE mvp_features (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id              UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    linked_hypothesis_id    UUID REFERENCES hypotheses(id) ON DELETE SET NULL,
    title                   VARCHAR(180) NOT NULL,
    user_story              TEXT,
    moscow                  moscow_priority_enum NOT NULL DEFAULT 'should',
    user_value_score        SMALLINT NOT NULL CHECK (user_value_score BETWEEN 1 AND 5),
    learning_value_score    SMALLINT NOT NULL CHECK (learning_value_score BETWEEN 1 AND 5),
    build_effort_score      SMALLINT NOT NULL CHECK (build_effort_score BETWEEN 1 AND 5),
    evidence_source         evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_mvp_features_venture ON mvp_features(venture_id);
```

### 4.6 Stage 5: Go-To-Market & Experiments
```sql
CREATE TABLE gtm_plans (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL UNIQUE REFERENCES ventures(id) ON DELETE CASCADE,
    beachhead_segment   VARCHAR(255) NOT NULL,
    core_value_message  TEXT NOT NULL,
    primary_channels    TEXT[] NOT NULL DEFAULT '{}',
    call_to_action      VARCHAR(255),
    evidence_source     evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE gtm_experiments (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    title               VARCHAR(180) NOT NULL,
    experiment_type     VARCHAR(60) NOT NULL, -- landing_page, outreach, concierge, waitlist
    channel             VARCHAR(120) NOT NULL,
    hypothesis_text     TEXT NOT NULL,
    success_criteria    VARCHAR(255) NOT NULL,
    status              experiment_status_enum NOT NULL DEFAULT 'planned',
    outcome             experiment_outcome_enum NOT NULL DEFAULT 'pending',
    start_date          DATE,
    end_date            DATE,
    -- Real observed metrics (NULL until actually measured)
    visits_or_reached   INT CHECK (visits_or_reached >= 0),
    engagements_or_replies INT CHECK (engagements_or_replies >= 0),
    signups_or_leads    INT CHECK (signups_or_leads >= 0),
    conversions         INT CHECK (conversions >= 0),
    qualitative_notes   TEXT,
    evidence_source     evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_gtm_experiments_venture ON gtm_experiments(venture_id);
```

### 4.7 Stage 6: Business Health & Unit Economics
```sql
CREATE TABLE financial_assumptions (
    id                          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id                  UUID NOT NULL UNIQUE REFERENCES ventures(id) ON DELETE CASCADE,
    currency                    VARCHAR(10) NOT NULL DEFAULT 'USD',
    arpu_monthly                NUMERIC(12,2) NOT NULL CHECK (arpu_monthly >= 0),
    arpu_source                 evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    cogs_per_user_monthly       NUMERIC(12,2) NOT NULL CHECK (cogs_per_user_monthly >= 0),
    cogs_source                 evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    cac_amount                  NUMERIC(12,2) NOT NULL CHECK (cac_amount >= 0),
    cac_source                  evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    monthly_churn_rate          NUMERIC(5,4) NOT NULL CHECK (monthly_churn_rate >= 0 AND monthly_churn_rate <= 1),
    churn_source                evidence_source_enum NOT NULL DEFAULT 'founder_assumption',
    fixed_monthly_burn          NUMERIC(12,2) NOT NULL CHECK (fixed_monthly_burn >= 0),
    starting_cash               NUMERIC(14,2) NOT NULL CHECK (starting_cash >= 0),
    expected_new_users_monthly  INT NOT NULL CHECK (expected_new_users_monthly >= 0),
    assumptions_notes           TEXT,
    updated_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### 4.8 Stage 7: Incubation Progress, Mentor Feedback & AI Logs
```sql
CREATE TABLE milestones (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    horizon             milestone_horizon_enum NOT NULL DEFAULT '30_day',
    category            VARCHAR(50) NOT NULL DEFAULT 'validation', -- validation, product, acquisition, finance
    title               VARCHAR(180) NOT NULL,
    success_metric      VARCHAR(255) NOT NULL,
    status              milestone_status_enum NOT NULL DEFAULT 'not_started',
    target_date         DATE,
    blocker_notes       TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_milestones_venture ON milestones(venture_id);

CREATE TABLE mentor_feedback (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    mentor_name         VARCHAR(150) NOT NULL,
    session_date        DATE NOT NULL,
    feedback_summary    TEXT NOT NULL,
    risks_flagged       TEXT,
    action_items        TEXT[] NOT NULL DEFAULT '{}',
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_mentor_feedback_venture ON mentor_feedback(venture_id);

CREATE TABLE ai_coach_logs (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    venture_id          UUID NOT NULL REFERENCES ventures(id) ON DELETE CASCADE,
    module_name         VARCHAR(60) NOT NULL,
    action_type         VARCHAR(60) NOT NULL,
    provider            VARCHAR(40) NOT NULL,
    model_name          VARCHAR(80) NOT NULL,
    prompt_summary      TEXT NOT NULL,
    response_text       TEXT NOT NULL,
    tokens_used         INT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_ai_logs_venture ON ai_coach_logs(venture_id);
```

---

## 5. Data Integrity & Governance Rules

1. **No Fake Metrics:** `gtm_experiments` metric columns (`visits_or_reached`, `signups_or_leads`, `conversions`) default to `NULL`, not `0`, so the UI distinguishes between *"not yet run"* and *"zero sign-ups observed"*.
2. **Demo Isolation:** When `ventures.is_synthetic_demo = TRUE`, backend services enforce that seeded records carry `evidence_source = 'synthetic_sample'` and render a persistent warning badge across every screen and exported brief.
3. **Cascade Cleanup:** Deleting a venture cascades cleanly across all 14 child tables with zero orphaned rows.
4. **Migration Discipline:** All schema changes are managed strictly via Alembic revisions (`alembic revision --autogenerate`) checked into version control.
