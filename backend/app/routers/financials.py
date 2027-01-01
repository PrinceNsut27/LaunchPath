"""Financial Planning & Unit Economics REST API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_owned_venture
from app.models.venture import Venture
from app.schemas.financials import (
    FinancialAssumptionResponse,
    FinancialAssumptionUpsertRequest,
    FinancialModelResponse,
)
from app.services import financial_service

router = APIRouter(prefix="/ventures/{venture_id}/financials", tags=["Financial Planning"])


@router.get("", response_model=FinancialAssumptionResponse | None)
def get_financial_assumptions(venture: Venture = Depends(get_owned_venture)):
    if venture.financial_assumption is None:
        return None
    return FinancialAssumptionResponse.model_validate(venture.financial_assumption)


@router.put("", response_model=FinancialAssumptionResponse)
def upsert_financial_assumptions(
    payload: FinancialAssumptionUpsertRequest,
    venture: Venture = Depends(get_owned_venture),
    db: Session = Depends(get_db),
):
    rec = financial_service.upsert_financial_assumptions(db, venture, payload)
    return FinancialAssumptionResponse.model_validate(rec)


@router.get("/model", response_model=FinancialModelResponse | None)
def get_saved_financial_model(venture: Venture = Depends(get_owned_venture)):
    if venture.financial_assumption is None:
        return None
    return financial_service.model_from_record(venture.financial_assumption)


@router.post("/simulate", response_model=FinancialModelResponse)
def simulate_financial_model(
    payload: FinancialAssumptionUpsertRequest,
    _venture: Venture = Depends(get_owned_venture),
):
    """Run dynamic 3-scenario simulation without mutating saved database assumptions."""
    return financial_service.build_financial_model(
        currency=payload.currency,
        arpu=float(payload.arpu_monthly),
        cogs=float(payload.cogs_per_user_monthly),
        cac=float(payload.cac_amount),
        monthly_churn_rate=float(payload.monthly_churn_rate),
        fixed_monthly_burn=float(payload.fixed_monthly_burn),
        starting_cash=float(payload.starting_cash),
        initial_setup_cost=float(payload.initial_setup_cost_usd),
        new_users_monthly=int(payload.expected_new_users_monthly),
        sources_map={
            "arpu": payload.arpu_source.value,
            "cogs": payload.cogs_source.value,
            "cac": payload.cac_source.value,
            "churn": payload.churn_source.value,
        },
    )
