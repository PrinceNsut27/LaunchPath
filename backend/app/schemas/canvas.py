"""Pydantic v2 schemas for the 9-Block Business Model Canvas."""

from datetime import datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import CanvasBlock, EvidenceSource, EvidenceStatus


class CanvasItemCreateRequest(BaseModel):
    block: CanvasBlock
    content: str = Field(..., min_length=3, max_length=1500)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    evidence_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION
    source_url: str | None = Field(default=None, max_length=500)
    evidence_note: str | None = Field(default=None, max_length=1500)
    sort_order: int = 0


class CanvasItemUpdateRequest(BaseModel):
    block: CanvasBlock | None = None
    content: str | None = Field(default=None, min_length=3, max_length=1500)
    evidence_status: EvidenceStatus | None = None
    evidence_source: EvidenceSource | None = None
    source_url: str | None = Field(default=None, max_length=500)
    evidence_note: str | None = Field(default=None, max_length=1500)
    sort_order: int | None = None


class CanvasItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    block: CanvasBlock
    content: str
    evidence_status: EvidenceStatus
    evidence_source: EvidenceSource
    source_url: str | None
    evidence_note: str | None
    sort_order: int
    created_at: datetime
    updated_at: datetime


class CanvasCompletenessResponse(BaseModel):
    total_blocks: int
    filled_blocks: int
    completeness_pct: float
    total_items: int
    unvalidated_items: int
    missing_blocks: list[str]
    items_by_block: dict[str, int]
