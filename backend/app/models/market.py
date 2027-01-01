"""Stage 2 models: Industry Analysis, Customer Segments, Competitors, and Market Sizing."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, StringListType, TimestampMixin, UUIDPrimaryKeyMixin, utc_now
from app.models.enums import CompetitorType, EvidenceSource, EvidenceStatus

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


class IndustryAnalysis(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "industry_analyses"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    industry_name: Mapped[str] = mapped_column(String(150), nullable=False)
    market_trends: Mapped[str] = mapped_column(Text, nullable=False)
    growth_drivers: Mapped[str | None] = mapped_column(Text, nullable=True)
    barriers_to_entry: Mapped[str | None] = mapped_column(Text, nullable=True)
    market_opportunities: Mapped[list[str]] = mapped_column(
        StringListType, default=list, nullable=False
    )
    research_sources: Mapped[list[str]] = mapped_column(
        StringListType, default=list, nullable=False
    )
    market_assumptions: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        _evidence_status_enum(),
        default=EvidenceStatus.ASSUMPTION,
        nullable=False,
    )
    evidence_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_source_enum(),
        default=EvidenceSource.EXTERNAL_RESEARCH,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    venture: Mapped["Venture"] = relationship(back_populates="industry_analysis")


class MarketSegment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "market_segments"
    __table_args__ = (
        CheckConstraint("urgency_score BETWEEN 1 AND 5", name="ck_segment_urgency_range"),
    )

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    estimated_size: Mapped[str | None] = mapped_column(String(120), nullable=True)
    urgency_score: Mapped[int] = mapped_column(SmallInteger, default=3, nullable=False)
    willingness_to_pay: Mapped[str | None] = mapped_column(String(120), nullable=True)
    current_alternatives: Mapped[str | None] = mapped_column(Text, nullable=True)
    research_sources: Mapped[str | None] = mapped_column(Text, nullable=True)
    market_assumptions: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    venture: Mapped["Venture"] = relationship(back_populates="market_segments")


class Competitor(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "competitors"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    competitor_type: Mapped[CompetitorType] = mapped_column(
        Enum(
            CompetitorType,
            name="competitor_type_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=CompetitorType.DIRECT,
        nullable=False,
    )
    target_segment: Mapped[str | None] = mapped_column(String(200), nullable=True)
    pricing_model: Mapped[str | None] = mapped_column(String(200), nullable=True)
    strengths: Mapped[str | None] = mapped_column(Text, nullable=True)
    weaknesses: Mapped[str | None] = mapped_column(Text, nullable=True)
    differentiation: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        _evidence_status_enum(),
        default=EvidenceStatus.PARTIALLY_VALIDATED,
        nullable=False,
    )
    evidence_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_source_enum(),
        default=EvidenceSource.EXTERNAL_RESEARCH,
        nullable=False,
    )

    venture: Mapped["Venture"] = relationship(back_populates="competitors")


class MarketSizing(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "market_sizings"
    __table_args__ = (
        CheckConstraint("target_population_count >= 0", name="ck_market_pop_nonneg"),
        CheckConstraint("sam_percentage BETWEEN 0 AND 100", name="ck_market_sam_pct"),
        CheckConstraint("som_percentage BETWEEN 0 AND 100", name="ck_market_som_pct"),
        CheckConstraint("annual_arpu_usd >= 0", name="ck_market_arpu_nonneg"),
    )

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    target_population_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sam_percentage: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    som_percentage: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    annual_arpu_usd: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    sources_and_assumptions: Mapped[str] = mapped_column(Text, nullable=False)
    research_sources: Mapped[list[str]] = mapped_column(
        StringListType, default=list, nullable=False
    )
    market_opportunities: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    venture: Mapped["Venture"] = relationship(back_populates="market_sizing")

    @property
    def tam_usd(self) -> Decimal:
        return Decimal(self.target_population_count) * self.annual_arpu_usd

    @property
    def sam_usd(self) -> Decimal:
        return self.tam_usd * (self.sam_percentage / Decimal("100"))

    @property
    def som_usd(self) -> Decimal:
        return self.sam_usd * (self.som_percentage / Decimal("100"))
