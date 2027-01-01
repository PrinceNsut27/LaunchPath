"""Stage 7 models: Milestones, Founder Tasks, Blockers, Mentor Feedback, Fundraising Readiness & AI Logs."""

import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import (
    Base,
    StringListType,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    utc_now,
)
from app.models.enums import EvidenceStatus, MilestoneHorizon, MilestoneStatus

if TYPE_CHECKING:
    from app.models.venture import Venture


class Milestone(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "milestones"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    horizon: Mapped[MilestoneHorizon] = mapped_column(
        Enum(
            MilestoneHorizon,
            name="milestone_horizon_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=MilestoneHorizon.DAY_30,
        nullable=False,
    )
    category: Mapped[str] = mapped_column(String(50), default="validation", nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    success_metric: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[MilestoneStatus] = mapped_column(
        Enum(
            MilestoneStatus,
            name="milestone_status_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=MilestoneStatus.NOT_STARTED,
        nullable=False,
    )
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    blocker_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    venture: Mapped["Venture"] = relationship(back_populates="milestones")


class FounderTask(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "founder_tasks"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    milestone_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("milestones.id", ondelete="SET NULL"),
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[str] = mapped_column(String(30), default="medium", nullable=False)  # high, medium, low
    status: Mapped[str] = mapped_column(String(30), default="todo", nullable=False)  # todo, in_progress, done
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    venture: Mapped["Venture"] = relationship(back_populates="founder_tasks")


class StartupBlocker(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "startup_blockers"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(30), default="high", nullable=False)  # critical, high, medium, low
    status: Mapped[str] = mapped_column(String(30), default="open", nullable=False)  # open, mitigated, resolved
    mitigation_plan: Mapped[str | None] = mapped_column(Text, nullable=True)

    venture: Mapped["Venture"] = relationship(back_populates="blockers")


class FundraisingChecklistItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "fundraising_checklist_items"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    category: Mapped[str] = mapped_column(String(60), default="validation", nullable=False)
    item_title: Mapped[str] = mapped_column(String(200), nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        Enum(
            EvidenceStatus,
            name="evidence_status_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=EvidenceStatus.UNVERIFIED,
        nullable=False,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    venture: Mapped["Venture"] = relationship(back_populates="fundraising_items")


class MentorFeedback(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "mentor_feedback"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    mentor_name: Mapped[str] = mapped_column(String(150), nullable=False)
    session_date: Mapped[date] = mapped_column(Date, nullable=False)
    feedback_summary: Mapped[str] = mapped_column(Text, nullable=False)
    risks_flagged: Mapped[str | None] = mapped_column(Text, nullable=True)
    action_items: Mapped[list[str]] = mapped_column(StringListType, default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    venture: Mapped["Venture"] = relationship(back_populates="mentor_feedback")


class AICoachLog(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "ai_coach_logs"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    module_name: Mapped[str] = mapped_column(String(60), nullable=False)
    action_type: Mapped[str] = mapped_column(String(60), nullable=False)
    provider: Mapped[str] = mapped_column(String(40), nullable=False)
    model_name: Mapped[str] = mapped_column(String(80), nullable=False)
    prompt_summary: Mapped[str] = mapped_column(Text, nullable=False)
    response_text: Mapped[str] = mapped_column(Text, nullable=False)
    tokens_used: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    venture: Mapped["Venture"] = relationship(back_populates="ai_coach_logs")
