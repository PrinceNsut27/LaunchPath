"""Pydantic v2 schemas for Customer Discovery and Evidence Management."""

from datetime import date, datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import (
    EvidenceSource,
    EvidenceStatus,
    FeedbackCategory,
    HypothesisStatus,
    SupportDirection,
)


def _clean_string_list(values: list[str] | None) -> list[str]:
    if not values:
        return []
    return [item.strip() for item in values if item and item.strip()]


# ---- Problem Statement & Target Audience ----
class ProblemStatementUpsertRequest(BaseModel):
    problem_description: str = Field(..., min_length=10, max_length=3000)
    affected_segment: str = Field(..., min_length=2, max_length=255)
    target_audience_details: str | None = Field(default=None, max_length=2000)
    frequency: str | None = Field(default=None, max_length=100)
    severity_score: int | None = Field(default=None, ge=1, le=5)
    current_workaround: str | None = Field(default=None, max_length=2000)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)


class ProblemStatementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    problem_description: str
    affected_segment: str
    target_audience_details: str | None
    frequency: str | None
    severity_score: int | None
    current_workaround: str | None
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    source_url: str | None
    source_notes: str | None
    updated_at: datetime


# ---- Customer Personas ----
class PersonaCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    target_audience: str | None = Field(default=None, max_length=255)
    role_context: str = Field(..., min_length=5, max_length=2000)
    top_pains: list[str] = Field(default_factory=list)
    current_tools: list[str] = Field(default_factory=list)
    willingness_to_pay: str | None = Field(default=None, max_length=120)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)

    @field_validator("top_pains", "current_tools")
    @classmethod
    def clean_lists(cls, value: list[str]) -> list[str]:
        return _clean_string_list(value)


class PersonaUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    target_audience: str | None = Field(default=None, max_length=255)
    role_context: str | None = Field(default=None, min_length=5, max_length=2000)
    top_pains: list[str] | None = None
    current_tools: list[str] | None = None
    willingness_to_pay: str | None = Field(default=None, max_length=120)
    evidence_status: EvidenceStatus | None = None
    evidence_source: EvidenceSource | None = None
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)


class PersonaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    name: str
    target_audience: str | None
    role_context: str
    top_pains: list[str]
    current_tools: list[str]
    willingness_to_pay: str | None
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    source_url: str | None
    source_notes: str | None
    created_at: datetime
    updated_at: datetime


# ---- Customer Pain Points ----
class PainPointCreateRequest(BaseModel):
    persona_id: uuid.UUID | None = None
    title: str = Field(..., min_length=3, max_length=180)
    description: str = Field(..., min_length=5, max_length=2000)
    category: FeedbackCategory = FeedbackCategory.PAIN_POINT
    severity_score: int = Field(default=3, ge=1, le=5)
    frequency: str | None = Field(default=None, max_length=100)
    mentions_count: int = Field(default=0, ge=0)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)


class PainPointUpdateRequest(BaseModel):
    persona_id: uuid.UUID | None = None
    title: str | None = Field(default=None, min_length=3, max_length=180)
    description: str | None = Field(default=None, min_length=5, max_length=2000)
    category: FeedbackCategory | None = None
    severity_score: int | None = Field(default=None, ge=1, le=5)
    frequency: str | None = Field(default=None, max_length=100)
    mentions_count: int | None = Field(default=None, ge=0)
    evidence_status: EvidenceStatus | None = None
    evidence_source: EvidenceSource | None = None
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)


class PainPointResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    persona_id: uuid.UUID | None
    title: str
    description: str
    category: FeedbackCategory
    severity_score: int
    frequency: str | None
    mentions_count: int
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    source_url: str | None
    source_notes: str | None
    created_at: datetime
    updated_at: datetime


# ---- Interview Question Preparation ----
class InterviewQuestionCreateRequest(BaseModel):
    question_text: str = Field(..., min_length=5, max_length=1000)
    category: str = Field(default="problem", max_length=50)
    rationale: str | None = Field(default=None, max_length=1000)
    is_non_leading: bool = True
    sort_order: int = 0


class InterviewQuestionUpdateRequest(BaseModel):
    question_text: str | None = Field(default=None, min_length=5, max_length=1000)
    category: str | None = Field(default=None, max_length=50)
    rationale: str | None = Field(default=None, max_length=1000)
    is_non_leading: bool | None = None
    sort_order: int | None = None


class InterviewQuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    question_text: str
    category: str
    rationale: str | None
    is_non_leading: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime


