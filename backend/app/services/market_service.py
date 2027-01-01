"""Market Research CRUD service (Industry Analysis, Segments, Competitors, TAM/SAM/SOM)."""

import uuid

from sqlalchemy.orm import Session

from app.exceptions import NotFoundError
from app.models.enums import EvidenceSource
from app.models.market import Competitor, IndustryAnalysis, MarketSegment, MarketSizing
from app.models.venture import Venture
from app.schemas.market import (
    CompetitorCreateRequest,
    CompetitorUpdateRequest,
    IndustryAnalysisUpsertRequest,
    MarketSegmentCreateRequest,
    MarketSegmentUpdateRequest,
    MarketSizingUpsertRequest,
)


# ---- Industry Analysis ----
def upsert_industry_analysis(
    db: Session, venture: Venture, payload: IndustryAnalysisUpsertRequest
) -> IndustryAnalysis:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE

    existing = venture.industry_analysis
    if existing is None:
        existing = IndustryAnalysis(venture_id=venture.id, **data)
        db.add(existing)
    else:
        for key, value in data.items():
            setattr(existing, key, value)
    db.commit()
    db.refresh(existing)
    return existing


# ---- Market Segments ----
def list_segments(db: Session, venture: Venture) -> list[MarketSegment]:
    return (
        db.query(MarketSegment)
        .filter(MarketSegment.venture_id == venture.id)
        .order_by(MarketSegment.urgency_score.desc(), MarketSegment.created_at.desc())
        .all()
    )


def create_segment(
    db: Session, venture: Venture, payload: MarketSegmentCreateRequest
) -> MarketSegment:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    seg = MarketSegment(venture_id=venture.id, **data)
    db.add(seg)
    db.commit()
    db.refresh(seg)
    return seg


def update_segment(
    db: Session, venture: Venture, segment_id: uuid.UUID, payload: MarketSegmentUpdateRequest
) -> MarketSegment:
    seg = (
        db.query(MarketSegment)
        .filter(MarketSegment.id == segment_id, MarketSegment.venture_id == venture.id)
        .first()
    )
    if seg is None:
        raise NotFoundError("Market segment not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(seg, key, value)
    db.commit()
    db.refresh(seg)
    return seg


def delete_segment(db: Session, venture: Venture, segment_id: uuid.UUID) -> None:
    seg = (
        db.query(MarketSegment)
        .filter(MarketSegment.id == segment_id, MarketSegment.venture_id == venture.id)
        .first()
    )
    if seg is None:
        raise NotFoundError("Market segment not found.")
    db.delete(seg)
    db.commit()


# ---- Competitors ----
def list_competitors(db: Session, venture: Venture) -> list[Competitor]:
    return (
        db.query(Competitor)
        .filter(Competitor.venture_id == venture.id)
        .order_by(Competitor.competitor_type.asc(), Competitor.created_at.desc())
        .all()
    )


def create_competitor(
    db: Session, venture: Venture, payload: CompetitorCreateRequest
) -> Competitor:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE
    comp = Competitor(venture_id=venture.id, **data)
    db.add(comp)
    db.commit()
    db.refresh(comp)
    return comp


def update_competitor(
    db: Session, venture: Venture, competitor_id: uuid.UUID, payload: CompetitorUpdateRequest
) -> Competitor:
    comp = (
        db.query(Competitor)
        .filter(Competitor.id == competitor_id, Competitor.venture_id == venture.id)
        .first()
    )
    if comp is None:
        raise NotFoundError("Competitor not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(comp, key, value)
    db.commit()
    db.refresh(comp)
    return comp


def delete_competitor(db: Session, venture: Venture, competitor_id: uuid.UUID) -> None:
    comp = (
        db.query(Competitor)
        .filter(Competitor.id == competitor_id, Competitor.venture_id == venture.id)
        .first()
    )
    if comp is None:
        raise NotFoundError("Competitor not found.")
    db.delete(comp)
    db.commit()


# ---- Bottom-Up Market Sizing ----
def upsert_market_sizing(
    db: Session, venture: Venture, payload: MarketSizingUpsertRequest
) -> MarketSizing:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        data["evidence_source"] = EvidenceSource.SYNTHETIC_SAMPLE

    existing = venture.market_sizing
    if existing is None:
        existing = MarketSizing(venture_id=venture.id, **data)
        db.add(existing)
    else:
        for key, value in data.items():
            setattr(existing, key, value)
    db.commit()
    db.refresh(existing)
    return existing
