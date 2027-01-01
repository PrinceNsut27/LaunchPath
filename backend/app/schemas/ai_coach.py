"""Pydantic v2 schemas for the Guardrailed AI Venture Assistant."""

from datetime import datetime
from enum import Enum
import uuid

from pydantic import BaseModel, ConfigDict, Field


class AIAssistantAction(str, Enum):
    EVALUATE_IDEA = "evaluate_idea"
    IMPROVE_PROBLEM = "improve_problem"
    INTERVIEW_QUESTIONS = "interview_questions"
    ANALYZE_FEEDBACK = "analyze_feedback"
    WEAK_ASSUMPTIONS = "weak_assumptions"
    COMPETITOR_POSITIONING = "competitor_positioning"
    IMPROVE_BUSINESS_MODEL = "improve_business_model"
    PRIORITIZE_MVP = "prioritize_mvp"
    GTM_STRATEGY = "gtm_strategy"
    UNIT_ECONOMICS = "unit_economics"


class AIAssistantRequest(BaseModel):
    action: AIAssistantAction
    user_question: str | None = Field(default=None, max_length=1500)


class AIAssistantResponse(BaseModel):
    action: AIAssistantAction
    provider: str
    model_name: str
    summary: str
    facts_referenced: list[str]
    assumptions_flagged: list[str]
    missing_information: list[str]
    recommendations: list[str]
    reasoning: str
    disclaimer: str
    log_id: uuid.UUID


class AICoachLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    module_name: str
    action_type: str
    provider: str
    model_name: str
    prompt_summary: str
    response_text: str
    tokens_used: int | None
    created_at: datetime
