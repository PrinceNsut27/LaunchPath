"""Pydantic v2 schemas for Incubation Management (Milestones, Tasks, Blockers, Mentor Feedback, Fundraising)."""

from datetime import date, datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.enums import EvidenceStatus, MilestoneHorizon, MilestoneStatus


def _clean_list(values: list[str] | None) -> list[str]:
    if not values:
        return []
    return [v.strip() for v in values if v and v.strip()]


# ---- Milestones (30 / 60 / 90 Day) ----
class MilestoneCreateRequest(BaseModel):
    horizon: MilestoneHorizon = MilestoneHorizon.DAY_30
    category: str = Field(default="validation", max_length=50)
    title: str = Field(..., min_length=3, max_length=180)
    success_metric: str = Field(..., min_length=3, max_length=255)
    status: MilestoneStatus = MilestoneStatus.NOT_STARTED
    target_date: date | None = None
    blocker_notes: str | None = Field(default=None, max_length=1500)


class MilestoneUpdateRequest(BaseModel):
    horizon: MilestoneHorizon | None = None
    category: str | None = Field(default=None, max_length=50)
    title: str | None = Field(default=None, min_length=3, max_length=180)
    success_metric: str | None = Field(default=None, min_length=3, max_length=255)
    status: MilestoneStatus | None = None
    target_date: date | None = None
    blocker_notes: str | None = Field(default=None, max_length=1500)


class MilestoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    horizon: MilestoneHorizon
    category: str
    title: str
    success_metric: str
    status: MilestoneStatus
    target_date: date | None
    blocker_notes: str | None
    created_at: datetime
    updated_at: datetime


# ---- Founder Tasks ----
class FounderTaskCreateRequest(BaseModel):
    milestone_id: uuid.UUID | None = None
    title: str = Field(..., min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=1500)
    priority: str = Field(default="medium", pattern="^(high|medium|low)$")
    status: str = Field(default="todo", pattern="^(todo|in_progress|done)$")
    due_date: date | None = None


class FounderTaskUpdateRequest(BaseModel):
    milestone_id: uuid.UUID | None = None
    title: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=1500)
    priority: str | None = Field(default=None, pattern="^(high|medium|low)$")
    status: str | None = Field(default=None, pattern="^(todo|in_progress|done)$")
    due_date: date | None = None


class FounderTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    milestone_id: uuid.UUID | None
    title: str
    description: str | None
    priority: str
    status: str
    due_date: date | None
    created_at: datetime
    updated_at: datetime


# ---- Startup Blockers ----
class BlockerCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=180)
    description: str = Field(..., min_length=5, max_length=2000)
    severity: str = Field(default="high", pattern="^(critical|high|medium|low)$")
    status: str = Field(default="open", pattern="^(open|mitigated|resolved)$")
    mitigation_plan: str | None = Field(default=None, max_length=2000)


class BlockerUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=180)
    description: str | None = Field(default=None, min_length=5, max_length=2000)
    severity: str | None = Field(default=None, pattern="^(critical|high|medium|low)$")
    status: str | None = Field(default=None, pattern="^(open|mitigated|resolved)$")
    mitigation_plan: str | None = Field(default=None, max_length=2000)


class BlockerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    title: str
    description: str
    severity: str
    status: str
    mitigation_plan: str | None
    created_at: datetime
    updated_at: datetime


# ---- Mentor Feedback ----
class MentorFeedbackCreateRequest(BaseModel):
    mentor_name: str = Field(..., min_length=2, max_length=150)
    session_date: date
    feedback_summary: str = Field(..., min_length=5, max_length=3000)
    risks_flagged: str | None = Field(default=None, max_length=2000)
    action_items: list[str] = Field(default_factory=list)

    @field_validator("action_items")
    @classmethod
    def clean_actions(cls, value: list[str]) -> list[str]:
        return _clean_list(value)


class MentorFeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    mentor_name: str
    session_date: date
    feedback_summary: str
    risks_flagged: str | None
    action_items: list[str]
    created_at: datetime


# ---- Fundraising Readiness Checklist ----
class FundraisingItemUpdateRequest(BaseModel):
    is_completed: bool | None = None
    evidence_status: EvidenceStatus | None = None
    notes: str | None = Field(default=None, max_length=1500)


class FundraisingItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    category: str
    item_title: str
    is_completed: bool
    evidence_status: EvidenceStatus
    notes: str | None
    updated_at: datetime


class VentureBriefResponse(BaseModel):
    venture_name: str
    is_synthetic_demo: bool
    markdown: str
