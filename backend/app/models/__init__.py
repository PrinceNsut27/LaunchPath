"""Export all SQLAlchemy models so Alembic and metadata discovery find every table."""

from app.models.base import Base
from app.models.canvas import CanvasItem
from app.models.discovery import (
    CustomerInterview,
    CustomerPersona,
    Hypothesis,
    HypothesisInterviewLink,
    InterviewQuestion,
    PainPoint,
    ProblemStatement,
)
from app.models.financials import FinancialAssumption
from app.models.gtm import GTMExperiment, GTMPlan
from app.models.incubation import (
    AICoachLog,
    FounderTask,
    FundraisingChecklistItem,
    MentorFeedback,
    Milestone,
    StartupBlocker,
)
from app.models.market import Competitor, IndustryAnalysis, MarketSegment, MarketSizing
from app.models.mvp import MVPDefinition, MVPFeature
from app.models.user import User
from app.models.venture import Venture

__all__ = [
    "Base",
    "User",
    "Venture",
    "ProblemStatement",
    "CustomerPersona",
    "Hypothesis",
    "CustomerInterview",
    "HypothesisInterviewLink",
    "IndustryAnalysis",
    "MarketSegment",
    "Competitor",
    "MarketSizing",
    "CanvasItem",
    "MVPDefinition",
    "MVPFeature",
    "GTMPlan",
    "GTMExperiment",
    "FinancialAssumption",
    "Milestone",
    "FounderTask",
    "StartupBlocker",
    "FundraisingChecklistItem",
    "MentorFeedback",
    "AICoachLog",
]
