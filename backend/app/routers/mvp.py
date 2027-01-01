"""MVP Planning REST API endpoints (Definition, Features, Impact-vs-Effort Analysis)."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_owned_venture
from app.models.venture import Venture
from app.schemas.common import MessageResponse
from app.schemas.mvp import (
    MVPAnalysisResponse,
    MVPDefinitionResponse,
    MVPDefinitionUpsertRequest,
    MVPFeatureCreateRequest,
    MVPFeatureResponse,
    MVPFeatureUpdateRequest,
)
from app.services import mvp_service

router = APIRouter(prefix="/ventures/{venture_id}/mvp", tags=["MVP Planner"])


@router.get("/definition", response_model=MVPDefinitionResponse | None)
def get_mvp_definition(venture: Venture = Depends(get_owned_venture)):
    if venture.mvp_definition is None:
        return None
    return MVPDefinitionResponse.model_validate(venture.mvp_definition)


@router.put("/definition", response_model=MVPDefinitionResponse)
def upsert_mvp_definition(
    payload: MVPDefinitionUpsertRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    record = mvp_service.upsert_mvp_definition(db, venture, payload)
    return MVPDefinitionResponse.model_validate(record)


@router.get("/features", response_model=list[MVPFeatureResponse])
def list_features(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return mvp_service.list_features(db, venture)


@router.post("/features", response_model=MVPFeatureResponse, status_code=status.HTTP_201_CREATED)
def create_feature(
    payload: MVPFeatureCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return mvp_service.create_feature(db, venture, payload)


@router.patch("/features/{feature_id}", response_model=MVPFeatureResponse)
def update_feature(
    feature_id: uuid.UUID,
    payload: MVPFeatureUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return mvp_service.update_feature(db, venture, feature_id, payload)


@router.delete("/features/{feature_id}", response_model=MessageResponse)
def delete_feature(
    feature_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    mvp_service.delete_feature(db, venture, feature_id)
    return MessageResponse(message="MVP feature deleted.")


@router.get("/analysis", response_model=MVPAnalysisResponse)
def get_mvp_analysis(venture: Venture = Depends(get_owned_venture)):
    return mvp_service.compute_mvp_analysis(venture)
