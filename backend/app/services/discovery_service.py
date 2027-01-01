"""Customer Discovery CRUD and Pandas-based recurring problem analytics service."""

import uuid

import pandas as pd
from sqlalchemy.orm import Session

from app.exceptions import NotFoundError
from app.models.discovery import (
    CustomerInterview,
    CustomerPersona,
    Hypothesis,
    HypothesisInterviewLink,
    InterviewQuestion,
    PainPoint,
    ProblemStatement,
)
from app.models.enums import EvidenceSource, EvidenceStatus
from app.models.venture import Venture
from app.schemas.discovery import (
    CategoryCountItem,
    DiscoveryAnalyticsResponse,
    HypothesisCreateRequest,
    HypothesisLinkInput,
    HypothesisResponse,
    HypothesisUpdateRequest,
    InterviewCreateRequest,
    InterviewQuestionCreateRequest,
    InterviewQuestionUpdateRequest,
    InterviewResponse,
    InterviewUpdateRequest,
    PainPointCreateRequest,
    PainPointUpdateRequest,
    PersonaCreateRequest,
    PersonaUpdateRequest,
    ProblemStatementUpsertRequest,
    RecurringProblemItem,
)


# ---- Problem Statement ----
def upsert_problem_statement(
    db: Session, venture: Venture, payload: ProblemStatementUpsertRequest
) -> ProblemStatement:
    problem = venture.problem_statement
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE

    if problem is None:
        problem = ProblemStatement(venture_id=venture.id, **data)
        db.add(problem)
    else:
        for key, value in data.items():
            setattr(problem, key, value)
    db.commit()
    db.refresh(problem)
    return problem


# ---- Personas ----
def list_personas(db: Session, venture: Venture) -> list[CustomerPersona]:
    return (
        db.query(CustomerPersona)
        .filter(CustomerPersona.venture_id == venture.id)
        .order_by(CustomerPersona.created_at.desc())
        .all()
    )


def create_persona(db: Session, venture: Venture, payload: PersonaCreateRequest) -> CustomerPersona:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    persona = CustomerPersona(venture_id=venture.id, **data)
    db.add(persona)
    db.commit()
    db.refresh(persona)
    return persona


