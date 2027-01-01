"""Go-To-Market Planner and 6-Stage Acquisition Experiment Analytics service."""

import uuid

import pandas as pd
from sqlalchemy.orm import Session

from app.exceptions import NotFoundError
from app.models.enums import EvidenceSource
from app.models.gtm import GTMExperiment, GTMPlan
from app.models.venture import Venture
from app.schemas.gtm import (
    ChannelPerformanceItem,
    GTMAnalyticsResponse,
    GTMExperimentCreateRequest,
    GTMExperimentResponse,
    GTMExperimentUpdateRequest,
    GTMPlanUpsertRequest,
)


def _serialize_experiment(exp: GTMExperiment) -> GTMExperimentResponse:
    conv_rate = None
    if exp.signups_or_leads and exp.signups_or_leads > 0 and exp.conversions is not None:
        conv_rate = round((exp.conversions / exp.signups_or_leads) * 100.0, 2)
    return GTMExperimentResponse(
        id=exp.id,
        venture_id=exp.venture_id,
        title=exp.title,
        experiment_type=exp.experiment_type,
        channel=exp.channel,
        target_audience=exp.target_audience,
        hypothesis_text=exp.hypothesis_text,
        success_criteria=exp.success_criteria,
        budget_usd=exp.budget_usd,
        status=exp.status,
        outcome=exp.outcome,
        start_date=exp.start_date,
        end_date=exp.end_date,
        visits_or_reached=exp.visits_or_reached,
        engagements_or_replies=exp.engagements_or_replies,
        signups_or_leads=exp.signups_or_leads,
        qualified_leads_count=exp.qualified_leads_count,
        conversions=exp.conversions,
        retention_count=exp.retention_count,
        actual_outcome=exp.actual_outcome,
        qualitative_notes=exp.qualitative_notes,
        evidence_status=exp.evidence_status,
        evidence_source=exp.evidence_source,
        lead_conversion_rate_pct=conv_rate,
        created_at=exp.created_at,
        updated_at=exp.updated_at,
    )


# ---- Structured GTM Plan ----
def upsert_gtm_plan(db: Session, venture: Venture, payload: GTMPlanUpsertRequest) -> GTMPlan:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    existing = venture.gtm_plan
    if existing is None:
        existing = GTMPlan(venture_id=venture.id, **data)
        db.add(existing)
    else:
        for key, value in data.items():
            setattr(existing, key, value)
    db.commit()
    db.refresh(existing)
    return existing


# ---- Acquisition Experiments ----
def list_experiments(db: Session, venture: Venture) -> list[GTMExperimentResponse]:
    rows = (
        db.query(GTMExperiment)
        .filter(GTMExperiment.venture_id == venture.id)
        .order_by(GTMExperiment.created_at.desc())
        .all()
    )
    return [_serialize_experiment(e) for e in rows]


def create_experiment(
    db: Session, venture: Venture, payload: GTMExperimentCreateRequest
) -> GTMExperimentResponse:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    exp = GTMExperiment(venture_id=venture.id, **data)
    db.add(exp)
    db.commit()
    db.refresh(exp)
    return _serialize_experiment(exp)


