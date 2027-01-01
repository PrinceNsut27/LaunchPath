"""Venture workspace CRUD and Founder Dashboard readiness summary service."""

from sqlalchemy.orm import Session

from app.models.discovery import ProblemStatement
from app.models.enums import (
    CanvasBlock,
    CompetitorType,
    EvidenceSource,
    EvidenceStatus,
    ExperimentStatus,
    HypothesisStatus,
    MilestoneStatus,
)
from app.models.user import User
from app.models.venture import Venture
from app.schemas.venture import (
    CompetitorSummaryItem,
    FinancialHealthSnapshot,
    KeyPainPointSummary,
    MarketOpportunitySummary,
    StageReadinessItem,
    UnvalidatedAssumptionItem,
    UpcomingMilestoneItem,
    VentureCreateRequest,
    VentureDetailResponse,
    VentureMetricsSummary,
    VentureUpdateRequest,
)
from app.services.financial_service import model_from_record
from app.services.gtm_service import compute_gtm_analytics
from app.services.mvp_service import compute_mvp_analysis

_REAL_EVIDENCE_SOURCES = {
    EvidenceSource.CUSTOMER_INTERVIEW,
    EvidenceSource.EXTERNAL_RESEARCH,
    EvidenceSource.EXPERIMENT_RESULT,
}


def list_user_ventures(db: Session, user: User, include_archived: bool = False) -> list[Venture]:
    """Return ventures owned by the current user, newest first."""
    query = db.query(Venture).filter(Venture.owner_id == user.id)
    if not include_archived:
        query = query.filter(Venture.is_archived.is_(False))
    return query.order_by(Venture.created_at.desc()).all()


def create_venture(db: Session, user: User, payload: VentureCreateRequest) -> Venture:
    """Create a new venture workspace and optionally seed its initial problem hunch."""
    venture = Venture(
        owner_id=user.id,
        name=payload.name,
        one_liner=payload.one_liner,
        industry=payload.industry.strip() if payload.industry else None,
        business_idea=payload.business_idea.strip() if payload.business_idea else None,
        stage=payload.stage,
        is_synthetic_demo=False,
    )
    db.add(venture)
    db.flush()

    if payload.initial_problem_hunch and payload.initial_problem_hunch.strip():
        problem = ProblemStatement(
            venture_id=venture.id,
            problem_description=payload.initial_problem_hunch.strip(),
            affected_segment=(payload.target_segment_hunch or "To be defined").strip(),
            evidence_status=EvidenceStatus.ASSUMPTION,
            evidence_source=EvidenceSource.FOUNDER_ASSUMPTION,
        )
        db.add(problem)

    db.commit()
    db.refresh(venture)
    return venture


def update_venture(db: Session, venture: Venture, payload: VentureUpdateRequest) -> Venture:
    """Apply partial updates to an owned venture."""
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        if isinstance(value, str):
            value = value.strip() or None
        setattr(venture, field, value)
    db.commit()
    db.refresh(venture)
    return venture


def delete_venture(db: Session, venture: Venture) -> None:
    """Permanently delete an owned venture and cascade its child records."""
    db.delete(venture)
    db.commit()


