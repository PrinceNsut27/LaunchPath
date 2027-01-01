"""Stage 4 models: MVP Definition and Prioritized Product Features."""

import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, DateTime, Enum, ForeignKey, SmallInteger, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, StringListType, TimestampMixin, UUIDPrimaryKeyMixin, utc_now
from app.models.enums import EvidenceSource, EvidenceStatus, FeatureDevStatus, MoscowPriority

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


class MVPDefinition(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "mvp_definitions"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    mvp_name: Mapped[str] = mapped_column(String(180), nullable=False)
    core_hypothesis: Mapped[str] = mapped_column(Text, nullable=False)
    scope_summary: Mapped[str] = mapped_column(Text, nullable=False)
    target_launch_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    success_criteria: Mapped[str | None] = mapped_column(Text, nullable=True)
    out_of_scope_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    venture: Mapped["Venture"] = relationship(back_populates="mvp_definition")


class MVPFeature(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "mvp_features"
    __table_args__ = (
        CheckConstraint("user_value_score BETWEEN 1 AND 5", name="ck_mvp_user_value"),
        CheckConstraint("learning_value_score BETWEEN 1 AND 5", name="ck_mvp_learning_value"),
        CheckConstraint("build_effort_score BETWEEN 1 AND 5", name="ck_mvp_build_effort"),
    )

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    linked_hypothesis_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("hypotheses.id", ondelete="SET NULL"),
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    user_story: Mapped[str | None] = mapped_column(Text, nullable=True)
    moscow: Mapped[MoscowPriority] = mapped_column(
        Enum(
            MoscowPriority,
            name="moscow_priority_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=MoscowPriority.SHOULD,
        nullable=False,
    )
    dev_status: Mapped[FeatureDevStatus] = mapped_column(
        Enum(
            FeatureDevStatus,
            name="feature_dev_status_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=FeatureDevStatus.BACKLOG,
        nullable=False,
    )
    user_value_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    learning_value_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    build_effort_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    dependencies: Mapped[list[str]] = mapped_column(StringListType, default=list, nullable=False)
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

    venture: Mapped["Venture"] = relationship(back_populates="mvp_features")
