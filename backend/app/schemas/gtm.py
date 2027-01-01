"""Pydantic v2 schemas for Go-To-Market Planner and 6-Stage Funnel Acquisition Experiments."""

from datetime import date, datetime
from decimal import Decimal
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import EvidenceSource, EvidenceStatus, ExperimentOutcome, ExperimentStatus


def _clean_list(values: list[str] | None) -> list[str]:
    if not values:
        return []
    return [v.strip() for v in values if v and v.strip()]


# ---- Structured Go-To-Market Plan ----
class GTMPlanUpsertRequest(BaseModel):
    beachhead_segment: str = Field(..., min_length=3, max_length=255)
    core_value_message: str = Field(..., min_length=10, max_length=2000)
    positioning_statement: str | None = Field(default=None, max_length=2000)
    pricing_approach: str | None = Field(default=None, max_length=2000)
    primary_channels: list[str] = Field(default_factory=list)
    marketing_strategy: str | None = Field(default=None, max_length=2000)
    sales_strategy: str | None = Field(default=None, max_length=2000)
    customer_onboarding: str | None = Field(default=None, max_length=2000)
    call_to_action: str | None = Field(default=None, max_length=255)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION

    @field_validator("primary_channels")
    @classmethod
    def clean_channels(cls, value: list[str]) -> list[str]:
        return _clean_list(value)


class GTMPlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    beachhead_segment: str
    core_value_message: str
    positioning_statement: str | None
    pricing_approach: str | None
    primary_channels: list[str]
    marketing_strategy: str | None
    sales_strategy: str | None
    customer_onboarding: str | None
    call_to_action: str | None
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    updated_at: datetime


# ---- Customer Acquisition Experiments ----
class GTMExperimentCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=180)
    experiment_type: str = Field(default="landing_page", max_length=60)
    channel: str = Field(..., min_length=2, max_length=120)
    target_audience: str | None = Field(default=None, max_length=255)
    hypothesis_text: str = Field(..., min_length=5, max_length=2000)
    success_criteria: str = Field(..., min_length=3, max_length=255)
    budget_usd: Decimal = Field(default=Decimal("0.00"), ge=0)
    status: ExperimentStatus = ExperimentStatus.PLANNED
    outcome: ExperimentOutcome = ExperimentOutcome.PENDING
    start_date: date | None = None
    end_date: date | None = None
    # 6-Stage Funnel Metrics (None until real data observed)
    visits_or_reached: int | None = Field(default=None, ge=0)
    engagements_or_replies: int | None = Field(default=None, ge=0)
    signups_or_leads: int | None = Field(default=None, ge=0)
    qualified_leads_count: int | None = Field(default=None, ge=0)
    conversions: int | None = Field(default=None, ge=0)
    retention_count: int | None = Field(default=None, ge=0)
    actual_outcome: str | None = Field(default=None, max_length=2000)
    qualitative_notes: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus = EvidenceStatus.UNVERIFIED
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION


class GTMExperimentUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=180)
    experiment_type: str | None = Field(default=None, max_length=60)
    channel: str | None = Field(default=None, min_length=2, max_length=120)
    target_audience: str | None = Field(default=None, max_length=255)
    hypothesis_text: str | None = Field(default=None, min_length=5, max_length=2000)
    success_criteria: str | None = Field(default=None, min_length=3, max_length=255)
    budget_usd: Decimal | None = Field(default=None, ge=0)
    status: ExperimentStatus | None = None
    outcome: ExperimentOutcome | None = None
    start_date: date | None = None
    end_date: date | None = None
    visits_or_reached: int | None = Field(default=None, ge=0)
    engagements_or_replies: int | None = Field(default=None, ge=0)
    signups_or_leads: int | None = Field(default=None, ge=0)
    qualified_leads_count: int | None = Field(default=None, ge=0)
    conversions: int | None = Field(default=None, ge=0)
    retention_count: int | None = Field(default=None, ge=0)
    actual_outcome: str | None = Field(default=None, max_length=2000)
    qualitative_notes: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus | None = None
    evidence_source: EvidenceSource | None = None


class GTMExperimentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    title: str
    experiment_type: str
    channel: str
    target_audience: str | None
    hypothesis_text: str
    success_criteria: str
    budget_usd: Decimal
    status: ExperimentStatus
    outcome: ExperimentOutcome
    start_date: date | None
    end_date: date | None
    visits_or_reached: int | None
    engagements_or_replies: int | None
    signups_or_leads: int | None
    qualified_leads_count: int | None
    conversions: int | None
    retention_count: int | None
    actual_outcome: str | None
    qualitative_notes: str | None
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    lead_conversion_rate_pct: float | None = None
    created_at: datetime
    updated_at: datetime


class ChannelPerformanceItem(BaseModel):
    channel: str
    experiments_count: int
    total_budget_usd: float
    awareness: int
    leads: int
    qualified_leads: int
    conversions: int
    retention: int
    lead_to_conversion_pct: float | None
    cost_per_lead_usd: float | None


class GTMAnalyticsResponse(BaseModel):
    total_experiments: int
    experiments_with_actuals: int
    has_measured_results: bool
    is_synthetic_demo: bool
    funnel_totals: dict[str, int]
    stage_conversion_rates_pct: dict[str, float | None]
    channel_performance: list[ChannelPerformanceItem]