# ---- Hypotheses & Validation Tracking ----
class HypothesisCreateRequest(BaseModel):
    statement: str = Field(..., min_length=5, max_length=1500)
    category: str = Field(default="problem", max_length=50)
    status: HypothesisStatus = HypothesisStatus.UNTESTED
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)
    validation_notes: str | None = Field(default=None, max_length=2000)


class HypothesisUpdateRequest(BaseModel):
    statement: str | None = Field(default=None, min_length=5, max_length=1500)
    category: str | None = Field(default=None, max_length=50)
    status: HypothesisStatus | None = None
    evidence_status: EvidenceStatus | None = None
    evidence_source: EvidenceSource | None = None
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)
    validation_notes: str | None = Field(default=None, max_length=2000)


class HypothesisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    statement: str
    category: str
    status: HypothesisStatus
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    source_url: str | None
    source_notes: str | None
    validation_notes: str | None
    linked_interviews_count: int = 0
    created_at: datetime
    updated_at: datetime


# ---- Customer Interviews & Feedback Categorisation ----
class HypothesisLinkInput(BaseModel):
    hypothesis_id: uuid.UUID
    support_direction: SupportDirection = SupportDirection.SUPPORTS
    note: str | None = Field(default=None, max_length=1000)


class InterviewCreateRequest(BaseModel):
    persona_id: uuid.UUID | None = None
    interviewee_alias: str = Field(..., min_length=2, max_length=120)
    segment_label: str = Field(..., min_length=2, max_length=120)
    interview_date: date
    pain_severity: int = Field(..., ge=1, le=5)
    current_workaround: str | None = Field(default=None, max_length=2000)
    key_takeaways: str = Field(..., min_length=5, max_length=3000)
    direct_quotes: list[str] = Field(default_factory=list)
    quote_consent: bool = False
    feedback_category: FeedbackCategory = FeedbackCategory.PAIN_POINT
    recurring_problem_tags: list[str] = Field(default_factory=list)
    evidence_status: EvidenceStatus = EvidenceStatus.VERIFIED
    evidence_source: EvidenceSource = EvidenceSource.CUSTOMER_INTERVIEW
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)
    hypothesis_links: list[HypothesisLinkInput] = Field(default_factory=list)

    @field_validator("direct_quotes", "recurring_problem_tags")
    @classmethod
    def clean_lists(cls, value: list[str]) -> list[str]:
        return _clean_string_list(value)

    @field_validator("evidence_source")
    @classmethod
    def validate_interview_source(cls, value: EvidenceSource) -> EvidenceSource:
        if value not in (EvidenceSource.CUSTOMER_INTERVIEW, EvidenceSource.SYNTHETIC_SAMPLE):
            raise ValueError(
                "Interview evidence_source must be 'customer_interview' or 'synthetic_sample'."
            )
        return value


class InterviewUpdateRequest(BaseModel):
    persona_id: uuid.UUID | None = None
    interviewee_alias: str | None = Field(default=None, min_length=2, max_length=120)
    segment_label: str | None = Field(default=None, min_length=2, max_length=120)
    interview_date: date | None = None
    pain_severity: int | None = Field(default=None, ge=1, le=5)
    current_workaround: str | None = Field(default=None, max_length=2000)
    key_takeaways: str | None = Field(default=None, min_length=5, max_length=3000)
    direct_quotes: list[str] | None = None
    quote_consent: bool | None = None
    feedback_category: FeedbackCategory | None = None
    recurring_problem_tags: list[str] | None = None
    evidence_status: EvidenceStatus | None = None
    source_url: str | None = Field(default=None, max_length=500)
    source_notes: str | None = Field(default=None, max_length=2000)


class InterviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    persona_id: uuid.UUID | None
    interviewee_alias: str
    segment_label: str
    interview_date: date
    pain_severity: int
    current_workaround: str | None
    key_takeaways: str
    direct_quotes: list[str]
    quote_consent: bool
    feedback_category: FeedbackCategory
    recurring_problem_tags: list[str]
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    source_url: str | None
    source_notes: str | None
    linked_hypothesis_ids: list[uuid.UUID] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


# ---- Discovery Analytics (Recurring Problems & Categorisation) ----
class RecurringProblemItem(BaseModel):
    tag: str
    mention_count: int
    avg_pain_severity: float
    is_recurring: bool


class CategoryCountItem(BaseModel):
    category: str
    count: int


class DiscoveryAnalyticsResponse(BaseModel):
    interviews_total: int
    average_pain_severity: float | None
    recurring_problems: list[RecurringProblemItem]
    feedback_by_category: list[CategoryCountItem]
    evidence_status_breakdown: dict[str, int]
