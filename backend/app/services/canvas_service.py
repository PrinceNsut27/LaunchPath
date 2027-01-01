"""Business Model Canvas CRUD and completeness summary service."""

import uuid

from sqlalchemy.orm import Session

from app.exceptions import NotFoundError
from app.models.canvas import CanvasItem
from app.models.enums import CanvasBlock, EvidenceSource, EvidenceStatus
from app.models.venture import Venture
from app.schemas.canvas import (
    CanvasCompletenessResponse,
    CanvasItemCreateRequest,
    CanvasItemUpdateRequest,
)


def list_canvas_items(db: Session, venture: Venture) -> list[CanvasItem]:
    return (
        db.query(CanvasItem)
        .filter(CanvasItem.venture_id == venture.id)
        .order_by(CanvasItem.block.asc(), CanvasItem.sort_order.asc(), CanvasItem.created_at.asc())
        .all()
    )


def create_canvas_item(
    db: Session, venture: Venture, payload: CanvasItemCreateRequest
) -> CanvasItem:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    item = CanvasItem(venture_id=venture.id, **data)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_canvas_item(
    db: Session, venture: Venture, item_id: uuid.UUID, payload: CanvasItemUpdateRequest
) -> CanvasItem:
    item = (
        db.query(CanvasItem)
        .filter(CanvasItem.id == item_id, CanvasItem.venture_id == venture.id)
        .first()
    )
    if item is None:
        raise NotFoundError("Canvas item not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item


def delete_canvas_item(db: Session, venture: Venture, item_id: uuid.UUID) -> None:
    item = (
        db.query(CanvasItem)
        .filter(CanvasItem.id == item_id, CanvasItem.venture_id == venture.id)
        .first()
    )
    if item is None:
        raise NotFoundError("Canvas item not found.")
    db.delete(item)
    db.commit()


def compute_canvas_completeness(venture: Venture) -> CanvasCompletenessResponse:
    items = venture.canvas_items
    all_blocks = [b.value for b in CanvasBlock]
    counts = {b: 0 for b in all_blocks}
    unvalidated = 0
    for item in items:
        counts[item.block.value] += 1
        if item.evidence_status in (EvidenceStatus.ASSUMPTION, EvidenceStatus.UNVERIFIED):
            unvalidated += 1

    filled = sum(1 for c in counts.values() if c > 0)
    missing = [b for b, c in counts.items() if c == 0]
    pct = round((filled / len(all_blocks)) * 100.0, 1)

    return CanvasCompletenessResponse(
        total_blocks=len(all_blocks),
        filled_blocks=filled,
        completeness_pct=pct,
        total_items=len(items),
        unvalidated_items=unvalidated,
        missing_blocks=missing,
        items_by_block=counts,
    )
