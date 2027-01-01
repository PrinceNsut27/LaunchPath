"""Stage 6 model: Unit Economics & Financial Assumptions."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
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

from app.models.base import Base, UUIDPrimaryKeyMixin, utc_now
from app.models.enums import EvidenceSource, EvidenceStatus

if TYPE_CHECKING:
    from app.models.venture import Venture


def _evidence_enum() -> Enum:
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


class FinancialAssumption(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "financial_assumptions"
    __table_args__ = (
        CheckConstraint("arpu_monthly >= 0", name="ck_fin_arpu"),
        CheckConstraint("cogs_per_user_monthly >= 0", name="ck_fin_cogs"),
        CheckConstraint("cac_amount >= 0", name="ck_fin_cac"),
        CheckConstraint("monthly_churn_rate >= 0 AND monthly_churn_rate <= 1", name="ck_fin_churn"),
        CheckConstraint("fixed_monthly_burn >= 0", name="ck_fin_burn"),
        CheckConstraint("starting_cash >= 0", name="ck_fin_cash"),
        CheckConstraint("initial_setup_cost_usd >= 0", name="ck_fin_setup"),
        CheckConstraint("expected_new_users_monthly >= 0", name="ck_fin_new_users"),
    )

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    currency: Mapped[str] = mapped_column(String(10), default="USD", nullable=False)
    arpu_monthly: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    arpu_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_enum(), default=EvidenceSource.FOUNDER_ASSUMPTION, nullable=False
    )
    cogs_per_user_monthly: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    cogs_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_enum(), default=EvidenceSource.FOUNDER_ASSUMPTION, nullable=False
    )
    cac_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    cac_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_enum(), default=EvidenceSource.FOUNDER_ASSUMPTION, nullable=False
    )
    monthly_churn_rate: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    churn_source: Mapped[EvidenceSource] = mapped_column(
        _evidence_enum(), default=EvidenceSource.FOUNDER_ASSUMPTION, nullable=False
    )
    fixed_monthly_burn: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    starting_cash: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    initial_setup_cost_usd: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), default=Decimal("0.00"), nullable=False
    )
    expected_new_users_monthly: Mapped[int] = mapped_column(Integer, nullable=False)
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        _evidence_status_enum(), default=EvidenceStatus.ASSUMPTION, nullable=False
    )
    assumptions_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    venture: Mapped["Venture"] = relationship(back_populates="financial_assumption")
