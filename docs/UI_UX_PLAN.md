# LaunchPath — UI/UX Plan & Application Screens

**Version:** 1.0  
**Frontend Framework:** Streamlit + Plotly  

---

## 1. UX Philosophy & Design Principles

1. **Guided Clarity Over Dashboard Clutter:** Student founders should never wonder *"What do I do on this page?"* Every screen opens with one clear guiding question, a compact evidence status bar, and a primary action.
2. **Evidence Provenance is Always Visible:** Every claim, card, and financial input displays a standardized **Evidence Badge** so assumptions never masquerade as facts.
3. **Streamlit-Native Ergonomics:** Design cleanly around Streamlit's strengths (`st.tabs`, `st.columns`, `st.form`, `st.metric`, `st.data_editor`, `st.plotly_chart`, `st.expander`) rather than fighting the framework with brittle CSS hacks.
4. **Honest Empty States:** When no interviews or experiment metrics exist yet, screens show a helpful empty state with the next concrete real-world step—never placeholder numbers or fake charts.

---

## 2. Visual Language & Evidence Badge System

| Evidence Source | Badge Label | Color Token | Meaning |
|-----------------|-------------|-------------|---------|
| `customer_interview` | `Interview` | Green (`#16A34A`) | Backed by a logged customer conversation |
| `experiment_result` | `Experiment` | Teal (`#0D9488`) | Backed by a real measured GTM/MVP test |
| `external_research` | `Research` | Blue (`#2563EB`) | Backed by a cited external source |
| `founder_assumption` | `Assumption` | Amber (`#D97706`) | Working hypothesis—not yet validated |
| `synthetic_sample` | `Sample Data` | Gray (`#6B7280`) | Demo/template data (never real) |
| `ai_suggestion` | `AI Coach` | Purple (`#7C3AED`) | LLM suggestion requiring human review |

**Global Synthetic Demo Banner:** Whenever the active venture has `is_synthetic_demo == True`, a persistent top banner renders across every screen:
> *Sample Venture Mode: All interviews, market estimates, and financial inputs in this workspace are synthetic examples for exploration.*

---

## 3. Global Navigation & Layout Shell

```text
+--------------------------+-----------------------------------------------------------+
| LAUNCHPATH               |  [DEMO BANNER if synthetic_sample]                        |
|                          |                                                           |
| Venture: [StudySync  v]  |  Page Title & Guiding Question                            |
| [+ New Venture]          |  Evidence Readiness Pill | [Ask AI Coach]                 |
|                          +-----------------------------------------------------------+
| --- WORKSPACE ---------- |                                                           |
| [●] 1. Overview          |                                                           |
| [●] 2. Problem & Disc.   |                 Main Content Area                         |
| [◐] 3. Market & Comp.    |       (Tabs / Forms / Tables / Plotly Charts)             |
| [◐] 4. Business Model    |                                                           |
| [○] 5. MVP Scope         |                                                           |
| [○] 6. GTM Experiments   |                                                           |
| [○] 7. Unit Economics    |                                                           |
| [○] 8. Milestones & Brief|                                                           |
|                          |                                                           |
| --- ACCOUNT ------------ |                                                           |
| Maya (Log out)           |                                                           |
+--------------------------+-----------------------------------------------------------+
```
*(Sidebar status dots: Green `●` = Evidence-backed, Amber `◐` = Partial/Assumptions, Gray `○` = Not started)*

---

## 4. Screen-by-Screen Design

### Screen 0: Login, Registration & Venture Launcher (`app.py`)
- **Purpose:** Frictionless onboarding into a real venture or the synthetic demo venture.
- **Layout:** Clean two-tab auth card (`Log In` | `Create Account`). Once authenticated, if the user has no ventures yet, displays two side-by-side starter cards:
  1. **Start Your Venture** (3-field quick form: Name, 1-sentence pitch, initial problem hunch).
  2. **Explore Sample Venture** (1-click creates a clearly tagged `synthetic_sample` venture).

---

### Screen 1: Venture Overview & Readiness Dashboard (`01_Overview.py`)
- **Guiding Question:** *"Where does my venture stand right now, and what is the most important thing to validate next?"*
- **Top KPI Row (`st.metric` x 4):**
  - Interviews Logged (e.g., `0 / 5 target`)
  - Hypotheses Validated (e.g., `2 / 5`)
  - Evidence Ratio (`% of claims backed by real evidence vs. assumptions`)
  - Active 30-Day Milestones (`3 open, 1 blocked`)
- **Next Recommended Action Card:** Rule-based guidance (e.g., *"You have 4 untested hypotheses and 0 customer interviews. Go to Stage 1 to generate an interview guide."*).
- **7-Stage Progress Grid:** Compact cards for Stages 1–7 showing Red/Amber/Green readiness badge and direct jump button.
- **Plotly Chart:** Horizontal stacked bar showing **Evidence Breakdown** (`Interview` vs. `Research` vs. `Experiment` vs. `Assumption`) across the venture.

---

### Screen 2: Problem & Customer Discovery (`02_Discovery.py`)
- **Guiding Question:** *"Is this a real problem people care about, and who feels it most?"*
- **Tabs:**
  1. **Problem & Personas:** Structured Problem Statement form + Persona cards (`Add/Edit Persona`).
  2. **Hypotheses:** Filterable table of testable hypotheses with status selector (`untested`, `testing`, `validated`, `invalidated`) and linked interview count.
  3. **Customer Interviews:**
     - **"Log New Interview"** expander/form (Alias, Segment, Date, Pain 1–5, Current Workaround, Key Takeaways, Direct Quotes, Quote Consent checkbox, Link to Hypotheses multi-select).
     - Interview feed showing quotes and pain scores.
     - **Plotly Chart:** Pain Severity distribution histogram (rendered once ≥1 interview exists).
  4. **AI Coach Panel:** Buttons for *"Challenge Problem Statement"*, *"Generate Mom-Test Questions"*, and *"Synthesize Logged Interviews"* (strictly citing logged interview aliases).