def update_persona(
    db: Session, venture: Venture, persona_id: uuid.UUID, payload: PersonaUpdateRequest
) -> CustomerPersona:
    persona = (
        db.query(CustomerPersona)
        .filter(CustomerPersona.id == persona_id, CustomerPersona.venture_id == venture.id)
        .first()
    )
    if persona is None:
        raise NotFoundError("Customer persona not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(persona, key, value)
    db.commit()
    db.refresh(persona)
    return persona


def delete_persona(db: Session, venture: Venture, persona_id: uuid.UUID) -> None:
    persona = (
        db.query(CustomerPersona)
        .filter(CustomerPersona.id == persona_id, CustomerPersona.venture_id == venture.id)
        .first()
    )
    if persona is None:
        raise NotFoundError("Customer persona not found.")
    db.delete(persona)
    db.commit()


# ---- Pain Points ----
def list_pain_points(db: Session, venture: Venture) -> list[PainPoint]:
    return (
        db.query(PainPoint)
        .filter(PainPoint.venture_id == venture.id)
        .order_by(PainPoint.severity_score.desc(), PainPoint.mentions_count.desc())
        .all()
    )


def create_pain_point(db: Session, venture: Venture, payload: PainPointCreateRequest) -> PainPoint:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    pain = PainPoint(venture_id=venture.id, **data)
    db.add(pain)
    db.commit()
    db.refresh(pain)
    return pain


def update_pain_point(
    db: Session, venture: Venture, pain_id: uuid.UUID, payload: PainPointUpdateRequest
) -> PainPoint:
    pain = (
        db.query(PainPoint)
        .filter(PainPoint.id == pain_id, PainPoint.venture_id == venture.id)
        .first()
    )
    if pain is None:
        raise NotFoundError("Pain point not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(pain, key, value)
    db.commit()
    db.refresh(pain)
    return pain


def delete_pain_point(db: Session, venture: Venture, pain_id: uuid.UUID) -> None:
    pain = (
        db.query(PainPoint)
        .filter(PainPoint.id == pain_id, PainPoint.venture_id == venture.id)
        .first()
    )
    if pain is None:
        raise NotFoundError("Pain point not found.")
    db.delete(pain)
    db.commit()


# ---- Interview Questions ----
def list_questions(db: Session, venture: Venture) -> list[InterviewQuestion]:
    return (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.venture_id == venture.id)
        .order_by(InterviewQuestion.sort_order.asc(), InterviewQuestion.created_at.asc())
        .all()
    )


def create_question(
    db: Session, venture: Venture, payload: InterviewQuestionCreateRequest
) -> InterviewQuestion:
    question = InterviewQuestion(venture_id=venture.id, **payload.model_dump())
    db.add(question)
    db.commit()
    db.refresh(question)
    return question


def update_question(
    db: Session, venture: Venture, question_id: uuid.UUID, payload: InterviewQuestionUpdateRequest
) -> InterviewQuestion:
    question = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.id == question_id, InterviewQuestion.venture_id == venture.id)
        .first()
    )
    if question is None:
        raise NotFoundError("Interview question not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(question, key, value)
    db.commit()
    db.refresh(question)
    return question


def delete_question(db: Session, venture: Venture, question_id: uuid.UUID) -> None:
    question = (
        db.query(InterviewQuestion)
        .filter(InterviewQuestion.id == question_id, InterviewQuestion.venture_id == venture.id)
        .first()
    )
    if question is None:
        raise NotFoundError("Interview question not found.")
    db.delete(question)
    db.commit()


# ---- Hypotheses ----
def _serialize_hypothesis(h: Hypothesis) -> HypothesisResponse:
    return HypothesisResponse(
        id=h.id,
        venture_id=h.venture_id,
        statement=h.statement,
        category=h.category,
        status=h.status,
        evidence_status=h.evidence_status,
        evidence_source=h.evidence_source,
        source_url=h.source_url,
        source_notes=h.source_notes,
        validation_notes=h.validation_notes,
        linked_interviews_count=len(h.interview_links),
        created_at=h.created_at,
        updated_at=h.updated_at,
    )


def list_hypotheses(db: Session, venture: Venture) -> list[HypothesisResponse]:
    rows = (
        db.query(Hypothesis)
        .filter(Hypothesis.venture_id == venture.id)
        .order_by(Hypothesis.created_at.desc())
        .all()
    )
    return [_serialize_hypothesis(h) for h in rows]


def create_hypothesis(
    db: Session, venture: Venture, payload: HypothesisCreateRequest
) -> HypothesisResponse:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    hyp = Hypothesis(venture_id=venture.id, **data)
    db.add(hyp)
    db.commit()
    db.refresh(hyp)
    return _serialize_hypothesis(hyp)


def update_hypothesis(
    db: Session, venture: Venture, hypothesis_id: uuid.UUID, payload: HypothesisUpdateRequest
) -> HypothesisResponse:
    hyp = (
        db.query(Hypothesis)
        .filter(Hypothesis.id == hypothesis_id, Hypothesis.venture_id == venture.id)
        .first()
    )
    if hyp is None:
        raise NotFoundError("Hypothesis not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(hyp, key, value)
    db.commit()
    db.refresh(hyp)
    return _serialize_hypothesis(hyp)


def delete_hypothesis(db: Session, venture: Venture, hypothesis_id: uuid.UUID) -> None:
    hyp = (
        db.query(Hypothesis)
        .filter(Hypothesis.id == hypothesis_id, Hypothesis.venture_id == venture.id)
        .first()
    )
    if hyp is None:
        raise NotFoundError("Hypothesis not found.")
    db.delete(hyp)
    db.commit()


# ---- Customer Interviews ----
def _serialize_interview(interview: CustomerInterview) -> InterviewResponse:
    return InterviewResponse(
        id=interview.id,
        venture_id=interview.venture_id,
        persona_id=interview.persona_id,
        interviewee_alias=interview.interviewee_alias,
        segment_label=interview.segment_label,
        interview_date=interview.interview_date,
        pain_severity=interview.pain_severity,
        current_workaround=interview.current_workaround,
        key_takeaways=interview.key_takeaways,
        direct_quotes=interview.direct_quotes or [],
        quote_consent=interview.quote_consent,
        feedback_category=interview.feedback_category,
        recurring_problem_tags=interview.recurring_problem_tags or [],
        evidence_status=interview.evidence_status,
        evidence_source=interview.evidence_source,
        source_url=interview.source_url,
        source_notes=interview.source_notes,
        linked_hypothesis_ids=[link.hypothesis_id for link in interview.hypothesis_links],
        created_at=interview.created_at,
        updated_at=interview.updated_at,
    )


def list_interviews(db: Session, venture: Venture) -> list[InterviewResponse]:
    rows = (
        db.query(CustomerInterview)
        .filter(CustomerInterview.venture_id == venture.id)
        .order_by(CustomerInterview.interview_date.desc(), CustomerInterview.created_at.desc())
        .all()
    )
    return [_serialize_interview(i) for i in rows]


def create_interview(
    db: Session, venture: Venture, payload: InterviewCreateRequest
) -> InterviewResponse:
    links_input = payload.hypothesis_links
    data = payload.model_dump(exclude={"hypothesis_links"})
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE

    interview = CustomerInterview(venture_id=venture.id, **data)
    db.add(interview)
    db.flush()

    if links_input:
        valid_hyp_ids = {
            h.id
            for h in db.query(Hypothesis.id).filter(Hypothesis.venture_id == venture.id).all()
        }
        for link in links_input:
            if link.hypothesis_id in valid_hyp_ids:
                db.add(
                    HypothesisInterviewLink(
                        hypothesis_id=link.hypothesis_id,
                        interview_id=interview.id,
                        support_direction=link.support_direction,
                        note=link.note,
                    )
                )

    db.commit()
    db.refresh(interview)
    return _serialize_interview(interview)


def update_interview(
    db: Session, venture: Venture, interview_id: uuid.UUID, payload: InterviewUpdateRequest
) -> InterviewResponse:
    interview = (
        db.query(CustomerInterview)
        .filter(CustomerInterview.id == interview_id, CustomerInterview.venture_id == venture.id)
        .first()
    )
    if interview is None:
        raise NotFoundError("Customer interview not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(interview, key, value)
    db.commit()
    db.refresh(interview)
    return _serialize_interview(interview)


def delete_interview(db: Session, venture: Venture, interview_id: uuid.UUID) -> None:
    interview = (
        db.query(CustomerInterview)
        .filter(CustomerInterview.id == interview_id, CustomerInterview.venture_id == venture.id)
        .first()
    )
    if interview is None:
        raise NotFoundError("Customer interview not found.")
    db.delete(interview)
    db.commit()


def link_interview_to_hypothesis(
    db: Session, venture: Venture, interview_id: uuid.UUID, payload: HypothesisLinkInput
) -> InterviewResponse:
    interview = (
        db.query(CustomerInterview)
        .filter(CustomerInterview.id == interview_id, CustomerInterview.venture_id == venture.id)
        .first()
    )
    if interview is None:
        raise NotFoundError("Customer interview not found.")

    hyp = (
        db.query(Hypothesis)
        .filter(Hypothesis.id == payload.hypothesis_id, Hypothesis.venture_id == venture.id)
        .first()
    )
    if hyp is None:
        raise NotFoundError("Hypothesis not found.")

    existing = (
        db.query(HypothesisInterviewLink)
        .filter(
            HypothesisInterviewLink.hypothesis_id == hyp.id,
            HypothesisInterviewLink.interview_id == interview.id,
        )
        .first()
    )
    if existing is None:
        db.add(
            HypothesisInterviewLink(
                hypothesis_id=hyp.id,
                interview_id=interview.id,
                support_direction=payload.support_direction,
                note=payload.note,
            )
        )
    else:
        existing.support_direction = payload.support_direction
        existing.note = payload.note

    db.commit()
    db.refresh(interview)
    return _serialize_interview(interview)


# ---- Discovery Analytics (Pandas Aggregation — Strictly From Logged Data) ----
def compute_discovery_analytics(venture: Venture) -> DiscoveryAnalyticsResponse:
    interviews = venture.interviews
    interviews_total = len(interviews)

    # Evidence status breakdown across all discovery findings
    status_counts = {status.value: 0 for status in EvidenceStatus}
    if venture.problem_statement is not None:
        status_counts[venture.problem_statement.evidence_status.value] += 1
    for p in venture.personas:
        status_counts[p.evidence_status.value] += 1
    for pp in venture.pain_points:
        status_counts[pp.evidence_status.value] += 1
    for h in venture.hypotheses:
        status_counts[h.evidence_status.value] += 1
    for i in interviews:
        status_counts[i.evidence_status.value] += 1

    if interviews_total == 0:
        return DiscoveryAnalyticsResponse(
            interviews_total=0,
            average_pain_severity=None,
            recurring_problems=[],
            feedback_by_category=[],
            evidence_status_breakdown=status_counts,
        )

    df = pd.DataFrame(
        [
            {
                "pain_severity": i.pain_severity,
                "feedback_category": i.feedback_category.value,
                "tags": i.recurring_problem_tags or [],
            }
            for i in interviews
        ]
    )

    avg_pain = round(float(df["pain_severity"].mean()), 2)

    # Feedback category breakdown
    cat_counts = df["feedback_category"].value_counts()
    feedback_by_category = [
        CategoryCountItem(category=str(cat), count=int(cnt)) for cat, cnt in cat_counts.items()
    ]

    # Recurring problem tag aggregation
    tag_rows = []
    for _, row in df.iterrows():
        for raw_tag in row["tags"]:
            cleaned = str(raw_tag).strip().lower()
            if cleaned:
                tag_rows.append({"tag": cleaned, "pain_severity": row["pain_severity"]})

    recurring_problems: list[RecurringProblemItem] = []
    if tag_rows:
        tag_df = pd.DataFrame(tag_rows)
        grouped = (
            tag_df.groupby("tag", as_index=False)
            .agg(mention_count=("pain_severity", "count"), avg_pain=("pain_severity", "mean"))
            .sort_values(by=["mention_count", "avg_pain"], ascending=[False, False])
        )
        for _, g_row in grouped.iterrows():
            cnt = int(g_row["mention_count"])
            recurring_problems.append(
                RecurringProblemItem(
                    tag=str(g_row["tag"]),
                    mention_count=cnt,
                    avg_pain_severity=round(float(g_row["avg_pain"]), 2),
                    is_recurring=cnt >= 2,
                )
            )

    return DiscoveryAnalyticsResponse(
        interviews_total=interviews_total,
        average_pain_severity=avg_pain,
        recurring_problems=recurring_problems,
        feedback_by_category=feedback_by_category,
        evidence_status_breakdown=status_counts,
    )