def build_venture_summary(venture: Venture, total_startups: int = 1) -> VentureMetricsSummary:
    """Compute honest dashboard metrics, validation progress, and pending discovery activities."""
    personas_count = len(venture.personas)
    pain_points_count = len(venture.pain_points)
    interview_questions_count = len(venture.interview_questions)
    interviews_logged = len(venture.interviews)
    hypotheses_total = len(venture.hypotheses)
    hypotheses_validated = sum(
        1 for h in venture.hypotheses if h.status == HypothesisStatus.VALIDATED
    )
    competitors_mapped = len(venture.competitors)
    canvas_items_count = len(venture.canvas_items)
    mvp_features_count = len(venture.mvp_features)
    gtm_experiments_count = len(venture.gtm_experiments)
    completed_experiments = sum(
        1
        for exp in venture.gtm_experiments
        if exp.status == ExperimentStatus.COMPLETED and exp.visits_or_reached is not None
    )
    milestones_open = sum(1 for m in venture.milestones if m.status != MilestoneStatus.DONE)

    # Evidence provenance & evidence status counts across findings
    sources: list[EvidenceSource] = []
    evidence_status_counts = {s.value: 0 for s in EvidenceStatus}

    if venture.problem_statement is not None:
        sources.append(venture.problem_statement.evidence_source)
        evidence_status_counts[venture.problem_statement.evidence_status.value] += 1
    for p in venture.personas:
        sources.append(p.evidence_source)
        evidence_status_counts[p.evidence_status.value] += 1
    for pp in venture.pain_points:
        sources.append(pp.evidence_source)
        evidence_status_counts[pp.evidence_status.value] += 1
    for h in venture.hypotheses:
        sources.append(h.evidence_source)
        evidence_status_counts[h.evidence_status.value] += 1
    for i in venture.interviews:
        evidence_status_counts[i.evidence_status.value] += 1

    sources.extend(c.evidence_source for c in venture.canvas_items)
    for c in venture.canvas_items:
        evidence_status_counts[c.evidence_status.value] += 1
    sources.extend(f.evidence_source for f in venture.mvp_features)
    if venture.industry_analysis is not None:
        sources.append(venture.industry_analysis.evidence_source)
        evidence_status_counts[venture.industry_analysis.evidence_status.value] += 1
    for seg in venture.market_segments:
        sources.append(seg.evidence_source)
        evidence_status_counts[seg.evidence_status.value] += 1
    for comp in venture.competitors:
        sources.append(comp.evidence_source)
        evidence_status_counts[comp.evidence_status.value] += 1
    if venture.market_sizing is not None:
        sources.append(venture.market_sizing.evidence_source)
        evidence_status_counts[venture.market_sizing.evidence_status.value] += 1
    if venture.financial_assumption is not None:
        fin = venture.financial_assumption
        sources.extend([fin.arpu_source, fin.cogs_source, fin.cac_source, fin.churn_source])

    evidence_backed_count = sum(1 for s in sources if s in _REAL_EVIDENCE_SOURCES)
    assumption_count = sum(1 for s in sources if s == EvidenceSource.FOUNDER_ASSUMPTION)

    # Competitor landscape breakdown
    competitors_by_type = {ct.value: 0 for ct in CompetitorType}
    for comp in venture.competitors:
        competitors_by_type[comp.competitor_type.value] += 1
    competitor_highlights = [
        CompetitorSummaryItem(
            id=comp.id,
            name=comp.name,
            competitor_type=comp.competitor_type.value,
            pricing_model=comp.pricing_model,
            evidence_status=comp.evidence_status,
        )
        for comp in venture.competitors[:6]
    ]

    # Market opportunity (strictly from user-entered bottom-up sizing, never fabricated)
    market_opportunity = None
    if venture.market_sizing is not None:
        ms = venture.market_sizing
        market_opportunity = MarketOpportunitySummary(
            tam_usd=float(ms.tam_usd),
            sam_usd=float(ms.sam_usd),
            som_usd=float(ms.som_usd),
            evidence_status=ms.evidence_status,
            evidence_source=ms.evidence_source.value,
        )

    # Key market insights (opportunities & trends documented by the founder)
    key_market_insights: list[str] = []
    if venture.industry_analysis is not None:
        key_market_insights.extend(venture.industry_analysis.market_opportunities[:4])
        if not key_market_insights and venture.industry_analysis.market_trends:
            key_market_insights.append(venture.industry_analysis.market_trends[:220])
    if venture.market_sizing is not None and venture.market_sizing.market_opportunities:
        key_market_insights.append(venture.market_sizing.market_opportunities[:220])

    # Business model canvas completeness (out of 9 blocks)
    filled_blocks_set = {c.block.value for c in venture.canvas_items}
    canvas_blocks_filled = len(filled_blocks_set)
    business_model_completeness_pct = round(
        (canvas_blocks_filled / len(CanvasBlock)) * 100.0, 1
    )

    # Unvalidated assumptions across Discovery, Market & Business Model
    unvalidated_statuses = {EvidenceStatus.ASSUMPTION, EvidenceStatus.UNVERIFIED}
    unvalidated_assumptions: list[UnvalidatedAssumptionItem] = []
    if (
        venture.problem_statement is not None
        and venture.problem_statement.evidence_status in unvalidated_statuses
    ):
        unvalidated_assumptions.append(
            UnvalidatedAssumptionItem(
                area="Problem Statement",
                statement=venture.problem_statement.problem_description[:140],
                evidence_status=venture.problem_statement.evidence_status,
            )
        )
    for h in venture.hypotheses:
        if h.evidence_status in unvalidated_statuses:
            unvalidated_assumptions.append(
                UnvalidatedAssumptionItem(
                    area="Hypothesis",
                    statement=h.statement[:140],
                    evidence_status=h.evidence_status,
                )
            )
    if (
        venture.market_sizing is not None
        and venture.market_sizing.evidence_status in unvalidated_statuses
    ):
        unvalidated_assumptions.append(
            UnvalidatedAssumptionItem(
                area="Market Sizing",
                statement=venture.market_sizing.sources_and_assumptions[:140],
                evidence_status=venture.market_sizing.evidence_status,
            )
        )
    for c in venture.canvas_items:
        if c.evidence_status in unvalidated_statuses:
            unvalidated_assumptions.append(
                UnvalidatedAssumptionItem(
                    area=f"Canvas: {c.block.value.replace('_', ' ').title()}",
                    statement=c.content[:140],
                    evidence_status=c.evidence_status,
                )
            )
    unvalidated_assumptions = unvalidated_assumptions[:12]

    # Validation progress % (based on hypotheses validated or discovery findings verified/partially validated)
    if hypotheses_total > 0:
        validation_progress_pct = round((hypotheses_validated / hypotheses_total) * 100.0, 1)
    else:
        total_status_items = sum(evidence_status_counts.values())
        if total_status_items > 0:
            validated_items = (
                evidence_status_counts[EvidenceStatus.VERIFIED.value]
                + 0.5 * evidence_status_counts[EvidenceStatus.PARTIALLY_VALIDATED.value]
            )
            validation_progress_pct = round((validated_items / total_status_items) * 100.0, 1)
        else:
            validation_progress_pct = 0.0

    # Key pain points (top 5 by severity then mentions)
    sorted_pains = sorted(
        venture.pain_points,
        key=lambda pp: (pp.severity_score, pp.mentions_count),
        reverse=True,
    )[:5]
    key_pain_points = [
        KeyPainPointSummary(
            id=pp.id,
            title=pp.title,
            severity_score=pp.severity_score,
            mentions_count=pp.mentions_count,
            evidence_status=pp.evidence_status,
            category=pp.category.value,
        )
        for pp in sorted_pains
    ]

    # Pending discovery activities checklist
    pending_discovery_activities: list[str] = []
    if not venture.industry or not venture.business_idea:
        pending_discovery_activities.append("Complete startup industry and business idea description.")
    if venture.problem_statement is None:
        pending_discovery_activities.append("Define the core problem statement and target audience.")
    if personas_count == 0:
        pending_discovery_activities.append("Create at least 1 target customer persona.")
    if pain_points_count == 0:
        pending_discovery_activities.append("Document initial customer pain points with severity scores.")
    if interview_questions_count < 3:
        pending_discovery_activities.append(
            f"Prepare non-leading customer interview questions ({interview_questions_count}/3 minimum)."
        )
    if interviews_logged < 5:
        pending_discovery_activities.append(
            f"Conduct and record real customer interviews ({interviews_logged}/5 target)."
        )
    if hypotheses_total == 0:
        pending_discovery_activities.append("Add testable discovery hypotheses to track validation.")
    elif hypotheses_validated == 0:
        pending_discovery_activities.append("Link interview evidence to validate or invalidate hypotheses.")

    # MVP & GTM Phase 5 analytics
    mvp_analysis = compute_mvp_analysis(venture)
    gtm_analytics = compute_gtm_analytics(venture)
    gtm_experiments_by_status = {s.value: 0 for s in ExperimentStatus}
    for exp in venture.gtm_experiments:
        gtm_experiments_by_status[exp.status.value] += 1

    # Phase 6 & 7: Financial Health Snapshot, Upcoming Milestones, Blockers, Fundraising & Recommendations
    financial_health = None
    if venture.financial_assumption is not None:
        fin_model = model_from_record(venture.financial_assumption)
        b = fin_model.base
        financial_health = FinancialHealthSnapshot(
            currency=fin_model.currency,
            arpu_monthly=b.arpu_monthly,
            cac=b.cac,
            ltv=b.ltv,
            ltv_cac_ratio=b.ltv_cac_ratio,
            gross_margin_pct=b.gross_margin_pct,
            monthly_net_burn=b.month_1_net_burn,
            cash_runway_months=b.cash_runway_months,
            is_hypothetical_projection=True,
        )

    open_milestones = [m for m in venture.milestones if m.status != MilestoneStatus.DONE]
    upcoming_milestones = [
        UpcomingMilestoneItem(
            id=m.id,
            horizon=m.horizon.value,
            title=m.title,
            status=m.status.value,
            target_date=m.target_date.isoformat() if m.target_date else None,
        )
        for m in open_milestones[:5]
    ]
    open_blockers_count = sum(1 for blk in venture.blockers if blk.status != "resolved")
    if venture.fundraising_items:
        done_fr = sum(1 for item in venture.fundraising_items if item.is_completed)
        fundraising_readiness_pct = round((done_fr / len(venture.fundraising_items)) * 100.0, 1)
    else:
        fundraising_readiness_pct = 0.0

    important_recommendations: list[str] = []
    if open_blockers_count > 0:
        important_recommendations.append(
            f"Resolve {open_blockers_count} open startup blocker(s) in Stage 7 (Incubation)."
        )
    if interviews_logged < 5:
        important_recommendations.append(
            f"Log {5 - interviews_logged} more real customer interview(s) to validate problem urgency."
        )
    if not gtm_analytics.has_measured_results:
        important_recommendations.append(
            "Run at least 1 customer acquisition experiment and log actual funnel metrics."
        )
    if financial_health is None:
        important_recommendations.append(
            "Model basic CAC, LTV, burn, and runway assumptions in Stage 6 (Unit Economics)."
        )
    elif financial_health.ltv_cac_ratio is not None and financial_health.ltv_cac_ratio < 3.0:
        important_recommendations.append(
            f"Modeled LTV:CAC ({financial_health.ltv_cac_ratio}x) is under 3.0x—review pricing or CAC."
        )
    if not important_recommendations:
        important_recommendations.append(
            "Export your evidence-based Venture Brief in Stage 7 for your next mentor review."
        )

    # Stage readiness rules
    if interviews_logged >= 5 and hypotheses_validated >= 2:
        s1_status, s1_summary = "green", f"{interviews_logged} interviews, {hypotheses_validated} validated"
    elif (
        interviews_logged > 0
        or venture.problem_statement is not None
        or personas_count > 0
        or pain_points_count > 0
        or hypotheses_total > 0
    ):
        s1_status = "amber"
        s1_summary = f"{interviews_logged}/5 interviews · {personas_count} personas · {pain_points_count} pain points"
    else:
        s1_status, s1_summary = "red", "No problem statement, personas, or interviews yet"

    if competitors_mapped >= 3 and venture.market_sizing is not None:
        s2_status, s2_summary = "green", f"{competitors_mapped} alternatives + market sizing"
    elif competitors_mapped > 0 or venture.market_sizing is not None:
        s2_status, s2_summary = "amber", f"{competitors_mapped} alternatives mapped"
    else:
        s2_status, s2_summary = "red", "No competitors or market sizing yet"

    if canvas_blocks_filled >= 9:
        s3_status = "green" if all(c.evidence_status not in unvalidated_statuses for c in venture.canvas_items) else "amber"
        s3_summary = f"9/9 blocks filled ({canvas_items_count} entries)"
    elif canvas_blocks_filled > 0:
        s3_status, s3_summary = "amber", f"{canvas_blocks_filled}/9 blocks filled ({canvas_items_count} entries)"
    else:
        s3_status, s3_summary = "red", "Canvas not started (0/9 blocks)"

    if mvp_features_count > 0:
        grounded = sum(1 for f in venture.mvp_features if f.linked_hypothesis_id is not None)
        s4_status = "green" if grounded == mvp_features_count else "amber"
        s4_summary = f"{mvp_features_count} features ({grounded} linked to hypotheses)"
    else:
        s4_status, s4_summary = "red", "No MVP features defined"

    if completed_experiments >= 1:
        s5_status, s5_summary = "green", f"{completed_experiments} completed experiment(s)"
    elif gtm_experiments_count > 0 or venture.gtm_plan is not None:
        s5_status, s5_summary = "amber", f"{gtm_experiments_count} planned experiment(s)"
    else:
        s5_status, s5_summary = "red", "No GTM plan or experiments yet"

    if venture.financial_assumption is not None:
        fin_sources = [
            venture.financial_assumption.arpu_source,
            venture.financial_assumption.cogs_source,
            venture.financial_assumption.cac_source,
            venture.financial_assumption.churn_source,
        ]
        backed_fin = sum(1 for s in fin_sources if s in _REAL_EVIDENCE_SOURCES)
        s6_status = "green" if backed_fin >= 1 else "amber"
        s6_summary = f"{backed_fin}/4 core inputs backed by evidence"
    else:
        s6_status, s6_summary = "red", "Unit economics not modeled yet"

    if len(venture.milestones) > 0 and len(venture.mentor_feedback) > 0:
        s7_status, s7_summary = "green", f"{milestones_open} open milestones, {len(venture.mentor_feedback)} mentor logs"
    elif len(venture.milestones) > 0:
        s7_status, s7_summary = "amber", f"{milestones_open} open milestones"
    else:
        s7_status, s7_summary = "red", "No milestones or mentor logs yet"

    stage_readiness = [
        StageReadinessItem(stage_key="discovery", label="1. Problem & Discovery", status=s1_status, summary=s1_summary),
        StageReadinessItem(stage_key="market", label="2. Market & Competitors", status=s2_status, summary=s2_summary),
        StageReadinessItem(stage_key="canvas", label="3. Business Model", status=s3_status, summary=s3_summary),
        StageReadinessItem(stage_key="mvp", label="4. MVP Scope", status=s4_status, summary=s4_summary),
        StageReadinessItem(stage_key="gtm", label="5. GTM Experiments", status=s5_status, summary=s5_summary),
        StageReadinessItem(stage_key="financials", label="6. Unit Economics", status=s6_status, summary=s6_summary),
        StageReadinessItem(stage_key="incubation", label="7. Milestones & Brief", status=s7_status, summary=s7_summary),
    ]

    score_map = {"green": 1.0, "amber": 0.5, "red": 0.0}
    overall_progress_pct = round(
        (sum(score_map[s.status] for s in stage_readiness) / len(stage_readiness)) * 100.0,
        1,
    )

    if pending_discovery_activities:
        next_action = pending_discovery_activities[0]
    elif competitors_mapped < 3:
        next_action = "Map at least 3 direct/indirect alternatives or workarounds in Stage 2 (Market)."
    elif canvas_items_count == 0:
        next_action = "Draft your Business Model Canvas in Stage 3."
    elif mvp_features_count == 0:
        next_action = "Prioritize the smallest testable MVP features in Stage 4."
    else:
        next_action = "Run a real acquisition experiment in Stage 5 or model unit economics in Stage 6."

    return VentureMetricsSummary(
        total_startups=total_startups,
        personas_count=personas_count,
        pain_points_count=pain_points_count,
        interview_questions_count=interview_questions_count,
        interviews_logged=interviews_logged,
        hypotheses_total=hypotheses_total,
        hypotheses_validated=hypotheses_validated,
        competitors_mapped=competitors_mapped,
        competitors_by_type=competitors_by_type,
        competitor_highlights=competitor_highlights,
        market_segments_count=len(venture.market_segments),
        market_opportunity=market_opportunity,
        key_market_insights=key_market_insights,
        canvas_items_count=canvas_items_count,
        canvas_blocks_filled=canvas_blocks_filled,
        business_model_completeness_pct=business_model_completeness_pct,
        mvp_features_count=mvp_features_count,
        mvp_done_features=mvp_analysis.done_features,
        mvp_completion_pct=mvp_analysis.completion_pct,
        mvp_priorities_breakdown=mvp_analysis.priorities_breakdown,
        gtm_experiments_count=gtm_experiments_count,
        gtm_experiments_by_status=gtm_experiments_by_status,
        gtm_has_measured_results=gtm_analytics.has_measured_results,
        gtm_funnel_totals=gtm_analytics.funnel_totals,
        channel_performance=gtm_analytics.channel_performance,
        milestones_open=milestones_open,
        upcoming_milestones=upcoming_milestones,
        open_blockers_count=open_blockers_count,
        fundraising_readiness_pct=fundraising_readiness_pct,
        financial_health=financial_health,
        important_recommendations=important_recommendations,
        evidence_backed_count=evidence_backed_count,
        assumption_count=assumption_count,
        evidence_status_counts=evidence_status_counts,
        unvalidated_assumptions=unvalidated_assumptions,
        validation_progress_pct=validation_progress_pct,
        overall_progress_pct=overall_progress_pct,
        key_pain_points=key_pain_points,
        pending_discovery_activities=pending_discovery_activities,
        next_recommended_action=next_action,
        stage_readiness=stage_readiness,
    )


def get_venture_detail(db: Session, venture: Venture) -> VentureDetailResponse:
    """Serialize a venture together with its computed dashboard summary."""
    total_startups = (
        db.query(Venture)
        .filter(Venture.owner_id == venture.owner_id, Venture.is_archived.is_(False))
        .count()
    )
    return VentureDetailResponse(
        id=venture.id,
        owner_id=venture.owner_id,
        name=venture.name,
        one_liner=venture.one_liner,
        industry=venture.industry,
        business_idea=venture.business_idea,
        stage=venture.stage,
        is_synthetic_demo=venture.is_synthetic_demo,
        is_archived=venture.is_archived,
        created_at=venture.created_at,
        updated_at=venture.updated_at,
        summary=build_venture_summary(venture, total_startups=total_startups),
    )
