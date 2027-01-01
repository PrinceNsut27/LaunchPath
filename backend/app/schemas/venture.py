"""Venture workspace and Founder Dashboard Pydantic schemas."""

from datetime import datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import EvidenceStatus, VentureStage
from app.schemas.gtm import ChannelPerformanceItem


class VentureCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    one_liner: str = Field(..., min_length=5, max_length=300)
    industry: str | None = Field(default=None, max_length=120)
    business_idea: str | None = Field(default=None, max_length=2000)
    stage: VentureStage = VentureStage.IDEA
    initial_problem_hunch: str | None = Field(default=None, max_length=1500)
    target_segment_hunch: str | None = Field(default=None, max_length=255)

    @field_validator("name", "one_liner")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be blank.")
        return cleaned


class VentureUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    one_liner: str | None = Field(default=None, min_length=5, max_length=300)
    industry: str | None = Field(default=None, max_length=120)
    business_idea: str | None = Field(default=None, max_length=2000)
    stage: VentureStage | None = None
    is_archived: bool | None = None


class StageReadinessItem(BaseModel):
    stage_key: str
    label: str
    status: str  # red | amber | green
    summary: str


class KeyPainPointSummary(BaseModel):
    id: uuid.UUID
    title: str
    severity_score: int
    mentions_count: int
    evidence_status: EvidenceStatus
    category: str


class CompetitorSummaryItem(BaseModel):
    id: uuid.UUID
    name: str
    competitor_type: str
    pricing_model: str | None = None
    evidence_status: EvidenceStatus


class MarketOpportunitySummary(BaseModel):
    tam_usd: float
    sam_usd: float
    som_usd: float
    evidence_status: EvidenceStatus
    evidence_source: str


class UnvalidatedAssumptionItem(BaseModel):
    area: str
    statement: str
    evidence_status: EvidenceStatus


class FinancialHealthSnapshot(BaseModel):
    currency: str
    arpu_monthly: float
    cac: float
    ltv: float
    ltv_cac_ratio: float | None
    gross_margin_pct: float
    monthly_net_burn: float
    cash_runway_months: float | None
    is_hypothetical_projection: bool = True


class UpcomingMilestoneItem(BaseModel):
    id: uuid.UUID
    horizon: str
    title: str
    status: str
    target_date: str | None = None


class VentureMetricsSummary(BaseModel):
    total_startups: int
    personas_count: int
    pain_points_count: int
    interview_questions_count: int
    interviews_logged: int
    hypotheses_total: int
    hypotheses_validated: int
    competitors_mapped: int
    competitors_by_type: dict[str, int]
    competitor_highlights: list[CompetitorSummaryItem]
    market_segments_count: int
    market_opportunity: MarketOpportunitySummary | None
    key_market_insights: list[str]
    canvas_items_count: int
    canvas_blocks_filled: int
    business_model_completeness_pct: float
    mvp_features_count: int
    mvp_done_features: int
    mvp_completion_pct: float
    mvp_priorities_breakdown: dict[str, int]
    gtm_experiments_count: int
    gtm_experiments_by_status: dict[str, int]
    gtm_has_measured_results: bool
    gtm_funnel_totals: dict[str, int]
    channel_performance: list[ChannelPerformanceItem]
    milestones_open: int
    upcoming_milestones: list[UpcomingMilestoneItem]
    open_blockers_count: int
    fundraising_readiness_pct: float
    financial_health: FinancialHealthSnapshot | None
    important_recommendations: list[str]
    evidence_backed_count: int
    assumption_count: int
    evidence_status_counts: dict[str, int]
    unvalidated_assumptions: list[UnvalidatedAssumptionItem]
    validation_progress_pct: float
    overall_progress_pct: float
    key_pain_points: list[KeyPainPointSummary]
    pending_discovery_activities: list[str]
    next_recommended_action: str
    stage_readiness: list[StageReadinessItem]


class VentureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    owner_id: uuid.UUID
    name: str
    one_liner: str
    industry: str | None = None
    business_idea: str | None = None
    stage: VentureStage
    is_synthetic_demo: bool
    is_archived: bool
    created_at: datetime
    updated_at: datetime


class VentureDetailResponse(VentureResponse):
    summary: VentureMetricsSummary
