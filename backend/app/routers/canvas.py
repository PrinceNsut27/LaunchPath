"""Business Model Canvas REST API endpoints."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_owned_venture
from app.models.venture import Venture
from app.schemas.canvas import (
    CanvasCompletenessResponse,
    CanvasItemCreateRequest,
    CanvasItemResponse,
    CanvasItemUpdateRequest,
)
from app.schemas.common import MessageResponse
from app.services import canvas_service

router = APIRouter(prefix="/ventures/{venture_id}/canvas", tags=["Business Model Canvas"])


@router.get("", response_model=list[CanvasItemResponse])
def list_canvas_items(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [
        CanvasItemResponse.model_validate(item)
        for item in canvas_service.list_canvas_items(db, venture)
    ]


@router.get("/summary", response_model=CanvasCompletenessResponse)
def get_canvas_summary(venture: Venture = Depends(get_owned_venture)):
    return canvas_service.compute_canvas_completeness(venture)


@router.post("", response_model=CanvasItemResponse, status_code=status.HTTP_201_CREATED)
def create_canvas_item(
    payload: CanvasItemCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return CanvasItemResponse.model_validate(canvas_service.create_canvas_item(db, venture, payload))


@router.patch("/{item_id}", response_model=CanvasItemResponse)
def update_canvas_item(
    item_id: uuid.UUID,
    payload: CanvasItemUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return CanvasItemResponse.model_validate(
        canvas_service.update_canvas_item(db, venture, item_id, payload)
    )


@router.delete("/{item_id}", response_model=MessageResponse)
def delete_canvas_item(
    item_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    canvas_service.delete_canvas_item(db, venture, item_id)
    return MessageResponse(message="Canvas item deleted.")
