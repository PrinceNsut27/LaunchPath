"""Incubation Management CRUD, Fundraising Readiness Seeder, and Venture Brief Exporter."""

import uuid

from sqlalchemy.orm import Session

from app.exceptions import NotFoundError
from app.models.enums import EvidenceStatus
from app.models.incubation import (
    FounderTask,
    FundraisingChecklistItem,
    MentorFeedback,
    Milestone,
    StartupBlocker,
)
from app.models.venture import Venture
from app.schemas.incubation import (
    BlockerCreateRequest,
    BlockerUpdateRequest,
    FounderTaskCreateRequest,
    FounderTaskUpdateRequest,
    FundraisingItemUpdateRequest,
    MentorFeedbackCreateRequest,
    MilestoneCreateRequest,
    MilestoneUpdateRequest,
)
from app.services.financial_service import model_from_record
from app.services.gtm_service import compute_gtm_analytics
from app.services.mvp_service import compute_mvp_analysis

DEFAULT_FUNDRAISING_CHECKLIST: list[tuple[str, str]] = [
    ("validation", "Clear, evidence-backed problem statement and target customer segment"),
    ("validation", "At least 10 logged customer discovery interviews with real quotes"),
    ("market", "Mapped direct/indirect alternatives and bottom-up TAM/SAM/SOM with sources"),
    ("business_model", "Completed 9-block Business Model Canvas with core risks identified"),
    ("product", "Scoped & testable MVP linked to validated customer pain points"),
    ("acquisition", "At least 1 completed customer acquisition experiment with real conversion metrics"),
    ("finance", "Editable unit economics model (CAC, LTV, Gross Margin, Burn, Runway) with 3 scenarios"),
    ("incubation", "30/60/90-day milestone roadmap and mentor-reviewed Venture Brief"),
]


# ---- Milestones ----
def list_milestones(db: Session, venture: Venture) -> list[Milestone]:
    return (
        db.query(Milestone)
        .filter(Milestone.venture_id == venture.id)
        .order_by(Milestone.horizon.asc(), Milestone.target_date.asc())
        .all()
    )


def create_milestone(db: Session, venture: Venture, payload: MilestoneCreateRequest) -> Milestone:
    ms = Milestone(venture_id=venture.id, **payload.model_dump())
    db.add(ms)
    db.commit()
    db.refresh(ms)
    return ms


