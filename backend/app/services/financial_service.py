"""Deterministic Pandas/NumPy Financial Planning & 3-Scenario Modeling Engine."""

import math

import numpy as np
import pandas as pd
from sqlalchemy.orm import Session

from app.models.enums import EvidenceSource
from app.models.financials import FinancialAssumption
from app.models.venture import Venture
from app.schemas.financials import (
    FinancialAssumptionUpsertRequest,
    FinancialModelResponse,
    MonthlyForecastPoint,
    ScenarioResult,
)

PROJECTION_DISCLAIMER = (
    "All financial metrics, forecasts, and scenarios are hypothetical projections derived from "
    "editable founder assumptions—never actual historical business performance."
)


def upsert_financial_assumptions(
    db: Session, venture: Venture, payload: FinancialAssumptionUpsertRequest
) -> FinancialAssumption:
    data = payload.model_dump()
    if venture.is_synthetic_demo:
        for k in ("arpu_source", "cogs_source", "cac_source", "churn_source"):
            data[k] = EvidenceSource.SYNTHETIC_SAMPLE

    existing = venture.financial_assumption
    if existing is None:
        existing = FinancialAssumption(venture_id=venture.id, **data)
        db.add(existing)
    else:
        for key, value in data.items():
            setattr(existing, key, value)
    db.commit()
    db.refresh(existing)
    return existing


def simulate_single_scenario(
    scenario_name: str,
    arpu: float,
    cogs: float,
    cac: float,
    monthly_churn_rate: float,
    fixed_monthly_burn: float,
    starting_cash: float,
    initial_setup_cost: float,
    new_users_monthly: int,
    months: int = 12,
) -> ScenarioResult:
    """Compute customer economics, business economics, financial health, and 12-month forecast."""
    churn = float(np.clip(monthly_churn_rate, 0.0, 1.0))
    retention = 1.0 - churn

    gross_profit_per_user = arpu - cogs
    gross_margin_pct = round((gross_profit_per_user / arpu) * 100.0, 2) if arpu > 0 else 0.0
    contribution_margin_per_user = gross_profit_per_user
    contribution_margin_pct = gross_margin_pct

    # Graceful LTV cap when churn is 0 (assume 36-month lifetime horizon instead of infinity)
    effective_churn = max(churn, 1.0 / 36.0)
    ltv = round(max(contribution_margin_per_user, 0.0) / effective_churn, 2)
    ltv_cac_ratio = round(ltv / cac, 2) if cac > 0 else None
    cac_payback = (
        round(cac / contribution_margin_per_user, 2)
        if contribution_margin_per_user > 0 and cac > 0
        else (0.0 if cac == 0 and contribution_margin_per_user > 0 else None)
    )

    if contribution_margin_per_user > 0:
        breakeven_customers = int(math.ceil(fixed_monthly_burn / contribution_margin_per_user))
        breakeven_revenue = round(breakeven_customers * arpu, 2)
    else:
        breakeven_customers = None
        breakeven_revenue = None

    # 12-Month Projection via NumPy/Pandas
    rows = []
    active = 0.0
    cash = starting_cash - initial_setup_cost
    min_cash_seen = cash
    runway_months: float | None = None

    for m in range(1, months + 1):
        active = active * retention + float(new_users_monthly)
        revenue = active * arpu
        total_cogs = active * cogs
        acq_spend = float(new_users_monthly) * cac
        opex = fixed_monthly_burn
        total_expenses = total_cogs + acq_spend + opex
        gross_profit = revenue - total_cogs
        net_cash_flow = revenue - total_expenses
        prev_cash = cash
        cash = cash + net_cash_flow
        min_cash_seen = min(min_cash_seen, cash)

        if runway_months is None and cash <= 0:
            if net_cash_flow < 0 and prev_cash > 0:
                fraction = prev_cash / abs(net_cash_flow)
                runway_months = round((m - 1) + fraction, 1)
            else:
                runway_months = float(m - 1)

        rows.append(
            {
                "month": m,
                "active_customers": round(active, 1),
                "revenue": round(revenue, 2),
                "cogs": round(total_cogs, 2),
                "acquisition_spend": round(acq_spend, 2),
                "operating_expenses": round(opex, 2),
                "total_expenses": round(total_expenses, 2),
                "gross_profit": round(gross_profit, 2),
                "net_cash_flow": round(net_cash_flow, 2),
                "ending_cash": round(cash, 2),
            }
        )

    df = pd.DataFrame(rows)
    month_1 = rows[0]
    month_1_gross_burn = round(float(month_1["total_expenses"]), 2)
    month_1_net_burn = round(max(0.0, float(-month_1["net_cash_flow"])), 2)

    # If still cash-positive at month 12 but burning cash at month 12, project remaining runway
    if runway_months is None and rows[-1]["net_cash_flow"] < 0 and rows[-1]["ending_cash"] > 0:
        extra_months = rows[-1]["ending_cash"] / abs(rows[-1]["net_cash_flow"])
        runway_months = round(months + extra_months, 1)

    # Initial capital requirement: setup cost + peak cumulative operating deficit over 12 months
    peak_deficit = max(0.0, starting_cash - min_cash_seen)
    initial_capital_req = round(max(initial_setup_cost, peak_deficit), 2)

    return ScenarioResult(
        scenario_name=scenario_name,
        arpu_monthly=round(arpu, 2),
        cac=round(cac, 2),
        ltv=ltv,
        ltv_cac_ratio=ltv_cac_ratio,
        monthly_churn_rate_pct=round(churn * 100.0, 2),
        monthly_retention_rate_pct=round(retention * 100.0, 2),
        cac_payback_months=cac_payback,
        cogs_per_user=round(cogs, 2),
        gross_profit_per_user=round(gross_profit_per_user, 2),
        gross_margin_pct=gross_margin_pct,
        contribution_margin_per_user=round(contribution_margin_per_user, 2),
        contribution_margin_pct=contribution_margin_pct,
        monthly_operating_expenses=round(fixed_monthly_burn, 2),
        breakeven_customers=breakeven_customers,
        breakeven_monthly_revenue=breakeven_revenue,
        month_1_gross_burn=month_1_gross_burn,
        month_1_net_burn=month_1_net_burn,
        cash_runway_months=runway_months,
        initial_capital_requirement=initial_capital_req,
        year_1_total_revenue=round(float(df["revenue"].sum()), 2),
        year_1_total_expenses=round(float(df["total_expenses"].sum()), 2),
        ending_cash_month_12=round(float(rows[-1]["ending_cash"]), 2),
        monthly_forecast=[MonthlyForecastPoint(**r) for r in rows],
    )


