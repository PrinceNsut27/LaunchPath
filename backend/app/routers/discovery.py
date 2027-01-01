"""Customer Discovery & Evidence Management REST API endpoints."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_owned_venture
from app.models.venture import Venture
from app.schemas.common import MessageResponse
from app.schemas.discovery import (
    DiscoveryAnalyticsResponse,
    HypothesisCreateRequest,
    HypothesisLinkInput,
    HypothesisResponse,
    HypothesisUpdateRequest,
    InterviewCreateRequest,
    InterviewQuestionCreateRequest,
    InterviewQuestionResponse,
    InterviewQuestionUpdateRequest,
    InterviewResponse,
    InterviewUpdateRequest,
    PainPointCreateRequest,
    PainPointResponse,
    PainPointUpdateRequest,
    PersonaCreateRequest,
    PersonaResponse,
    PersonaUpdateRequest,
    ProblemStatementResponse,
    ProblemStatementUpsertRequest,
)
from app.services import discovery_service

router = APIRouter(prefix="/ventures/{venture_id}/discovery", tags=["Customer Discovery"])


# ---- Problem Statement & Target Audience ----
@router.get("/problem", response_model=ProblemStatementResponse | None)
def get_problem_statement(venture: Venture = Depends(get_owned_venture)):
    if venture.problem_statement is None:
        return None
    return ProblemStatementResponse.model_validate(venture.problem_statement)


@router.put("/problem", response_model=ProblemStatementResponse)
def upsert_problem_statement(
    payload: ProblemStatementUpsertRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    problem = discovery_service.upsert_problem_statement(db, venture, payload)
    return ProblemStatementResponse.model_validate(problem)


# ---- Customer Personas ----
@router.get("/personas", response_model=list[PersonaResponse])
def list_personas(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [PersonaResponse.model_validate(p) for p in discovery_service.list_personas(db, venture)]


@router.post("/personas", response_model=PersonaResponse, status_code=status.HTTP_201_CREATED)
def create_persona(
    payload: PersonaCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return PersonaResponse.model_validate(discovery_service.create_persona(db, venture, payload))


@router.patch("/personas/{persona_id}", response_model=PersonaResponse)
def update_persona(
    persona_id: uuid.UUID,
    payload: PersonaUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return PersonaResponse.model_validate(
        discovery_service.update_persona(db, venture, persona_id, payload)
    )


@router.delete("/personas/{persona_id}", response_model=MessageResponse)
def delete_persona(
    persona_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    discovery_service.delete_persona(db, venture, persona_id)
    return MessageResponse(message="Persona deleted.")


# ---- Customer Pain Points ----
@router.get("/pain-points", response_model=list[PainPointResponse])
def list_pain_points(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [
        PainPointResponse.model_validate(pp) for pp in discovery_service.list_pain_points(db, venture)
    ]


@router.post("/pain-points", response_model=PainPointResponse, status_code=status.HTTP_201_CREATED)
def create_pain_point(
    payload: PainPointCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return PainPointResponse.model_validate(
        discovery_service.create_pain_point(db, venture, payload)
    )


@router.patch("/pain-points/{pain_id}", response_model=PainPointResponse)
def update_pain_point(
    pain_id: uuid.UUID,
    payload: PainPointUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return PainPointResponse.model_validate(
        discovery_service.update_pain_point(db, venture, pain_id, payload)
    )


@router.delete("/pain-points/{pain_id}", response_model=MessageResponse)
def delete_pain_point(
    pain_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    discovery_service.delete_pain_point(db, venture, pain_id)
    return MessageResponse(message="Pain point deleted.")


# ---- Interview Questions ----
@router.get("/questions", response_model=list[InterviewQuestionResponse])
def list_questions(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [
        InterviewQuestionResponse.model_validate(q)
        for q in discovery_service.list_questions(db, venture)
    ]


@router.post(
    "/questions", response_model=InterviewQuestionResponse, status_code=status.HTTP_201_CREATED
)
def create_question(
    payload: InterviewQuestionCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return InterviewQuestionResponse.model_validate(
        discovery_service.create_question(db, venture, payload)
    )


@router.patch("/questions/{question_id}", response_model=InterviewQuestionResponse)
def update_question(
    question_id: uuid.UUID,
    payload: InterviewQuestionUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return InterviewQuestionResponse.model_validate(
        discovery_service.update_question(db, venture, question_id, payload)
    )


@router.delete("/questions/{question_id}", response_model=MessageResponse)
def delete_question(
    question_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    discovery_service.delete_question(db, venture, question_id)
    return MessageResponse(message="Interview question deleted.")


# ---- Hypotheses & Validation Tracking ----
@router.get("/hypotheses", response_model=list[HypothesisResponse])
def list_hypotheses(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return discovery_service.list_hypotheses(db, venture)


@router.post("/hypotheses", response_model=HypothesisResponse, status_code=status.HTTP_201_CREATED)
def create_hypothesis(
    payload: HypothesisCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return discovery_service.create_hypothesis(db, venture, payload)


@router.patch("/hypotheses/{hypothesis_id}", response_model=HypothesisResponse)
def update_hypothesis(
    hypothesis_id: uuid.UUID,
    payload: HypothesisUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return discovery_service.update_hypothesis(db, venture, hypothesis_id, payload)


@router.delete("/hypotheses/{hypothesis_id}", response_model=MessageResponse)
def delete_hypothesis(
    hypothesis_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    discovery_service.delete_hypothesis(db, venture, hypothesis_id)
    return MessageResponse(message="Hypothesis deleted.")


# ---- Customer Interviews & Feedback Categorisation ----
@router.get("/interviews", response_model=list[InterviewResponse])
def list_interviews(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return discovery_service.list_interviews(db, venture)


@router.post("/interviews", response_model=InterviewResponse, status_code=status.HTTP_201_CREATED)
def create_interview(
    payload: InterviewCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return discovery_service.create_interview(db, venture, payload)


@router.patch("/interviews/{interview_id}", response_model=InterviewResponse)
def update_interview(
    interview_id: uuid.UUID,
    payload: InterviewUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return discovery_service.update_interview(db, venture, interview_id, payload)


@router.delete("/interviews/{interview_id}", response_model=MessageResponse)
def delete_interview(
    interview_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    discovery_service.delete_interview(db, venture, interview_id)
    return MessageResponse(message="Interview deleted.")


@router.post("/interviews/{interview_id}/links", response_model=InterviewResponse)
def link_interview_hypothesis(
    interview_id: uuid.UUID,
    payload: HypothesisLinkInput,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return discovery_service.link_interview_to_hypothesis(db, venture, interview_id, payload)


# ---- Discovery Analytics (Recurring Problems & Categorisation) ----
@router.get("/analytics", response_model=DiscoveryAnalyticsResponse)
def get_discovery_analytics(venture: Venture = Depends(get_owned_venture)):
    return discovery_service.compute_discovery_analytics(venture)