def update_milestone(
    db: Session, venture: Venture, milestone_id: uuid.UUID, payload: MilestoneUpdateRequest
) -> Milestone:
    ms = (
        db.query(Milestone)
        .filter(Milestone.id == milestone_id, Milestone.venture_id == venture.id)
        .first()
    )
    if ms is None:
        raise NotFoundError("Milestone not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(ms, k, v)
    db.commit()
    db.refresh(ms)
    return ms


def delete_milestone(db: Session, venture: Venture, milestone_id: uuid.UUID) -> None:
    ms = (
        db.query(Milestone)
        .filter(Milestone.id == milestone_id, Milestone.venture_id == venture.id)
        .first()
    )
    if ms is None:
        raise NotFoundError("Milestone not found.")
    db.delete(ms)
    db.commit()


# ---- Founder Tasks ----
def list_tasks(db: Session, venture: Venture) -> list[FounderTask]:
    return (
        db.query(FounderTask)
        .filter(FounderTask.venture_id == venture.id)
        .order_by(FounderTask.due_date.asc(), FounderTask.created_at.desc())
        .all()
    )


def create_task(db: Session, venture: Venture, payload: FounderTaskCreateRequest) -> FounderTask:
    task = FounderTask(venture_id=venture.id, **payload.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(
    db: Session, venture: Venture, task_id: uuid.UUID, payload: FounderTaskUpdateRequest
) -> FounderTask:
    task = (
        db.query(FounderTask)
        .filter(FounderTask.id == task_id, FounderTask.venture_id == venture.id)
        .first()
    )
    if task is None:
        raise NotFoundError("Founder task not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(task, k, v)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, venture: Venture, task_id: uuid.UUID) -> None:
    task = (
        db.query(FounderTask)
        .filter(FounderTask.id == task_id, FounderTask.venture_id == venture.id)
        .first()
    )
    if task is None:
        raise NotFoundError("Founder task not found.")
    db.delete(task)
    db.commit()


# ---- Startup Blockers ----
def list_blockers(db: Session, venture: Venture) -> list[StartupBlocker]:
    return (
        db.query(StartupBlocker)
        .filter(StartupBlocker.venture_id == venture.id)
        .order_by(StartupBlocker.created_at.desc())
        .all()
    )


def create_blocker(db: Session, venture: Venture, payload: BlockerCreateRequest) -> StartupBlocker:
    blocker = StartupBlocker(venture_id=venture.id, **payload.model_dump())
    db.add(blocker)
    db.commit()
    db.refresh(blocker)
    return blocker


def update_blocker(
    db: Session, venture: Venture, blocker_id: uuid.UUID, payload: BlockerUpdateRequest
) -> StartupBlocker:
    blocker = (
        db.query(StartupBlocker)
        .filter(StartupBlocker.id == blocker_id, StartupBlocker.venture_id == venture.id)
        .first()
    )
    if blocker is None:
        raise NotFoundError("Startup blocker not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(blocker, k, v)
    db.commit()
    db.refresh(blocker)
    return blocker


def delete_blocker(db: Session, venture: Venture, blocker_id: uuid.UUID) -> None:
    blocker = (
        db.query(StartupBlocker)
        .filter(StartupBlocker.id == blocker_id, StartupBlocker.venture_id == venture.id)
        .first()
    )
    if blocker is None:
        raise NotFoundError("Startup blocker not found.")
    db.delete(blocker)
    db.commit()


# ---- Mentor Feedback ----
def list_mentor_feedback(db: Session, venture: Venture) -> list[MentorFeedback]:
    return (
        db.query(MentorFeedback)
        .filter(MentorFeedback.venture_id == venture.id)
        .order_by(MentorFeedback.session_date.desc(), MentorFeedback.created_at.desc())
        .all()
    )


def create_mentor_feedback(
    db: Session, venture: Venture, payload: MentorFeedbackCreateRequest
) -> MentorFeedback:
    fb = MentorFeedback(venture_id=venture.id, **payload.model_dump())
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return fb


def delete_mentor_feedback(db: Session, venture: Venture, feedback_id: uuid.UUID) -> None:
    fb = (
        db.query(MentorFeedback)
        .filter(MentorFeedback.id == feedback_id, MentorFeedback.venture_id == venture.id)
        .first()
    )
    if fb is None:
        raise NotFoundError("Mentor feedback entry not found.")
    db.delete(fb)
    db.commit()


# ---- Fundraising Readiness Checklist ----
def get_or_init_fundraising_checklist(
    db: Session, venture: Venture
) -> list[FundraisingChecklistItem]:
    items = (
        db.query(FundraisingChecklistItem)
        .filter(FundraisingChecklistItem.venture_id == venture.id)
        .order_by(FundraisingChecklistItem.created_at.asc())
        .all()
    )
    if not items:
        for category, title in DEFAULT_FUNDRAISING_CHECKLIST:
            db.add(
                FundraisingChecklistItem(
                    venture_id=venture.id,
                    category=category,
                    item_title=title,
                    is_completed=False,
                    evidence_status=EvidenceStatus.UNVERIFIED,
                )
            )
        db.commit()
        items = (
            db.query(FundraisingChecklistItem)
            .filter(FundraisingChecklistItem.venture_id == venture.id)
            .order_by(FundraisingChecklistItem.created_at.asc())
            .all()
        )
    return items


def update_fundraising_item(
    db: Session, venture: Venture, item_id: uuid.UUID, payload: FundraisingItemUpdateRequest
) -> FundraisingChecklistItem:
    item = (
        db.query(FundraisingChecklistItem)
        .filter(
            FundraisingChecklistItem.id == item_id,
            FundraisingChecklistItem.venture_id == venture.id,
        )
        .first()
    )
    if item is None:
        raise NotFoundError("Fundraising checklist item not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


# ---- Evidence-Based Venture Brief Markdown Export ----
def export_venture_brief_markdown(venture: Venture) -> str:
    lines: list[str] = [f"# Venture Brief — {venture.name}", ""]
    if venture.is_synthetic_demo:
        lines.append(
            "> **SYNTHETIC DEMO NOTICE:** All records in this workspace are synthetic sample "
            "data for demonstration and do not represent real customer validation or traction."
        )
        lines.append("")

    lines.append(f"**One-Liner:** {venture.one_liner}")
    if venture.industry:
        lines.append(f"**Industry:** {venture.industry}")
    lines.append(f"**Stage:** {venture.stage.value.replace('_', ' ').title()}")
    lines.append("")

    # 1. Problem & Discovery
    lines.append("## 1. Problem & Customer Discovery")
    if venture.problem_statement:
        ps = venture.problem_statement
        lines.append(f"- **Problem:** {ps.problem_description}")
        lines.append(f"- **Target Segment:** {ps.affected_segment}")
        lines.append(f"- **Evidence Status:** `{ps.evidence_status.value}` (`{ps.evidence_source.value}`)")
    else:
        lines.append("_Problem statement not yet defined._")
    lines.append(f"- **Logged Interviews:** {len(venture.interviews)}")
    lines.append(f"- **Documented Personas:** {len(venture.personas)}")
    lines.append(f"- **Documented Pain Points:** {len(venture.pain_points)}")
    lines.append("")

    # 2. Market & Competitors
    lines.append("## 2. Market & Competitive Landscape")
    lines.append(f"- **Competitors / Alternatives Mapped:** {len(venture.competitors)}")
    if venture.market_sizing:
        ms = venture.market_sizing
        lines.append(
            f"- **Bottom-Up Sizing (`{ms.evidence_status.value}`):** "
            f"TAM ${float(ms.tam_usd):,.0f} | SAM ${float(ms.sam_usd):,.0f} | SOM ${float(ms.som_usd):,.0f}"
        )
        lines.append(f"- **Assumptions:** {ms.sources_and_assumptions}")
    else:
        lines.append("_Bottom-up TAM/SAM/SOM not estimated yet._")
    lines.append("")

    # 3. Business Model Canvas
    lines.append("## 3. Business Model Canvas")
    if venture.canvas_items:
        for item in venture.canvas_items:
            lines.append(
                f"- **{item.block.value.replace('_', ' ').title()}** "
                f"(`{item.evidence_status.value}`): {item.content}"
            )
    else:
        lines.append("_Business Model Canvas not populated yet._")
    lines.append("")

    # 4. MVP Scope
    mvp_analysis = compute_mvp_analysis(venture)
    lines.append("## 4. MVP Scope & Priorities")
    if venture.mvp_definition:
        lines.append(f"- **MVP:** {venture.mvp_definition.mvp_name} — {venture.mvp_definition.scope_summary}")
    lines.append(
        f"- **Completion:** {mvp_analysis.done_features}/{mvp_analysis.total_features} features done "
        f"({mvp_analysis.completion_pct}%)"
    )
    lines.append("")

    # 5. GTM & Acquisition
    gtm_analytics = compute_gtm_analytics(venture)
    lines.append("## 5. Go-To-Market & Acquisition Experiments")
    if venture.gtm_plan:
        lines.append(f"- **Beachhead:** {venture.gtm_plan.beachhead_segment}")
        lines.append(f"- **Channels:** {', '.join(venture.gtm_plan.primary_channels) or 'TBD'}")
    if gtm_analytics.has_measured_results:
        ft = gtm_analytics.funnel_totals
        lines.append(
            f"- **Observed Funnel:** Awareness {ft['awareness']} -> Leads {ft['leads']} -> "
            f"Qualified {ft['qualified_leads']} -> Conversions {ft['conversion']} -> Retained {ft['retention']}"
        )
    else:
        lines.append("_No actual acquisition experiment results recorded yet._")
    lines.append("")

    # 6. Financial Projections (Hypothetical)
    lines.append("## 6. Unit Economics & Financial Projections (Hypothetical)")
    if venture.financial_assumption:
        model = model_from_record(venture.financial_assumption)
        b = model.base
        lines.append(f"> _{model.projection_disclaimer}_")
        lines.append(
            f"- **Base Scenario:** ARPU ${b.arpu_monthly:.2f} | CAC ${b.cac:.2f} | LTV ${b.ltv:.2f} | "
            f"LTV:CAC {b.ltv_cac_ratio or 'N/A'} | Gross Margin {b.gross_margin_pct}% | "
            f"Runway {b.cash_runway_months if b.cash_runway_months is not None else '12+ (Cash Positive)'} mo"
        )
    else:
        lines.append("_Unit economics model not created yet._")
    lines.append("")

    # 7. Milestones & Blockers
    lines.append("## 7. 30 / 60 / 90-Day Milestones & Open Blockers")
    if venture.milestones:
        for ms in venture.milestones:
            lines.append(
                f"- **[{ms.horizon.value}]** {ms.title} — `{ms.status.value}` (Metric: {ms.success_metric})"
            )
    else:
        lines.append("_No milestones planned yet._")
    open_blockers = [b for b in venture.blockers if b.status != "resolved"]
    if open_blockers:
        lines.append("")
        lines.append("### Open Blockers")
        for b in open_blockers:
            lines.append(f"- **[{b.severity.upper()}]** {b.title}: {b.description}")

    return "\n".join(lines)