def build_financial_model(
    currency: str,
    arpu: float,
    cogs: float,
    cac: float,
    monthly_churn_rate: float,
    fixed_monthly_burn: float,
    starting_cash: float,
    initial_setup_cost: float,
    new_users_monthly: int,
    sources_map: dict[str, str],
) -> FinancialModelResponse:
    """Run Optimistic, Base, and Conservative scenarios from a single set of assumptions."""
    base = simulate_single_scenario(
        scenario_name="Base",
        arpu=arpu,
        cogs=cogs,
        cac=cac,
        monthly_churn_rate=monthly_churn_rate,
        fixed_monthly_burn=fixed_monthly_burn,
        starting_cash=starting_cash,
        initial_setup_cost=initial_setup_cost,
        new_users_monthly=new_users_monthly,
    )
    optimistic = simulate_single_scenario(
        scenario_name="Optimistic",
        arpu=arpu * 1.10,
        cogs=cogs * 0.95,
        cac=cac * 0.80,
        monthly_churn_rate=monthly_churn_rate * 0.75,
        fixed_monthly_burn=fixed_monthly_burn,
        starting_cash=starting_cash,
        initial_setup_cost=initial_setup_cost,
        new_users_monthly=max(int(round(new_users_monthly * 1.25)), new_users_monthly),
    )
    conservative = simulate_single_scenario(
        scenario_name="Conservative",
        arpu=arpu * 0.90,
        cogs=cogs * 1.05,
        cac=cac * 1.30,
        monthly_churn_rate=min(monthly_churn_rate * 1.50, 1.0),
        fixed_monthly_burn=fixed_monthly_burn * 1.10,
        starting_cash=starting_cash,
        initial_setup_cost=initial_setup_cost,
        new_users_monthly=max(int(round(new_users_monthly * 0.75)), 0),
    )
    return FinancialModelResponse(
        currency=currency,
        is_hypothetical_projection=True,
        projection_disclaimer=PROJECTION_DISCLAIMER,
        assumptions_evidence_summary=sources_map,
        base=base,
        optimistic=optimistic,
        conservative=conservative,
    )


def model_from_record(rec: FinancialAssumption) -> FinancialModelResponse:
    return build_financial_model(
        currency=rec.currency,
        arpu=float(rec.arpu_monthly),
        cogs=float(rec.cogs_per_user_monthly),
        cac=float(rec.cac_amount),
        monthly_churn_rate=float(rec.monthly_churn_rate),
        fixed_monthly_burn=float(rec.fixed_monthly_burn),
        starting_cash=float(rec.starting_cash),
        initial_setup_cost=float(rec.initial_setup_cost_usd),
        new_users_monthly=int(rec.expected_new_users_monthly),
        sources_map={
            "arpu": rec.arpu_source.value,
            "cogs": rec.cogs_source.value,
            "cac": rec.cac_source.value,
            "churn": rec.churn_source.value,
        },
    )
