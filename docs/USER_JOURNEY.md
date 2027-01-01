# LaunchPath — Complete Founder Journey

**Version:** 1.0  
**Target Audience:** Student Founders & Early-Stage Teams  

---

## 1. End-to-End Founder Journey Overview

LaunchPath organizes the chaotic early-stage startup process into a **7-stage guided loop**. While stages are ordered sequentially so founders answer foundational questions before scaling questions, real startups iterate—founders can jump back to earlier stages whenever customer evidence invalidates an assumption.

```mermaid
flowchart LR
    S0["0. Onboarding\nCreate Venture"] --> S1["1. Problem &\nDiscovery"]
    S1 --> S2["2. Market &\nCompetitors"]
    S2 --> S3["3. Business\nModel"]
    S3 --> S4["4. MVP Scope &\nPrioritization"]
    S4 --> S5["5. GTM & First\nCustomers"]
    S5 --> S6["6. Unit Economics\n& Health"]
    S6 --> S7["7. Milestones &\nVenture Brief"]

    S1 -. "Pivot / Refine\nProblem" .-> S1
    S5 -. "Experiment Fails:\nRevisit Problem or MVP" .-> S1
    S6 -. "Pricing Doesn't Work:\nAdjust Model" .-> S3
    S7 -. "Mentor Feedback:\nNext 30-Day Cycle" .-> S4
```

---

## 2. Stage-by-Stage Founder Journey

### Stage 0: Onboarding & Venture Setup
- **Founder Goal:** Start a clean workspace for their idea without getting bogged down in setup.
- **User Actions:**
  1. Sign up / log in.
  2. Choose **"Create New Venture"** (or explore the clearly labeled `synthetic_sample` Demo Venture).
  3. Enter Venture Name, 1-sentence pitch, stage (`idea`, `discovery`, `mvp`, `testing`), and primary problem hunch.
- **System Guidance:** Automatically creates the first draft Problem Statement tagged as `founder_assumption` and lands the founder on the **Venture Overview** with a clear "Next Recommended Step: Define your target customer & hypotheses."

---

### Stage 1: Problem & Customer Discovery
- **Core Questions Answered:**
  - *Is this a real problem people care about?*
  - *Who experiences the problem most intensely?*
- **User Actions:**
  1. Refine the **Problem Statement** (who, what pain, frequency, current workaround).
  2. Create 1–2 **Customer Personas** (e.g., *Final-year CS student applying for internships*).
  3. Write 3–5 falsifiable **Hypotheses** (default status: `untested`, tag: `founder_assumption`).
  4. Use the **AI Coach** to generate 6–8 non-leading, Mom-Test interview questions.
  5. Go talk to real people offline/online, then return to log **Customer Interviews** (alias, segment, pain score 1–5, direct quotes with consent flag, current workaround).
  6. Link interview findings to hypotheses and update hypothesis status (`validated` / `invalidated`).
- **Evidence Gate (Soft):** Recommends logging **at least 5 real customer interviews** before locking in MVP scope. If fewer than 5 are logged, later modules display a subtle amber banner: *"Based on assumptions — 0/5 target discovery interviews logged."*
- **Common Pitfall Prevented:** Pitching the solution during interviews instead of investigating past behavior.

---

### Stage 2: Market & Competitive Landscape
- **Core Questions Answered:**
  - *What are people using today to solve this?*
  - *How big is the realistic addressable opportunity?*
- **User Actions:**
  1. Log **Direct Competitors**, **Indirect Alternatives**, and **Status Quo Workarounds** (e.g., Excel, WhatsApp groups, doing nothing) with pricing, strengths, weaknesses, and source URLs (`external_research`).
  2. Build a **Bottom-Up TAM / SAM / SOM** estimate by entering target user count, segment filter %, annual willingness-to-pay, and realistic Year-1 capture %.
  3. Tag each input with its source (`external_research` vs. `founder_assumption`).
