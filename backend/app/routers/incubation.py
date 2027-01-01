"""Incubation Management REST API endpoints (Milestones, Tasks, Blockers, Mentor Feedback, Fundraising, Brief)."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_owned_venture, get_owned_venture_full
from app.models.venture import Venture
from app.schemas.common import MessageResponse
from app.schemas.incubation import (
    BlockerCreateRequest,
    BlockerResponse,
    BlockerUpdateRequest,
    FounderTaskCreateRequest,
    FounderTaskResponse,
    FounderTaskUpdateRequest,
    FundraisingItemResponse,
    FundraisingItemUpdateRequest,
    MentorFeedbackCreateRequest,
    MentorFeedbackResponse,
    MilestoneCreateRequest,
    MilestoneResponse,
    MilestoneUpdateRequest,
    VentureBriefResponse,
)
from app.services import incubation_service

router = APIRouter(prefix="/ventures/{venture_id}/incubation", tags=["Incubation Management"])


# ---- 30/60/90 Milestones ----
@router.get("/milestones", response_model=list[MilestoneResponse])
def list_milestones(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [MilestoneResponse.model_validate(m) for m in incubation_service.list_milestones(db, venture)]


@router.post("/milestones", response_model=MilestoneResponse, status_code=status.HTTP_201_CREATED)
def create_milestone(
    payload: MilestoneCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return MilestoneResponse.model_validate(incubation_service.create_milestone(db, venture, payload))


@router.patch("/milestones/{milestone_id}", response_model=MilestoneResponse)
def update_milestone(
    milestone_id: uuid.UUID,
    payload: MilestoneUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return MilestoneResponse.model_validate(
        incubation_service.update_milestone(db, venture, milestone_id, payload)
    )


@router.delete("/milestones/{milestone_id}", response_model=MessageResponse)
def delete_milestone(
    milestone_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    incubation_service.delete_milestone(db, venture, milestone_id)
    return MessageResponse(message="Milestone deleted.")


# ---- Founder Tasks ----
@router.get("/tasks", response_model=list[FounderTaskResponse])
def list_tasks(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [FounderTaskResponse.model_validate(t) for t in incubation_service.list_tasks(db, venture)]


@router.post("/tasks", response_model=FounderTaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: FounderTaskCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return FounderTaskResponse.model_validate(incubation_service.create_task(db, venture, payload))


@router.patch("/tasks/{task_id}", response_model=FounderTaskResponse)
def update_task(
    task_id: uuid.UUID,
    payload: FounderTaskUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return FounderTaskResponse.model_validate(
        incubation_service.update_task(db, venture, task_id, payload)
    )


@router.delete("/tasks/{task_id}", response_model=MessageResponse)
def delete_task(
    task_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    incubation_service.delete_task(db, venture, task_id)
    return MessageResponse(message="Task deleted.")


# ---- Startup Blockers ----
@router.get("/blockers", response_model=list[BlockerResponse])
def list_blockers(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [BlockerResponse.model_validate(b) for b in incubation_service.list_blockers(db, venture)]


@router.post("/blockers", response_model=BlockerResponse, status_code=status.HTTP_201_CREATED)
def create_blocker(
    payload: BlockerCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return BlockerResponse.model_validate(incubation_service.create_blocker(db, venture, payload))


@router.patch("/blockers/{blocker_id}", response_model=BlockerResponse)
def update_blocker(
    blocker_id: uuid.UUID,
    payload: BlockerUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return BlockerResponse.model_validate(
        incubation_service.update_blocker(db, venture, blocker_id, payload)
    )


@router.delete("/blockers/{blocker_id}", response_model=MessageResponse)
def delete_blocker(
    blocker_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    incubation_service.delete_blocker(db, venture, blocker_id)
    return MessageResponse(message="Blocker deleted.")


# ---- Mentor Feedback ----
@router.get("/mentor-feedback", response_model=list[MentorFeedbackResponse])
def list_mentor_feedback(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [
        MentorFeedbackResponse.model_validate(f)
        for f in incubation_service.list_mentor_feedback(db, venture)
    ]


@router.post(
    "/mentor-feedback",
    response_model=MentorFeedbackResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_mentor_feedback(
    payload: MentorFeedbackCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return MentorFeedbackResponse.model_validate(
        incubation_service.create_mentor_feedback(db, venture, payload)
    )


@router.delete("/mentor-feedback/{feedback_id}", response_model=MessageResponse)
def delete_mentor_feedback(
    feedback_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    incubation_service.delete_mentor_feedback(db, venture, feedback_id)
    return MessageResponse(message="Mentor feedback deleted.")


# ---- Fundraising Readiness Checklist ----
@router.get("/fundraising-checklist", response_model=list[FundraisingItemResponse])
def get_fundraising_checklist(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    items = incubation_service.get_or_init_fundraising_checklist(db, venture)
    return [FundraisingItemResponse.model_validate(i) for i in items]


@router.patch("/fundraising-checklist/{item_id}", response_model=FundraisingItemResponse)
def update_fundraising_item(
    item_id: uuid.UUID,
    payload: FundraisingItemUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return FundraisingItemResponse.model_validate(
        incubation_service.update_fundraising_item(db, venture, item_id, payload)
    )


# ---- Venture Brief Export ----
@router.get("/brief", response_model=VentureBriefResponse)
def export_venture_brief(venture: Venture = Depends(get_owned_venture_full)):
    return VentureBriefResponse(
        venture_name=venture.name,
        is_synthetic_demo=venture.is_synthetic_demo,
        markdown=incubation_service.export_venture_brief_markdown(venture),
    )
