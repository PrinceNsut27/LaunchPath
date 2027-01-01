"""Stage 5 models: Structured Go-To-Market Plan and 6-Stage Funnel Acquisition Experiments."""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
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
from app.models.enums import EvidenceSource, EvidenceStatus, ExperimentOutcome, ExperimentStatus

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


class GTMPlan(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "gtm_plans"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    beachhead_segment: Mapped[str] = mapped_column(String(255), nullable=False)
    core_value_message: Mapped[str] = mapped_column(Text, nullable=False)
    positioning_statement: Mapped[str | None] = mapped_column(Text, nullable=True)
    pricing_approach: Mapped[str | None] = mapped_column(Text, nullable=True)
    primary_channels: Mapped[list[str]] = mapped_column(
        StringListType, default=list, nullable=False
    )
    marketing_strategy: Mapped[str | None] = mapped_column(Text, nullable=True)
    sales_strategy: Mapped[str | None] = mapped_column(Text, nullable=True)
    customer_onboarding: Mapped[str | None] = mapped_column(Text, nullable=True)
    call_to_action: Mapped[str | None] = mapped_column(String(255), nullable=True)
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
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    venture: Mapped["Venture"] = relationship(back_populates="gtm_plan")


class GTMExperiment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "gtm_experiments"
    __table_args__ = (
        CheckConstraint("budget_usd >= 0", name="ck_gtm_budget_nonneg"),
        CheckConstraint("visits_or_reached IS NULL OR visits_or_reached >= 0", name="ck_gtm_visits"),
        CheckConstraint("engagements_or_replies IS NULL OR engagements_or_replies >= 0", name="ck_gtm_engagements"),
        CheckConstraint("signups_or_leads IS NULL OR signups_or_leads >= 0", name="ck_gtm_signups"),
        CheckConstraint("qualified_leads_count IS NULL OR qualified_leads_count >= 0", name="ck_gtm_qualified"),
        CheckConstraint("conversions IS NULL OR conversions >= 0", name="ck_gtm_conversions"),
        CheckConstraint("retention_count IS NULL OR retention_count >= 0", name="ck_gtm_retention"),
    )

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    experiment_type: Mapped[str] = mapped_column(String(60), nullable=False)
    channel: Mapped[str] = mapped_column(String(120), nullable=False)
    target_audience: Mapped[str | None] = mapped_column(String(255), nullable=True)
    hypothesis_text: Mapped[str] = mapped_column(Text, nullable=False)  # Experiment objective / hypothesis
    success_criteria: Mapped[str] = mapped_column(String(255), nullable=False)  # Expected outcome
    budget_usd: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"), nullable=False)
    status: Mapped[ExperimentStatus] = mapped_column(
        Enum(
            ExperimentStatus,
            name="experiment_status_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=ExperimentStatus.PLANNED,
        nullable=False,
    )
    outcome: Mapped[ExperimentOutcome] = mapped_column(
        Enum(
            ExperimentOutcome,
            name="experiment_outcome_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=ExperimentOutcome.PENDING,
        nullable=False,
    )
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # 6-Stage Funnel Metrics (NULL until actually measured; never fabricated)
    visits_or_reached: Mapped[int | None] = mapped_column(Integer, nullable=True)       # Awareness
    engagements_or_replies: Mapped[int | None] = mapped_column(Integer, nullable=True)  # Interest
    signups_or_leads: Mapped[int | None] = mapped_column(Integer, nullable=True)        # Leads
    qualified_leads_count: Mapped[int | None] = mapped_column(Integer, nullable=True)   # Qualified Leads
    conversions: Mapped[int | None] = mapped_column(Integer, nullable=True)             # Conversion
    retention_count: Mapped[int | None] = mapped_column(Integer, nullable=True)         # Retention

    actual_outcome: Mapped[str | None] = mapped_column(Text, nullable=True)
    qualitative_notes: Mapped[str | None] = mapped_column(Text, nullable=True)  # Learnings & next steps
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        _evidence_status_enum(),
        default=EvidenceStatus.UNVERIFIED,
        nullable=False,
    )
    evidence_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_source_enum(),
        default=EvidenceSource.FOUNDER_ASSUMPTION,
        nullable=False,
    )

    venture: Mapped["Venture"] = relationship(back_populates="gtm_experiments")
