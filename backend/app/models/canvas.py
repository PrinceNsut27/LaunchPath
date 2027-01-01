"""Stage 3 model: Interactive 9-Block Business Model Canvas items."""

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import CanvasBlock, EvidenceSource, EvidenceStatus

if TYPE_CHECKING:
    from app.models.venture import Venture


class CanvasItem(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "canvas_items"

    venture_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("ventures.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    block: Mapped[CanvasBlock] = mapped_column(
        Enum(
            CanvasBlock,
            name="canvas_block_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_status: Mapped[EvidenceStatus] = mapped_column(
        Enum(
            EvidenceStatus,
            name="evidence_status_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=EvidenceStatus.ASSUMPTION,
        nullable=False,
    )
    evidence_source: Mapped[EvidenceSource] = mapped_column(
        Enum(
            EvidenceSource,
            name="evidence_source_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=EvidenceSource.FOUNDER_ASSUMPTION,
        nullable=False,
    )
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    evidence_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    venture: Mapped["Venture"] = relationship(back_populates="canvas_items")
