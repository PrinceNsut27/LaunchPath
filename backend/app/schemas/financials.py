"""Pydantic v2 schemas for Financial Planning, Unit Economics, and 3-Scenario Modeling."""

from datetime import datetime
from decimal import Decimal
import uuid

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import EvidenceSource, EvidenceStatus


class FinancialAssumptionUpsertRequest(BaseModel):
    currency: str = Field(default="USD", max_length=10)
    arpu_monthly: Decimal = Field(..., ge=0)
    arpu_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION
    cogs_per_user_monthly: Decimal = Field(..., ge=0)
    cogs_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION
    cac_amount: Decimal = Field(..., ge=0)
    cac_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION
    monthly_churn_rate: Decimal = Field(..., ge=0, le=1)
    churn_source: EvidenceSource = EvidenceSource.FOUNDER_ASSUMPTION
    fixed_monthly_burn: Decimal = Field(..., ge=0)
    starting_cash: Decimal = Field(..., ge=0)
    initial_setup_cost_usd: Decimal = Field(default=Decimal("0.00"), ge=0)
    expected_new_users_monthly: int = Field(..., ge=0)
    evidence_status: EvidenceStatus = EvidenceStatus.ASSUMPTION
    assumptions_notes: str | None = Field(default=None, max_length=2500)


class FinancialAssumptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    venture_id: uuid.UUID
    currency: str
    arpu_monthly: Decimal
    arpu_source: EvidenceSource
    cogs_per_user_monthly: Decimal
    cogs_source: EvidenceSource
    cac_amount: Decimal
    cac_source: EvidenceSource
    monthly_churn_rate: Decimal
    churn_source: EvidenceSource
    fixed_monthly_burn: Decimal
    starting_cash: Decimal
    initial_setup_cost_usd: Decimal
    expected_new_users_monthly: int
    evidence_status: EvidenceStatus
    assumptions_notes: str | None
    updated_at: datetime


class MonthlyForecastPoint(BaseModel):
    month: int
    active_customers: float
    revenue: float
    cogs: float
    acquisition_spend: float
    operating_expenses: float
    total_expenses: float
    gross_profit: float
    net_cash_flow: float
    ending_cash: float


class ScenarioResult(BaseModel):
    scenario_name: str  # Optimistic | Base | Conservative
    # Customer economics
    arpu_monthly: float
    cac: float
    ltv: float
    ltv_cac_ratio: float | None
    monthly_churn_rate_pct: float
    monthly_retention_rate_pct: float
    cac_payback_months: float | None
    # Business economics
    cogs_per_user: float
    gross_profit_per_user: float
    gross_margin_pct: float
    contribution_margin_per_user: float
    contribution_margin_pct: float
    monthly_operating_expenses: float
    breakeven_customers: int | None
    breakeven_monthly_revenue: float | None
    # Financial health
    month_1_gross_burn: float
    month_1_net_burn: float
    cash_runway_months: float | None  # None means cash-flow positive across 12-month horizon
    initial_capital_requirement: float
    year_1_total_revenue: float
    year_1_total_expenses: float
    ending_cash_month_12: float
    monthly_forecast: list[MonthlyForecastPoint]


class FinancialModelResponse(BaseModel):
    currency: str
    is_hypothetical_projection: bool = True
    projection_disclaimer: str
    assumptions_evidence_summary: dict[str, str]
    base: ScenarioResult
    optimistic: ScenarioResult
    conservative: ScenarioResult
