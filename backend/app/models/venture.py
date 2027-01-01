"""Venture workspace model."""

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Enum, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import VentureStage

if TYPE_CHECKING:
    from app.models.canvas import CanvasItem
    from app.models.discovery import (
        CustomerInterview,
        CustomerPersona,
        Hypothesis,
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


class Venture(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "ventures"

    owner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    one_liner: Mapped[str] = mapped_column(String(300), nullable=False)
    industry: Mapped[str | None] = mapped_column(String(120), nullable=True)
    business_idea: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    stage: Mapped[VentureStage] = mapped_column(
        Enum(
            VentureStage,
            name="venture_stage_enum",
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=VentureStage.IDEA,
        nullable=False,
    )
    is_synthetic_demo: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    owner: Mapped["User"] = relationship(back_populates="ventures")
    problem_statement: Mapped["ProblemStatement | None"] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
        uselist=False,
    )
    personas: Mapped[list["CustomerPersona"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    hypotheses: Mapped[list["Hypothesis"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    interviews: Mapped[list["CustomerInterview"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    pain_points: Mapped[list["PainPoint"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    interview_questions: Mapped[list["InterviewQuestion"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    industry_analysis: Mapped["IndustryAnalysis | None"] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
        uselist=False,
    )
    market_segments: Mapped[list["MarketSegment"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    competitors: Mapped[list["Competitor"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    market_sizing: Mapped["MarketSizing | None"] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
        uselist=False,
    )
    canvas_items: Mapped[list["CanvasItem"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    mvp_definition: Mapped["MVPDefinition | None"] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
        uselist=False,
    )
    mvp_features: Mapped[list["MVPFeature"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    gtm_plan: Mapped["GTMPlan | None"] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
        uselist=False,
    )
    gtm_experiments: Mapped[list["GTMExperiment"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    financial_assumption: Mapped["FinancialAssumption | None"] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
        uselist=False,
    )
    milestones: Mapped[list["Milestone"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    founder_tasks: Mapped[list["FounderTask"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    blockers: Mapped[list["StartupBlocker"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    fundraising_items: Mapped[list["FundraisingChecklistItem"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    mentor_feedback: Mapped[list["MentorFeedback"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
    ai_coach_logs: Mapped[list["AICoachLog"]] = relationship(
        back_populates="venture",
        cascade="all, delete-orphan",
    )
