"""Pydantic v2 schemas for Market Research (Industry, Segments, Competitors, TAM/SAM/SOM)."""

from datetime import datetime
from decimal import Decimal
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import CompetitorType, EvidenceSource, EvidenceStatus


def _clean_list(values: list[str] | None) -> list[str]:
    if not values:
        return []
    return [v.strip() for v in values if v and v.strip()]


# ---- Industry Analysis ----
class IndustryAnalysisUpsertRequest(BaseModel):
    industry_name: str = Field(..., min_length=2, max_length=150)
    market_trends: str = Field(..., min_length=10, max_length=3000)
    growth_drivers: str | None = Field(default=None, max_length=2000)
    barriers_to_entry: str | None = Field(default=None, max_length=2000)
    market_opportunities: list[str] = Field(default_factory=list)
    research_sources: list[str] = Field(default_factory=list)
    market_assumptions: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.EXTERNAL_RESEARCH

    @field_validator("market_opportunities", "research_sources")
    @classmethod
    def clean_lists(cls, value: list[str]) -> list[str]:
        return _clean_list(value)


class IndustryAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    industry_name: str
    market_trends: str
    growth_drivers: str | None
    barriers_to_entry: str | None
    market_opportunities: list[str]
    research_sources: list[str]
    market_assumptions: str | None
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    updated_at: datetime


# ---- Customer Segment Analysis ----
class MarketSegmentCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    description: str = Field(..., min_length=5, max_length=2000)
    estimated_size: str | None = Field(default=None, max_length=120)
    urgency_score: int = Field(default=3, ge=1, le=5)
    willingness_to_pay: str | None = Field(default=None, max_length=120)
    current_alternatives: str | None = Field(default=None, max_length=2000)
    research_sources: str | None = Field(default=None, max_length=2000)
    market_assumptions: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION


class MarketSegmentUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    description: str | None = Field(default=None, min_length=5, max_length=2000)
    estimated_size: str | None = Field(default=None, max_length=120)
    urgency_score: int | None = Field(default=None, ge=1, le=5)
    willingness_to_pay: str | None = Field(default=None, max_length=120)
    current_alternatives: str | None = Field(default=None, max_length=2000)
    research_sources: str | None = Field(default=None, max_length=2000)
    market_assumptions: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus | None = None
    evidence_source: EvidenceSource | None = None


class MarketSegmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    name: str
    description: str
    estimated_size: str | None
    urgency_score: int
    willingness_to_pay: str | None
    current_alternatives: str | None
    research_sources: str | None
    market_assumptions: str | None
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    created_at: datetime
    updated_at: datetime


# ---- Competitors ----
class CompetitorCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    competitor_type: CompetitorType = CompetitorType.DIRECT
    target_segment: str | None = Field(default=None, max_length=200)
    pricing_model: str | None = Field(default=None, max_length=200)
    strengths: str | None = Field(default=None, max_length=2000)
    weaknesses: str | None = Field(default=None, max_length=2000)
    differentiation: str | None = Field(default=None, max_length=2000)
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus = EvidenceStatus.PARTIALLY_VALIDATED
    evidence_source: EvidenceSource = EvidenceSource.EXTERNAL_RESEARCH


class CompetitorUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    competitor_type: CompetitorType | None = None
    target_segment: str | None = Field(default=None, max_length=200)
    pricing_model: str | None = Field(default=None, max_length=200)
    strengths: str | None = Field(default=None, max_length=2000)
    weaknesses: str | None = Field(default=None, max_length=2000)
    differentiation: str | None = Field(default=None, max_length=2000)
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus | None = None
    evidence_source: EvidenceSource | None = None


class CompetitorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    name: str
    competitor_type: CompetitorType
    target_segment: str | None
    pricing_model: str | None
    strengths: str | None
    weaknesses: str | None
    differentiation: str | None
    source_url: str | None
    source_notes: str | None
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    created_at: datetime
    updated_at: datetime


# ---- Bottom-Up Market Sizing (TAM / SAM / SOM) ----
class MarketSizingUpsertRequest(BaseModel):
    target_population_count: int = Field(..., ge=0)
    sam_percentage: Decimal = Field(..., ge=0, le=100)
    som_percentage: Decimal = Field(..., ge=0, le=100)
    annual_arpu_usd: Decimal = Field(..., ge=0)
    sources_and_assumptions: str = Field(..., min_length=10, max_length=3000)
    research_sources: list[str] = Field(default_factory=list)
    market_opportunities: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION

    @field_validator("research_sources")
    @classmethod
    def clean_sources(cls, value: list[str]) -> list[str]:
        return _clean_list(value)


class MarketSizingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    target_population_count: int
    sam_percentage: Decimal
    som_percentage: Decimal
    annual_arpu_usd: Decimal
    tam_usd: Decimal
    sam_usd: Decimal
    som_usd: Decimal
    sources_and_assumptions: str
    research_sources: list[str]
    market_opportunities: str | None
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    updated_at: datetime
