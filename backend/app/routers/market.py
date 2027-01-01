"""Market Research REST API endpoints (Industry, Segments, Competitors, TAM/SAM/SOM)."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_owned_venture
from app.models.venture import Venture
from app.schemas.common import MessageResponse
from app.schemas.market import (
    CompetitorCreateRequest,
    CompetitorResponse,
    CompetitorUpdateRequest,
    IndustryAnalysisResponse,
    IndustryAnalysisUpsertRequest,
    MarketSegmentCreateRequest,
    MarketSegmentResponse,
    MarketSegmentUpdateRequest,
    MarketSizingResponse,
    MarketSizingUpsertRequest,
)
from app.services import market_service

router = APIRouter(prefix="/ventures/{venture_id}/market", tags=["Market Research"])


# ---- Industry Analysis ----
@router.get("/industry", response_model=IndustryAnalysisResponse | None)
def get_industry_analysis(venture: Venture = Depends(get_owned_venture)):
    if venture.industry_analysis is None:
        return None
    return IndustryAnalysisResponse.model_validate(venture.industry_analysis)


@router.put("/industry", response_model=IndustryAnalysisResponse)
def upsert_industry_analysis(
    payload: IndustryAnalysisUpsertRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    record = market_service.upsert_industry_analysis(db, venture, payload)
    return IndustryAnalysisResponse.model_validate(record)


# ---- Customer Segment Analysis ----
@router.get("/segments", response_model=list[MarketSegmentResponse])
def list_segments(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [
        MarketSegmentResponse.model_validate(s) for s in market_service.list_segments(db, venture)
    ]


@router.post("/segments", response_model=MarketSegmentResponse, status_code=status.HTTP_201_CREATED)
def create_segment(
    payload: MarketSegmentCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return MarketSegmentResponse.model_validate(market_service.create_segment(db, venture, payload))


@router.patch("/segments/{segment_id}", response_model=MarketSegmentResponse)
def update_segment(
    segment_id: uuid.UUID,
    payload: MarketSegmentUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return MarketSegmentResponse.model_validate(
        market_service.update_segment(db, venture, segment_id, payload)
    )


@router.delete("/segments/{segment_id}", response_model=MessageResponse)
def delete_segment(
    segment_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    market_service.delete_segment(db, venture, segment_id)
    return MessageResponse(message="Market segment deleted.")


# ---- Competitors ----
@router.get("/competitors", response_model=list[CompetitorResponse])
def list_competitors(
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return [
        CompetitorResponse.model_validate(c) for c in market_service.list_competitors(db, venture)
    ]


@router.post("/competitors", response_model=CompetitorResponse, status_code=status.HTTP_201_CREATED)
def create_competitor(
    payload: CompetitorCreateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return CompetitorResponse.model_validate(market_service.create_competitor(db, venture, payload))


@router.patch("/competitors/{competitor_id}", response_model=CompetitorResponse)
def update_competitor(
    competitor_id: uuid.UUID,
    payload: CompetitorUpdateRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    return CompetitorResponse.model_validate(
        market_service.update_competitor(db, venture, competitor_id, payload)
    )


@router.delete("/competitors/{competitor_id}", response_model=MessageResponse)
def delete_competitor(
    competitor_id: uuid.UUID,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    market_service.delete_competitor(db, venture, competitor_id)
    return MessageResponse(message="Competitor deleted.")


# ---- Bottom-Up Market Sizing (TAM / SAM / SOM) ----
@router.get("/sizing", response_model=MarketSizingResponse | None)
def get_market_sizing(venture: Venture = Depends(get_owned_venture)):
    if venture.market_sizing is None:
        return None
    return MarketSizingResponse.model_validate(venture.market_sizing)


@router.put("/sizing", response_model=MarketSizingResponse)
def upsert_market_sizing(
    payload: MarketSizingUpsertRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    record = market_service.upsert_market_sizing(db, venture, payload)
    return MarketSizingResponse.model_validate(record)