- **System Guidance:** Plotly visualizes the TAM -> SAM -> SOM funnel and highlights what percentage of the calculation relies on unverified assumptions.
- **Common Pitfall Prevented:** Claiming "we have no competitors" or citing top-down "1% of a \$100B market" numbers.

---

### Stage 3: Business Model Canvas
- **Core Questions Answered:**
  - *How does the venture create, deliver, and capture value?*
- **User Actions:**
  1. Populate the structured **Business Model Canvas** blocks (Customer Segments, Value Proposition, Channels, Customer Relationships, Revenue Streams, Key Activities, Key Resources, Key Partners, Cost Structure).
  2. Pull in already-defined Customer Segments and Pain Points from Stage 1 to avoid duplicate typing.
  3. Tag every canvas sticky/entry with its provenance (`customer_interview`, `external_research`, `founder_assumption`).
- **System Guidance:** Color-codes canvas cards by evidence maturity (Green = Evidence-backed, Amber = Assumption, Gray = Sample) so weak spots in the business model are visually obvious.

---

### Stage 4: MVP Scope & Feature Prioritization
- **Core Questions Answered:**
  - *What is the simplest version of the product we can test?*
- **User Actions:**
  1. Brainstorm candidate features and link each feature to a specific logged customer pain or hypothesis.
  2. Score each feature on **User Value (1–5)**, **Validation Learning (1–5)**, and **Build Effort (1–5)**, and assign MoSCoW (`Must`, `Should`, `Could`, `Won't`).
  3. Inspect the **Plotly Priority Matrix (Value vs. Effort)** to isolate the smallest high-learning MVP.
  4. Optionally click **"AI Critique MVP Scope"** to spot "nice-to-have" features that aren't tied to any logged customer pain.
- **Evidence Gate (Soft):** Flags any `Must` feature that has no linked customer pain or hypothesis, and warns if `Must` count exceeds 5 features.
- **Common Pitfall Prevented:** Spending 3 months building authentication, dark mode, and admin panels before testing the core value proposition.

---

### Stage 5: Go-To-Market (GTM) & First-Customer Plan
- **Core Questions Answered:**
  - *How will we reach and acquire our first 10–20 customers?*
- **User Actions:**
  1. Define the **Beachhead Segment** (narrowest winnable group), **Core Value Message**, and **Primary Channel** (e.g., campus Discord, LinkedIn DMs, university club demo).
  2. Create a concrete **First-Customer Experiment** (type, hypothesis, target sample size, success threshold, dates).
  3. Run the experiment in the real world and log actual results (`visits`, `replies`, `sign_ups`, `conversions`, `qualitative_feedback`) tagged as `experiment_result`.
- **System Guidance:** Computes real conversion funnel metrics from logged experiment data. If no results are entered, displays a clean prompt to run the test rather than showing fake charts.

---

### Stage 6: Business Health & Unit Economics
- **Core Questions Answered:**
  - *Do pricing, acquisition costs, margins, and runway make sense?*
- **User Actions:**
  1. Enter editable assumptions: Monthly Price / ARPU, Variable Cost per user (COGS), Estimated CAC, Monthly Churn %, Fixed Monthly Burn, Starting Cash, and Expected Monthly New Customers.
  2. Tag each assumption (`founder_assumption`, `external_research`, or `experiment_result`).
  3. Review live Pandas/NumPy calculations: **Gross Margin**, **Contribution Margin**, **LTV**, **LTV:CAC**, **CAC Payback (months)**, and **Cash Runway (months)**.
  4. Toggle and compare **Downside / Base / Best** scenarios via interactive Plotly charts (12-month cash runway curve & unit economics sensitivity).
  5. Optionally click **"AI Sanity-Check Assumptions"** to surface blind spots (e.g., unrealistically low CAC or zero churn).
- **Common Pitfall Prevented:** Building a venture with negative contribution margin or ignoring churn and acquisition cost.

