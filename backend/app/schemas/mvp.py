"""Pydantic v2 schemas for MVP Definition, Product Features, and Impact-vs-Effort Analysis."""

from datetime import date, datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import EvidenceSource, EvidenceStatus, FeatureDevStatus, MoscowPriority


def _clean_list(values: list[str] | None) -> list[str]:
    if not values:
        return []
    return [v.strip() for v in values if v and v.strip()]


# ---- MVP Definition ----
class MVPDefinitionUpsertRequest(BaseModel):
    mvp_name: str = Field(..., min_length=2, max_length=180)
    core_hypothesis: str = Field(..., min_length=10, max_length=2000)
    scope_summary: str = Field(..., min_length=10, max_length=3000)
    target_launch_date: date | None = None
    success_criteria: str | None = Field(default=None, max_length=2000)
    out_of_scope_notes: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION


class MVPDefinitionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    mvp_name: str
    core_hypothesis: str
    scope_summary: str
    target_launch_date: date | None
    success_criteria: str | None
    out_of_scope_notes: str | None
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    updated_at: datetime


# ---- Product Features ----
class MVPFeatureCreateRequest(BaseModel):
    linked_hypothesis_id: uuid.UUID | None = None
    title: str = Field(..., min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=2000)
    user_story: str | None = Field(default=None, max_length=1500)
    moscow: MoscowPriority = MoscowPriority.SHOULD
    dev_status: FeatureDevStatus = FeatureDevStatus.BACKLOG
    user_value_score: int = Field(..., ge=1, le=5)
    learning_value_score: int = Field(..., ge=1, le=5)
    build_effort_score: int = Field(..., ge=1, le=5)
    dependencies: list[str] = Field(default_factory=list)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION

    @field_validator("dependencies")
    @classmethod
    def clean_deps(cls, value: list[str]) -> list[str]:
        return _clean_list(value)


class MVPFeatureUpdateRequest(BaseModel):
    linked_hypothesis_id: uuid.UUID | None = None
    title: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=2000)
    user_story: str | None = Field(default=None, max_length=1500)
    moscow: MoscowPriority | None = None
    dev_status: FeatureDevStatus | None = None
    user_value_score: int | None = Field(default=None, ge=1, le=5)
    learning_value_score: int | None = Field(default=None, ge=1, le=5)
    build_effort_score: int | None = Field(default=None, ge=1, le=5)
    dependencies: list[str] | None = None
    evidence_status: EvidenceStatus | None = None
    evidence_source: EvidenceSource | None = None


class MVPFeatureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    linked_hypothesis_id: uuid.UUID | None
    title: str
    description: str | None
    user_story: str | None
    moscow: MoscowPriority
    dev_status: FeatureDevStatus
    user_value_score: int
    learning_value_score: int
    build_effort_score: int
    dependencies: list[str]
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    impact_score: float = 0.0
    priority_score: float = 0.0
    quadrant: str = "Quick Win"
    created_at: datetime
    updated_at: datetime


class MVPAnalysisResponse(BaseModel):
    total_features: int
    done_features: int
    completion_pct: float
    must_count: int
    priorities_breakdown: dict[str, int]
    status_breakdown: dict[str, int]
    quadrant_breakdown: dict[str, int]
    scope_warnings: list[str]
    ranked_features: list[MVPFeatureResponse]
