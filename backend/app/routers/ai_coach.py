"""AI Venture Assistant REST API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_owned_venture, get_owned_venture_full
from app.models.venture import Venture
from app.schemas.ai_coach import AIAssistantRequest, AIAssistantResponse, AICoachLogResponse
from app.services import ai_coach_service

router = APIRouter(prefix="/ventures/{venture_id}/ai", tags=["AI Venture Assistant"])


@router.post("/assist", response_model=AIAssistantResponse)
def run_assistant(
    payload: AIAssistantRequest,
    venture: Venture = Depends(get_owned_venture_full),
    db: Session = Depends(get_db),
):
    """Run one of the 10 structured, guardrailed AI Venture Assistant coaching actions."""
    return ai_coach_service.run_ai_assistant(db, venture, payload)


@router.get("/logs", response_model=list[AICoachLogResponse])
def get_assistant_logs(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    """Return recent AI Venture Assistant audit logs for this venture."""
    return [AICoachLogResponse.model_validate(log) for log in ai_coach_service.list_ai_logs(db, venture)]