---

### Stage 7: Incubation Progress, Mentor Review & Venture Brief
- **Core Questions Answered:**
  - *What should the founder work on next, and is the venture ready to explain to a mentor?*
- **User Actions:**
  1. Set **30 / 60 / 90-Day Milestones** across Validation, Product, and Acquisition with clear success criteria and blockers.
  2. Log **Mentor Feedback** sessions (mentor name, date, key advice, risks raised, next actions).
  3. Review the **Venture Readiness Scorecard** (evidence ratio across all 7 stages).
  4. Click **"Export Venture Brief"** to download a clean Markdown/HTML document summarizing all 7 stages, complete with direct customer quotes, charts/tables, and an explicit **Validated vs. Assumed** breakdown.

---

## 3. Detailed Key User Flows

### Flow A: Turning an Assumption into Validated Evidence
```mermaid
sequenceDiagram
    actor Founder
    participant UI as Streamlit Workspace
    participant API as FastAPI Backend
    participant AI as LLM Coach
    participant DB as PostgreSQL

    Founder->>UI: Add Hypothesis ("Students struggle to split group project tasks")
    UI->>API: POST /ventures/{id}/hypotheses (source=founder_assumption)
    API->>DB: Insert hypothesis (status=untested)
    Founder->>UI: Click "Generate Interview Questions"
    UI->>API: POST /ventures/{id}/ai/interview-guide
    API->>AI: Prompt with hypotheses + Mom-Test rules
    AI-->>API: Structured non-leading questions
    API-->>UI: Display questions (tagged ai_suggestion)
    Note over Founder: Founder conducts 5 real interviews offline
    Founder->>UI: Log interview notes, pain score, direct quote
    UI->>API: POST /ventures/{id}/interviews
    API->>DB: Insert interview + link to hypothesis
    Founder->>UI: Mark hypothesis "Validated" (source=customer_interview)
    UI->>API: PATCH /hypotheses/{hid}
    API->>DB: Update status & recalculate Readiness Score
```

### Flow B: Mentor Review & Iteration Loop
1. Founder exports **Venture Brief** from Stage 7 and shares it with their mentor before a check-in.
2. Mentor sees clearly: *"8 interviews logged; 3/5 hypotheses validated; Pricing is still a founder_assumption; 0 GTM experiments run."*
3. Mentor advises: *"Run a 1-week landing page test with \$10/mo pricing before building Feature #4."*
4. Founder logs this in **Mentor Feedback**, creates a **30-Day Milestone**, and sets up the **GTM Experiment** in Stage 5.
5. After 1 week, founder logs actual visits and sign-ups (`experiment_result`), which updates both the GTM funnel and the pricing assumption evidence tag in Stage 6.

---

## 4. Evidence Readiness Logic (Soft Gates)

LaunchPath never locks users out of later modules (founders often explore pricing or MVP ideas early), but it makes evidence gaps unmistakably visible:

| Stage | Green (Evidence-Backed) | Amber (Partial / Early) | Red (Unvalidated) |
|-------|------------------------|-------------------------|-------------------|
| 1. Discovery | ≥5 interviews logged & ≥2 hypotheses updated | 1–4 interviews logged | 0 interviews logged |
| 2. Market | ≥3 alternatives mapped & SOM has source notes | Competitors mapped, no sizing | Empty |
| 3. Business Model | ≥50% of canvas items backed by evidence | Canvas filled, mostly assumptions | Empty |
| 4. MVP Scope | ≤5 `Must` features, all linked to logged pains | Features listed, not linked to pains | Empty |
| 5. GTM | ≥1 experiment completed with `experiment_result` | Experiment planned, not run | Empty |
| 6. Unit Economics | Model complete with ≥1 market/experiment-backed input | Model complete, 100% assumptions | Empty |
| 7. Milestones | Active 30/60/90 milestones & ≥1 mentor log | Milestones defined only | Empty |