def update_experiment(
    db: Session, venture: Venture, exp_id: uuid.UUID, payload: GTMExperimentUpdateRequest
) -> GTMExperimentResponse:
    exp = (
        db.query(GTMExperiment)
        .filter(GTMExperiment.id == exp_id, GTMExperiment.venture_id == venture.id)
        .first()
    )
    if exp is None:
        raise NotFoundError("Acquisition experiment not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(exp, key, value)
    db.commit()
    db.refresh(exp)
    return _serialize_experiment(exp)


def delete_experiment(db: Session, venture: Venture, exp_id: uuid.UUID) -> None:
    exp = (
        db.query(GTMExperiment)
        .filter(GTMExperiment.id == exp_id, GTMExperiment.venture_id == venture.id)
        .first()
    )
    if exp is None:
        raise NotFoundError("Acquisition experiment not found.")
    db.delete(exp)
    db.commit()


# ---- 6-Stage Funnel & Channel Performance Analytics (Strictly From Logged Actuals) ----
def compute_gtm_analytics(venture: Venture) -> GTMAnalyticsResponse:
    experiments = venture.gtm_experiments
    measured = [
        e
        for e in experiments
        if any(
            v is not None
            for v in (
                e.visits_or_reached,
                e.engagements_or_replies,
                e.signups_or_leads,
                e.qualified_leads_count,
                e.conversions,
                e.retention_count,
            )
        )
    ]

    empty_funnel = {
        "awareness": 0,
        "interest": 0,
        "leads": 0,
        "qualified_leads": 0,
        "conversion": 0,
        "retention": 0,
    }
    empty_rates = {
        "awareness_to_interest": None,
        "interest_to_leads": None,
        "leads_to_qualified": None,
        "qualified_to_conversion": None,
        "conversion_to_retention": None,
    }

    if not measured:
        return GTMAnalyticsResponse(
            total_experiments=len(experiments),
            experiments_with_actuals=0,
            has_measured_results=False,
            is_synthetic_demo=venture.is_synthetic_demo,
            funnel_totals=empty_funnel,
            stage_conversion_rates_pct=empty_rates,
            channel_performance=[],
        )

    df = pd.DataFrame(
        [
            {
                "channel": e.channel.strip(),
                "budget": float(e.budget_usd or 0),
                "awareness": int(e.visits_or_reached or 0),
                "interest": int(e.engagements_or_replies or 0),
                "leads": int(e.signups_or_leads or 0),
                "qualified_leads": int(e.qualified_leads_count or 0),
                "conversion": int(e.conversions or 0),
                "retention": int(e.retention_count or 0),
            }
            for e in measured
        ]
    )

    funnel_totals = {
        "awareness": int(df["awareness"].sum()),
        "interest": int(df["interest"].sum()),
        "leads": int(df["leads"].sum()),
        "qualified_leads": int(df["qualified_leads"].sum()),
        "conversion": int(df["conversion"].sum()),
        "retention": int(df["retention"].sum()),
    }

    def _pct(num: int, den: int) -> float | None:
        return round((num / den) * 100.0, 2) if den > 0 else None

    stage_rates = {
        "awareness_to_interest": _pct(funnel_totals["interest"], funnel_totals["awareness"]),
        "interest_to_leads": _pct(funnel_totals["leads"], funnel_totals["interest"]),
        "leads_to_qualified": _pct(funnel_totals["qualified_leads"], funnel_totals["leads"]),
        "qualified_to_conversion": _pct(funnel_totals["conversion"], funnel_totals["qualified_leads"]),
        "conversion_to_retention": _pct(funnel_totals["retention"], funnel_totals["conversion"]),
    }

    grouped = (
        df.groupby("channel", as_index=False)
        .agg(
            experiments_count=("awareness", "count"),
            total_budget_usd=("budget", "sum"),
            awareness=("awareness", "sum"),
            leads=("leads", "sum"),
            qualified_leads=("qualified_leads", "sum"),
            conversions=("conversion", "sum"),
            retention=("retention", "sum"),
        )
        .sort_values(by=["conversions", "leads"], ascending=[False, False])
    )

    channel_perf: list[ChannelPerformanceItem] = []
    for _, row in grouped.iterrows():
        leads = int(row["leads"])
        convs = int(row["conversions"])
        budget = round(float(row["total_budget_usd"]), 2)
        channel_perf.append(
            ChannelPerformanceItem(
                channel=str(row["channel"]),
                experiments_count=int(row["experiments_count"]),
                total_budget_usd=budget,
                awareness=int(row["awareness"]),
                leads=leads,
                qualified_leads=int(row["qualified_leads"]),
                conversions=convs,
                retention=int(row["retention"]),
                lead_to_conversion_pct=_pct(convs, leads),
                cost_per_lead_usd=round(budget / leads, 2) if leads > 0 else None,
            )
        )

    return GTMAnalyticsResponse(
        total_experiments=len(experiments),
        experiments_with_actuals=len(measured),
        has_measured_results=True,
        is_synthetic_demo=venture.is_synthetic_demo,
        funnel_totals=funnel_totals,
        stage_conversion_rates_pct=stage_rates,
        channel_performance=channel_perf,
    )
