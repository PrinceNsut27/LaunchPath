"""Go-To-Market Planner & Customer Acquisition Experiment REST API endpoints."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_owned_venture
from app.models.venture import Venture
from app.schemas.common import MessageResponse
from app.schemas.gtm import (
    GTMAnalyticsResponse,
    GTMExperimentCreateRequest,
    GTMExperimentResponse,
    GTMExperimentUpdateRequest,
    GTMPlanResponse,
    GTMPlanUpsertRequest,
)
from app.services import gtm_service

router = APIRouter(prefix="/ventures/{venture_id}/gtm", tags=["Go-To-Market & Acquisition"])


@router.get("/plan", response_model=GTMPlanResponse | None)
def get_gtm_plan(venture: Venture = Depends(get_owned_venture)):
    if venture.gtm_plan is None:
        return None
    return GTMPlanResponse.model_validate(venture.gtm_plan)


@router.put("/plan", response_model=GTMPlanResponse)
def upsert_gtm_plan(
    payload: GTMPlanUpsertRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    record = gtm_service.upsert_gtm_plan(db, venture, payload)
    return GTMPlanResponse.model_validate(record)


@router.get("/experiments", response_model=list[GTMExperimentResponse])
def list_experiments(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return gtm_service.list_experiments(db, venture)


@router.post(
    "/experiments", response_model=GTMExperimentResponse, status_code=status.HTTP_201_CREATED
)
def create_experiment(
    payload: GTMExperimentCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return gtm_service.create_experiment(db, venture, payload)


@router.patch("/experiments/{experiment_id}", response_model=GTMExperimentResponse)
def update_experiment(
    experiment_id: uuid.UUID,
    payload: GTMExperimentUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return gtm_service.update_experiment(db, venture, experiment_id, payload)


@router.delete("/experiments/{experiment_id}", response_model=MessageResponse)
def delete_experiment(
    experiment_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    gtm_service.delete_experiment(db, venture, experiment_id)
    return MessageResponse(message="Acquisition experiment deleted.")


@router.get("/analytics", response_model=GTMAnalyticsResponse)
def get_gtm_analytics(venture: Venture = Depends(get_owned_venture)):
    return gtm_service.compute_gtm_analytics(venture)
