"""Venture workspace API endpoints (strictly scoped to the authenticated owner)."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, get_owned_venture, get_owned_venture_full
from app.models.user import User
from app.models.venture import Venture
from app.schemas.common import MessageResponse
from app.schemas.venture import (
    VentureCreateRequest,
    VentureDetailResponse,
    VentureResponse,
    VentureUpdateRequest,
)
from app.services.seed_demo import create_synthetic_demo_venture
from app.services.venture_service import (
    create_venture,
    delete_venture,
    get_venture_detail,
    list_user_ventures,
    update_venture,
)

router = APIRouter(prefix="/ventures", tags=["Ventures"])


@router.get("", response_model=list[VentureResponse])
def list_ventures(
    include_archived: bool = Query(default=False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[VentureResponse]:
    """List all ventures owned by the current founder."""
    ventures = list_user_ventures(db, current_user, include_archived=include_archived)
    return [VentureResponse.model_validate(v) for v in ventures]


@router.post("", response_model=VentureDetailResponse, status_code=status.HTTP_201_CREATED)
def create_new_venture(
    payload: VentureCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> VentureDetailResponse:
    """Create a new venture workspace for the current founder."""
    venture = create_venture(db, current_user, payload)
    return get_venture_detail(db, venture)


@router.post("/demo", response_model=VentureDetailResponse, status_code=status.HTTP_201_CREATED)
def create_demo_venture(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> VentureDetailResponse:
    """Create a clearly labeled synthetic_sample demo venture for exploration."""
    venture = create_synthetic_demo_venture(db, current_user)
    return get_venture_detail(db, venture)


@router.get("/{venture_id}", response_model=VentureDetailResponse)
def read_venture(
    venture: Venture = Depends(get_owned_venture_full),
    db: Session = Depends(get_db),
) -> VentureDetailResponse:
    """Return a single owned venture along with its readiness summary."""
    return get_venture_detail(db, venture)


@router.patch("/{venture_id}", response_model=VentureDetailResponse)
def patch_venture(
    payload: VentureUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
) -> VentureDetailResponse:
    """Update metadata or archive status of an owned venture."""
    updated = update_venture(db, venture, payload)
    return get_venture_detail(db, updated)


@router.delete("/{venture_id}", response_model=MessageResponse)
def remove_venture(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Delete an owned venture and all of its child records."""
    delete_venture(db, venture)
    return MessageResponse(message="Venture deleted successfully.")
