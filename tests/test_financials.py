"""Phase 6 tests: Unit Economics Math, Edge Cases, 3-Scenario Comparison & Financials API."""

from fastapi.testclient import TestClient

from app.services.financial_service import build_financial_model, simulate_single_scenario


def _auth_headers(client: TestClient, email: str, name: str = "Founder") -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "StrongPassword1", "full_name": name},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_unit_economics_core_formulas() -> None:
    res = simulate_single_scenario(
        scenario_name="Base",
        arpu=20.0,
        cogs=4.0,
        cac=32.0,
        monthly_churn_rate=0.10,
        fixed_monthly_burn=800.0,
        starting_cash=5000.0,
        initial_setup_cost=400.0,
        new_users_monthly=15,
    )
    assert res.gross_profit_per_user == 16.0
    assert res.gross_margin_pct == 80.0
    assert res.contribution_margin_per_user == 16.0
    assert res.monthly_retention_rate_pct == 90.0
    assert res.monthly_churn_rate_pct == 10.0
    assert res.ltv == 160.0  # 16 / 0.10
    assert res.ltv_cac_ratio == 5.0  # 160 / 32
    assert res.cac_payback_months == 2.0  # 32 / 16
    assert res.breakeven_customers == 50  # ceil(800 / 16)
    assert res.breakeven_monthly_revenue == 1000.0
    assert len(res.monthly_forecast) == 12
    assert res.initial_capital_requirement >= 400.0


def test_unit_economics_edge_cases_zero_churn_and_negative_margin() -> None:
    # Zero churn must cap gracefully without ZeroDivisionError
    zero_churn = simulate_single_scenario(
        scenario_name="ZeroChurn",
        arpu=10.0,
        cogs=2.0,
        cac=0.0,
        monthly_churn_rate=0.0,
        fixed_monthly_burn=200.0,
        starting_cash=1000.0,
        initial_setup_cost=0.0,
        new_users_monthly=10,
    )
    assert zero_churn.ltv == 288.0  # 8 * 36 months cap
    assert zero_churn.ltv_cac_ratio is None  # CAC == 0
    assert zero_churn.cac_payback_months == 0.0

    # Negative contribution margin (COGS > ARPU) -> breakeven is None
    neg_margin = simulate_single_scenario(
        scenario_name="NegMargin",
        arpu=5.0,
        cogs=8.0,
        cac=20.0,
        monthly_churn_rate=0.10,
        fixed_monthly_burn=500.0,
        starting_cash=1000.0,
        initial_setup_cost=0.0,
        new_users_monthly=10,
    )
    assert neg_margin.contribution_margin_per_user == -3.0
    assert neg_margin.breakeven_customers is None
    assert neg_margin.ltv == 0.0
    assert neg_margin.cash_runway_months is not None


def test_three_scenario_ordering() -> None:
    model = build_financial_model(
        currency="USD",
        arpu=25.0,
        cogs=5.0,
        cac=40.0,
        monthly_churn_rate=0.08,
        fixed_monthly_burn=1000.0,
        starting_cash=8000.0,
        initial_setup_cost=500.0,
        new_users_monthly=20,
        sources_map={"arpu": "founder_assumption", "cogs": "founder_assumption", "cac": "founder_assumption", "churn": "founder_assumption"},
    )
    assert model.is_hypothetical_projection is True
    assert "hypothetical" in model.projection_disclaimer.lower()
    assert model.optimistic.ltv > model.base.ltv > model.conservative.ltv
    assert model.optimistic.year_1_total_revenue > model.base.year_1_total_revenue > model.conservative.year_1_total_revenue


def test_financials_api_upsert_simulate_and_isolation(client: TestClient) -> None:
    headers_a = _auth_headers(client, "fin_a@university.edu", "Owner A")
    headers_b = _auth_headers(client, "fin_b@university.edu", "Owner B")

    venture_id = client.post(
        "/api/v1/ventures",
        headers=headers_a,
        json={"name": "FinVenture", "one_liner": "Testing unit economics API."},
    ).json()["id"]

    payload = {
        "currency": "USD",
        "arpu_monthly": "20.00",
        "cogs_per_user_monthly": "3.00",
        "cac_amount": "30.00",
        "monthly_churn_rate": "0.0800",
        "fixed_monthly_burn": "600.00",
        "starting_cash": "4000.00",
        "initial_setup_cost_usd": "300.00",
        "expected_new_users_monthly": 15,
    }
    put_res = client.put(f"/api/v1/ventures/{venture_id}/financials", headers=headers_a, json=payload)
    assert put_res.status_code == 200

    model_res = client.get(f"/api/v1/ventures/{venture_id}/financials/model", headers=headers_a)
    assert model_res.status_code == 200
    assert model_res.json()["is_hypothetical_projection"] is True

    sim_res = client.post(f"/api/v1/ventures/{venture_id}/financials/simulate", headers=headers_a, json=payload)
    assert sim_res.status_code == 200
    assert sim_res.json()["base"]["gross_margin_pct"] == 85.0

    # Isolation check
    assert client.get(f"/api/v1/ventures/{venture_id}/financials", headers=headers_b).status_code == 404