---

### Screen 3: Market & Competitive Landscape (`03_Market.py`)
- **Guiding Question:** *"What do customers use today, and how large is the realistic opportunity?"*
- **Tabs:**
  1. **Competitors & Alternatives:** Structured comparison table (`Direct`, `Indirect`, `Status Quo Workaround`) with Pricing, Strengths, Weaknesses, Differentiation, Source URL, and Evidence Badge.
  2. **Bottom-Up Market Sizing (TAM/SAM/SOM):**
     - Left column: Numeric inputs (Target Population, SAM %, SOM %, Annual ARPU, mandatory Sources & Assumptions notes, Evidence Tag).
     - Right column: Live calculated TAM / SAM / SOM metrics + **Plotly Funnel Chart** with clear subtitle stating the evidence tag.

---

### Screen 4: Business Model Canvas (`04_Business_Model.py`)
- **Guiding Question:** *"How do we create, deliver, and capture value?"*
- **Layout:** Clean responsive 3x3 grid (using Streamlit columns) representing the 9 Business Model Canvas blocks.
- **Interaction:**
  - Each block lists compact cards color-coded by Evidence Badge (Green = Evidence, Amber = Assumption).
  - Quick **"+ Add Item"** form per block with `content`, `evidence_source`, and optional `evidence_note`.
  - Top filter toggle: *"Highlight Unvalidated Assumptions Only"* so founders and mentors can instantly spot risky blocks.

---

### Screen 5: MVP Scope & Feature Prioritization (`05_MVP_Scope.py`)
- **Guiding Question:** *"What is the smallest testable version of the product?"*
- **Top Guardrail Alert:** Automatically warns if `Must` features > 5 or if any `Must` feature is not linked to a hypothesis/pain.
- **Two-Column Workspace:**
  - **Left:** Feature Entry & Scoring Form (Title, User Story, Linked Hypothesis dropdown, MoSCoW selector, sliders 1–5 for User Value, Validation Learning, and Build Effort).
  - **Right:** **Plotly Effort vs. Impact Quadrant Scatter Plot** (X-axis = Build Effort, Y-axis = Weighted Value/Learning, Color = MoSCoW, Hover = Feature Title & Linked Hypothesis).
- **Bottom Table:** Sorted Feature Backlog ranked by Pandas Priority Score with inline edit/delete and **"AI Critique MVP Scope"** button.

---

### Screen 6: Go-To-Market & First-Customer Experiments (`06_GTM_Experiments.py`)
- **Guiding Question:** *"How will we acquire and test demand with our first customers?"*
- **Tabs:**
  1. **Beachhead & Positioning:** Structured form for Beachhead Segment, Core Value Message, Primary Channels, and Call-to-Action.
  2. **Acquisition Experiments:**
     - Create Experiment form (Title, Type, Channel, Hypothesis, Success Criteria, Status).
     - Log Observed Results modal/form (`visits_or_reached`, `engagements_or_replies`, `signups_or_leads`, `conversions`, `qualitative_notes`).
     - **Plotly Conversion Funnel:** Only rendered for experiments with real logged numbers; otherwise displays *"Run this experiment and log real results to view conversion metrics."*

---

### Screen 7: Business Health & Unit Economics (`07_Unit_Economics.py`)
- **Guiding Question:** *"Do our pricing, acquisition cost, margins, and runway make sense?"*
- **Top Warning Banner (Dynamic):** Shows how many of the 4 core inputs (ARPU, COGS, CAC, Churn) are still `founder_assumption`.
- **Two-Column Layout:**
  - **Left (Assumptions Panel):** Editable numeric inputs for ARPU, COGS, CAC, Monthly Churn %, Fixed Monthly Burn, Starting Cash, and Monthly New Customers—each paired with its `evidence_source` dropdown.
  - **Right (Live Model Outputs):**
    - KPI Strip: **Gross Margin %**, **Contribution Margin**, **LTV**, **LTV:CAC**, **CAC Payback (mo)**, **Runway (mo)**.
    - **Plotly Chart 1:** 12-Month Cash Balance & Runway Projection comparing **Downside**, **Base**, and **Best** scenarios.
    - **Plotly Chart 2:** Scenario Comparison grouped bar chart (LTV vs. CAC and Net Cash at Month 12).
- **Bottom Section:** Pandas Scenario Summary Table (Downside / Base / Best) + **"AI Sanity-Check Assumptions"** button.

---

### Screen 8: Milestones, Mentor Feedback & Venture Brief (`08_Milestones_Brief.py`)
- **Guiding Question:** *"What happens in the next 30/60/90 days, and is our story ready for a mentor?"*
- **Tabs:**
  1. **30 / 60 / 90-Day Milestones:** Grouped horizon columns (`30-Day`, `60-Day`, `90-Day`) with status badges, target dates, success metrics, and red blocker callouts.
  2. **Mentor Feedback Log:** Chronological feed of mentor sessions with risks flagged and checklist-style action items.
  3. **Venture Brief Preview & Export:**
     - Live rendered Markdown preview of the complete **Evidence-Based Venture Brief** (Problem, Discovery Evidence & Quotes, Market & Competitors, Business Model, MVP Scope, GTM Experiments, Unit Economics Summary, 30/60/90 Milestones, and an explicit **Evidence vs. Assumptions Audit Table**).
     - Download buttons: **`Download Markdown (.md)`** and **`Download Printable Report (.html)`**.
