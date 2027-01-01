"""Synthetic demo venture seeder (explicitly tagged as synthetic_sample)."""

from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.canvas import CanvasItem
from app.models.discovery import (
    CustomerInterview,
    CustomerPersona,
    Hypothesis,
    InterviewQuestion,
    PainPoint,
    ProblemStatement,
)
from app.models.enums import (
    CanvasBlock,
    CompetitorType,
    EvidenceSource,
    EvidenceStatus,
    ExperimentOutcome,
    ExperimentStatus,
    FeatureDevStatus,
    FeedbackCategory,
    HypothesisStatus,
    MilestoneHorizon,
    MilestoneStatus,
    MoscowPriority,
    VentureStage,
)
from app.models.financials import FinancialAssumption
from app.models.gtm import GTMExperiment, GTMPlan
from app.models.incubation import Milestone
from app.models.market import Competitor, IndustryAnalysis, MarketSegment, MarketSizing
from app.models.mvp import MVPDefinition, MVPFeature
from app.models.user import User
from app.models.venture import Venture


def create_synthetic_demo_venture(db: Session, user: User) -> Venture:
    """Create an example venture where EVERY record is strictly marked synthetic_sample."""
    venture = Venture(
        owner_id=user.id,
        name="CampusSplit (Sample Demo)",
        one_liner="[SYNTHETIC SAMPLE] Shared expense & chore tracker for university roommates.",
        industry="Consumer FinTech / Student Living",
        business_idea=(
            "[SYNTHETIC SAMPLE] A lightweight web app that automates monthly utility, Wi-Fi, "
            "and grocery splits for student roommates without manual spreadsheet reconciliation."
        ),
        stage=VentureStage.DISCOVERY,
        is_synthetic_demo=True,
    )
    db.add(venture)
    db.flush()

    db.add(
        ProblemStatement(
            venture_id=venture.id,
            problem_description=(
                "[SYNTHETIC SAMPLE] University roommates lose track of shared groceries, "
                "utilities, and recurring bills across scattered chat threads."
            ),
            affected_segment="Undergraduate students living in shared off-campus apartments",
            target_audience_details="2nd to 4th year students sharing rent & utilities with 2-4 roommates.",
            frequency="Weekly",
            severity_score=4,
            current_workaround="WhatsApp messages + manual spreadsheets at month end",
            evidence_status=EvidenceStatus.ASSUMPTION,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
            source_notes="Synthetic demo placeholder — not real customer validation.",
        )
    )

    persona = CustomerPersona(
        venture_id=venture.id,
        name="Shared-House Coordinator (Sample)",
        target_audience="Off-campus undergraduate roommates (ages 19-23)",
        role_context="2nd-year student who pays the Wi-Fi and utility bills upfront.",
        top_pains=["Chasing roommates for reimbursements", "Forgotten shared grocery receipts"],
        current_tools=["WhatsApp", "Venmo / UPI", "Google Sheets"],
        willingness_to_pay="$3/month per apartment (synthetic sample)",
        evidence_status=EvidenceStatus.ASSUMPTION,
        evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        source_notes="Synthetic demo persona.",
    )
    db.add(persona)
    db.flush()

    db.add(
        PainPoint(
            venture_id=venture.id,
            persona_id=persona.id,
            title="[SYNTHETIC SAMPLE] Awkward monthly reminders for utility bills",
            description="One roommate fronts the bill and feels uncomfortable repeatedly reminding others.",
            category=FeedbackCategory.PAIN_POINT,
            severity_score=4,
            frequency="Monthly",
            mentions_count=2,
            evidence_status=EvidenceStatus.PARTIALLY_VALIDATED,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
            source_notes="Synthetic sample pain point.",
        )
    )

    db.add(
        InterviewQuestion(
            venture_id=venture.id,
            question_text="Walk me through the last time you split a utility or grocery bill with your roommates.",
            category="behavior",
            rationale="Uncovers real past behavior instead of hypothetical feature interest.",
            is_non_leading=True,
            sort_order=1,
        )
    )

    hyp = Hypothesis(
        venture_id=venture.id,
        statement="[SYNTHETIC SAMPLE] Shared-apartment students spend >30 minutes/month reconciling bills.",
        category="problem",
        status=HypothesisStatus.TESTING,
        evidence_status=EvidenceStatus.ASSUMPTION,
        evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        source_notes="Synthetic demo hypothesis.",
    )
    db.add(hyp)
    db.flush()

    db.add(
        CustomerInterview(
            venture_id=venture.id,
            persona_id=persona.id,
            interviewee_alias="Sample Student #01 (Synthetic)",
            segment_label="Off-campus undergrad",
            interview_date=date(2027, 1, 1),
            pain_severity=4,
            current_workaround="Pinned Google Sheet in group chat",
            key_takeaways="[SYNTHETIC SAMPLE] Demonstrates how real interview notes appear once logged.",
            direct_quotes=["[SYNTHETIC SAMPLE QUOTE] I hate reminding my roommates every month."],
            quote_consent=True,
            feedback_category=FeedbackCategory.PAIN_POINT,
            recurring_problem_tags=["bill-reminders", "lost-receipts"],
            evidence_status=EvidenceStatus.UNVERIFIED,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
            source_notes="Synthetic demo record — never real traction.",
        )
    )

    db.add(
        IndustryAnalysis(
            venture_id=venture.id,
            industry_name="Student Shared-Living & Micro-FinTech (Sample)",
            market_trends="[SYNTHETIC SAMPLE] Rising off-campus student housing costs increase shared apartment living.",
            growth_drivers="Widespread campus smartphone adoption and peer-to-peer payment apps.",
            barriers_to_entry="Low technical barrier; primary barrier is habit formation and trust.",
            market_opportunities=[
                "[SYNTHETIC SAMPLE] Automated recurring utility splitting tailored to semester leases",
                "[SYNTHETIC SAMPLE] Campus housing society partnerships",
            ],
            research_sources=["[SYNTHETIC SAMPLE] Placeholder university housing report"],
            market_assumptions="Synthetic demo assumptions — replace with real citations in a real venture.",
            evidence_status=EvidenceStatus.ASSUMPTION,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        )
    )

    db.add(
        MarketSegment(
            venture_id=venture.id,
            name="Off-Campus Undergrads (Sample)",
            description="[SYNTHETIC SAMPLE] Students sharing rent and utilities with 2-4 roommates.",
            estimated_size="10,000 students at target campus (synthetic sample)",
            urgency_score=4,
            willingness_to_pay="$3/month per apartment (unvalidated sample)",
            current_alternatives="WhatsApp + Spreadsheets + Splitwise",
            evidence_status=EvidenceStatus.ASSUMPTION,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        )
    )

    db.add(
        Competitor(
            venture_id=venture.id,
            name="Splitwise (Sample Entry)",
            competitor_type=CompetitorType.DIRECT,
            target_segment="General consumers and travelers",
            pricing_model="Freemium / Pro subscription",
            strengths="Well-known brand and multi-currency support",
            weaknesses="Daily expense limit on free tier",
            differentiation="Focused specifically on recurring student apartment bills",
            evidence_status=EvidenceStatus.UNVERIFIED,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        )
    )

    db.add(
        MarketSizing(
            venture_id=venture.id,
            target_population_count=500000,
            sam_percentage=Decimal("20.00"),
            som_percentage=Decimal("2.00"),
            annual_arpu_usd=Decimal("36.00"),
            sources_and_assumptions="[SYNTHETIC SAMPLE] Illustrative bottom-up calculation only.",
            research_sources=["[SYNTHETIC SAMPLE] Placeholder national student housing stats"],
            market_opportunities="[SYNTHETIC SAMPLE] Initial wedge across 3 local university campuses.",
            evidence_status=EvidenceStatus.ASSUMPTION,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        )
    )

    db.add(
        CanvasItem(
            venture_id=venture.id,
            block=CanvasBlock.VALUE_PROPOSITION,
            content="[SYNTHETIC SAMPLE] Zero-friction monthly bill & receipt splitting for student flats.",
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        )
    )

    db.add(
        MVPDefinition(
            venture_id=venture.id,
            mvp_name="CampusSplit v0.1 (Synthetic Sample)",
            core_hypothesis="[SYNTHETIC SAMPLE] Roommates will adopt automated monthly bill reminders over manual WhatsApp messages.",
            scope_summary="[SYNTHETIC SAMPLE] Shared bill entry + automated monthly email/SMS reminder.",
            success_criteria="10 active student apartments completing 1 full billing cycle.",
            out_of_scope_notes="Bank integrations and automated card payouts deferred to v2.",
            evidence_status=EvidenceStatus.ASSUMPTION,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        )
    )

    db.add(
        MVPFeature(
            venture_id=venture.id,
            linked_hypothesis_id=hyp.id,
            title="[SYNTHETIC SAMPLE] Recurring monthly bill reminder",
            description="Sends scheduled reminders for rent, Wi-Fi, and utilities.",
            user_story="As a flat coordinator, I want automatic monthly reminders so I don't chase roommates.",
            moscow=MoscowPriority.MUST,
            dev_status=FeatureDevStatus.IN_PROGRESS,
            user_value_score=5,
            learning_value_score=4,
            build_effort_score=2,
            dependencies=["User Authentication"],
            evidence_status=EvidenceStatus.ASSUMPTION,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        )
    )

    db.add(
        GTMPlan(
            venture_id=venture.id,
            beachhead_segment="Off-campus undergraduate apartments at 1 pilot university (Sample)",
            core_value_message="[SYNTHETIC SAMPLE] Never chase your roommates for Wi-Fi or utility bills again.",
            positioning_statement="[SYNTHETIC SAMPLE] Simpler than spreadsheets and built specifically for recurring student bills.",
            pricing_approach="Free for first semester; $3/mo per apartment after pilot.",
            primary_channels=["Campus Discord", "Student Housing Facebook Groups"],
            marketing_strategy="Short roommate-pain memes and QR flyers in campus housing boards.",
            sales_strategy="Founder-led onboarding with student apartment coordinators.",
            customer_onboarding="5-minute guided setup entering recurring monthly bills.",
            call_to_action="Start your apartment bill tracker free",
            evidence_status=EvidenceStatus.ASSUMPTION,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        )
    )

    db.add(
        GTMExperiment(
            venture_id=venture.id,
            title="[SYNTHETIC SAMPLE] Campus Discord Waitlist Post",
            experiment_type="landing_page",
            channel="Campus Discord",
            target_audience="Off-campus undergrads",
            hypothesis_text="[SYNTHETIC SAMPLE] Demonstrates how real experiment funnel numbers appear once logged.",
            success_criteria=">= 15 waitlist signups in 7 days",
            budget_usd=Decimal("0.00"),
            status=ExperimentStatus.COMPLETED,
            outcome=ExperimentOutcome.VALIDATED,
            visits_or_reached=200,
            engagements_or_replies=45,
            signups_or_leads=20,
            qualified_leads_count=12,
            conversions=5,
            retention_count=4,
            actual_outcome="[SYNTHETIC SAMPLE] Simulated demonstration numbers only — not real traction.",
            qualitative_notes="Replace with real campaign results in your own venture.",
            evidence_status=EvidenceStatus.UNVERIFIED,
            evidence_source=EvidenceSource.SYNTHETIC_SAMPLE,
        )
    )

    db.add(
        FinancialAssumption(
            venture_id=venture.id,
            currency="USD",
            arpu_monthly=Decimal("4.00"),
            arpu_source=EvidenceSource.SYNTHETIC_SAMPLE,
            cogs_per_user_monthly=Decimal("0.40"),
            cogs_source=EvidenceSource.SYNTHETIC_SAMPLE,
            cac_amount=Decimal("8.00"),
            cac_source=EvidenceSource.SYNTHETIC_SAMPLE,
            monthly_churn_rate=Decimal("0.0800"),
            churn_source=EvidenceSource.SYNTHETIC_SAMPLE,
            fixed_monthly_burn=Decimal("250.00"),
            starting_cash=Decimal("2500.00"),
            expected_new_users_monthly=25,
            assumptions_notes="All values are synthetic placeholders for demonstration only.",
        )
    )

    db.add(
        Milestone(
            venture_id=venture.id,
            horizon=MilestoneHorizon.DAY_30,
            category="validation",
            title="[SYNTHETIC SAMPLE] Complete 10 real student roommate interviews",
            success_metric="10 logged interviews with documented workarounds",
            status=MilestoneStatus.NOT_STARTED,
        )
    )

    db.commit()
    db.refresh(venture)
    return venture
