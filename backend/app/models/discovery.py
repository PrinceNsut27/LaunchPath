"""Stage 1 models: Problem Statements, Personas, Pain Points, Interview Prep, Interviews & Hypotheses."""

import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import (
    Base,
    StringListType,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    utc_now,
)
from app.models.enums import (
    EvidenceSource,
    EvidenceStatus,
    FeedbackCategory,
    HypothesisStatus,
    SupportDirection,
)

if TYPE_CHECKING:
    from app.models.venture import Venture


def _evidence_source_enum() -> Enum:
    return Enum(
        EvidenceSource,
        name="evidence_source_enum",
        values_callable=lambda obj: [e.value for e in obj],
    )


def _evidence_status_enum() -> Enum:
    return Enum(
        EvidenceStatus,
        name="evidence_status_enum",
        values_callable=lambda obj: [e.value for e in obj],
    )


def _feedback_category_enum() -> Enum:
    return Enum(
        FeedbackCategory,
        name="feedback_category_enum",
        values_callable=lambda obj: [e.value for e in obj],
    )


class ProblemStatement(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "problem_statements"
    __table_args__ = (
        CheckConstraint("severity_score BETWEEN 1 AND 5", name="ck_problem_severity_range"),
    )

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    problem_description: Mapped[str] = mapped_column(Text, nullable=False)
    affected_segment: Mapped[str] = mapped_column(String(255), nullable=False)
    target_audience_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    frequency: Mapped[str | None] = mapped_column(String(100), nullable=True)
    severity_score: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    current_workaround: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        _evidence_status_enum(),
        default=EvidenceStatus.ASSUMPTION,
        nullable=False,
    )
    evidence_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_source_enum(),
        default=EvidenceSource.FOUNDER_ASSUMPTION,
        nullable=False,
    )
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    venture: Mapped["Venture"] = relationship(back_populates="problem_statement")


class CustomerPersona(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "customer_personas"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    target_audience: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role_context: Mapped[str] = mapped_column(Text, nullable=False)
    top_pains: Mapped[list[str]] = mapped_column(StringListType, default=list, nullable=False)
    current_tools: Mapped[list[str]] = mapped_column(StringListType, default=list, nullable=False)
    willingness_to_pay: Mapped[str | None] = mapped_column(String(120), nullable=True)
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        _evidence_status_enum(),
        default=EvidenceStatus.ASSUMPTION,
        nullable=False,
    )
    evidence_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_source_enum(),
        default=EvidenceSource.FOUNDER_ASSUMPTION,
        nullable=False,
    )
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    venture: Mapped["Venture"] = relationship(back_populates="personas")


class PainPoint(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "pain_points"
    __table_args__ = (
        CheckConstraint("severity_score BETWEEN 1 AND 5", name="ck_pain_point_severity"),
        CheckConstraint("mentions_count >= 0", name="ck_pain_point_mentions"),
    )

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    persona_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("customer_personas.id", ondelete="SET NULL"),
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[FeedbackCategory] = mapped_column(
        _feedback_category_enum(),
        default=FeedbackCategory.PAIN_POINT,
        nullable=False,
    )
    severity_score: Mapped[int] = mapped_column(SmallInteger, default=3, nullable=False)
    frequency: Mapped[str | None] = mapped_column(String(100), nullable=True)
    mentions_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        _evidence_status_enum(),
        default=EvidenceStatus.ASSUMPTION,
        nullable=False,
    )
    evidence_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_source_enum(),
        default=EvidenceSource.FOUNDER_ASSUMPTION,
        nullable=False,
    )
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    venture: Mapped["Venture"] = relationship(back_populates="pain_points")


class InterviewQuestion(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "interview_questions"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="problem", nullable=False)
    rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_non_leading: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    venture: Mapped["Venture"] = relationship(back_populates="interview_questions")


class Hypothesis(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "hypotheses"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    statement: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="problem", nullable=False)
    status: Mapped[HypothesisStatus] = mapped_column(
        Enum(
            HypothesisStatus,
            name="hypothesis_status_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=HypothesisStatus.UNTESTED,
        nullable=False,
    )
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        _evidence_status_enum(),
        default=EvidenceStatus.ASSUMPTION,
        nullable=False,
    )
    evidence_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_source_enum(),
        default=EvidenceSource.FOUNDER_ASSUMPTION,
        nullable=False,
    )
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    validation_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    venture: Mapped["Venture"] = relationship(back_populates="hypotheses")
    interview_links: Mapped[list["HypothesisInterviewLink"]] = relationship(
        back_populates="hypothesis",
        cascade="all, delete-orphan",
    )


class CustomerInterview(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "customer_interviews"
    __table_args__ = (
        CheckConstraint("pain_severity BETWEEN 1 AND 5", name="ck_interview_pain_range"),
        CheckConstraint(
            "evidence_source IN ('customer_interview', 'synthetic_sample')",
            name="ck_interview_evidence_source",
        ),
    )

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    persona_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("customer_personas.id", ondelete="SET NULL"),
        nullable=True,
    )
    interviewee_alias: Mapped[str] = mapped_column(String(120), nullable=False)
    segment_label: Mapped[str] = mapped_column(String(120), nullable=False)
    interview_date: Mapped[date] = mapped_column(Date, nullable=False)
    pain_severity: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    current_workaround: Mapped[str | None] = mapped_column(Text, nullable=True)
    key_takeaways: Mapped[str] = mapped_column(Text, nullable=False)
    direct_quotes: Mapped[list[str]] = mapped_column(StringListType, default=list, nullable=False)
    quote_consent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    feedback_category: Mapped[FeedbackCategory] = mapped_column(
        _feedback_category_enum(),
        default=FeedbackCategory.PAIN_POINT,
        nullable=False,
    )
    recurring_problem_tags: Mapped[list[str]] = mapped_column(
        StringListType, default=list, nullable=False
    )
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        _evidence_status_enum(),
        default=EvidenceStatus.VERIFIED,
        nullable=False,
    )
    evidence_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_source_enum(),
        default=EvidenceSource.CUSTOMER_INTERVIEW,
        nullable=False,
    )
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    venture: Mapped["Venture"] = relationship(back_populates="interviews")
    hypothesis_links: Mapped[list["HypothesisInterviewLink"]] = relationship(
        back_populates="interview",
        cascade="all, delete-orphan",
    )


class HypothesisInterviewLink(Base):
    __tablename__ = "hypothesis_interview_links"

    hypothesis_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("hypotheses.id", ondelete="CASCADE"),
        primary_key=True,
    )
    interview_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("customer_interviews.id", ondelete="CASCADE"),
        primary_key=True,
    )
    support_direction: Mapped[SupportDirection] = mapped_column(
        Enum(
            SupportDirection,
            name="support_direction_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=SupportDirection.SUPPORTS,
        nullable=False,
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True)

    hypothesis: Mapped["Hypothesis"] = relationship(back_populates="interview_links")
    interview: Mapped["CustomerInterview"] = relationship(back_populates="hypothesis_links")
