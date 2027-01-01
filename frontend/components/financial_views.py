"""Stage 6: Financial Planning, Unit Economics & 3-Scenario Plotly Visualizations."""

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from api_client import APIClientError
from components.badges import render_synthetic_demo_banner
from state import get_client

EVIDENCE_SOURCE_OPTIONS = [
    "founder_assumption",
    "external_research",
    "experiment_result",
    "customer_interview",
]


def _fmt(val: str) -> str:
    return val.replace("_", " ").title()


def render_financial_module(venture: dict[str, Any]) -> None:
    """Interactive Financial Planning & Scenario Simulator."""
    render_synthetic_demo_banner(venture)
    venture_id = venture["id"]
    client = get_client()

    st.title("Stage 6: Financial Planning & Unit Economics")
    st.warning(
        "**Hypothetical projections only:** All calculations, forecasts, and scenarios below are "
        "derived from editable founder assumptions and do not represent actual business performance."
    )

    saved = client.get_financials(venture_id) or {}

    col_inputs, col_outputs = st.columns([1, 1.8])
    with col_inputs:
        st.subheader("Editable Assumptions")
        arpu = st.number_input("ARPU (Monthly Price, $)", min_value=0.0, step=1.0, value=float(saved.get("arpu_monthly", 15.0)))
        cogs = st.number_input("COGS per User / Month ($)", min_value=0.0, step=0.5, value=float(saved.get("cogs_per_user_monthly", 2.0)))
        cac = st.number_input("Customer Acquisition Cost (CAC, $)", min_value=0.0, step=2.0, value=float(saved.get("cac_amount", 25.0)))
        churn_pct = st.slider(
            "Monthly Churn Rate (%)",
            min_value=0.0,
            max_value=50.0,
            step=0.5,
            value=round(float(saved.get("monthly_churn_rate", 0.08)) * 100.0, 1),
        )
        fixed_burn = st.number_input("Fixed Monthly Operating Expenses ($)", min_value=0.0, step=50.0, value=float(saved.get("fixed_monthly_burn", 500.0)))
        starting_cash = st.number_input("Starting Cash Balance ($)", min_value=0.0, step=500.0, value=float(saved.get("starting_cash", 5000.0)))
        setup_cost = st.number_input("Initial Setup / One-Time Capital Cost ($)", min_value=0.0, step=100.0, value=float(saved.get("initial_setup_cost_usd", 500.0)))
        new_users = st.number_input("Expected New Customers / Month", min_value=0, step=5, value=int(saved.get("expected_new_users_monthly", 20)))

        def _src_idx(key: str) -> int:
            val = saved.get(key, "founder_assumption")
            return EVIDENCE_SOURCE_OPTIONS.index(val) if val in EVIDENCE_SOURCE_OPTIONS else 0

        with st.expander("Assumption Evidence Sources & Notes", expanded=False):
            arpu_src = st.selectbox("ARPU Source", EVIDENCE_SOURCE_OPTIONS, index=_src_idx("arpu_source"), format_func=_fmt)
            cogs_src = st.selectbox("COGS Source", EVIDENCE_SOURCE_OPTIONS, index=_src_idx("cogs_source"), format_func=_fmt)
            cac_src = st.selectbox("CAC Source", EVIDENCE_SOURCE_OPTIONS, index=_src_idx("cac_source"), format_func=_fmt)
            churn_src = st.selectbox("Churn Source", EVIDENCE_SOURCE_OPTIONS, index=_src_idx("churn_source"), format_func=_fmt)
            notes = st.text_area("Assumptions Notes", value=saved.get("assumptions_notes") or "", height=70)

        payload = {
            "currency": "USD",
            "arpu_monthly": arpu,
            "arpu_source": arpu_src,
            "cogs_per_user_monthly": cogs,
            "cogs_source": cogs_src,
            "cac_amount": cac,
            "cac_source": cac_src,
            "monthly_churn_rate": round(churn_pct / 100.0, 4),
            "churn_source": churn_src,
            "fixed_monthly_burn": fixed_burn,
            "starting_cash": starting_cash,
            "initial_setup_cost_usd": setup_cost,
            "expected_new_users_monthly": int(new_users),
            "evidence_status": "assumption",
            "assumptions_notes": notes.strip() or None,
        }

        if st.button("Save Financial Assumptions", type="primary", use_container_width=True):
            try:
                client.upsert_financials(venture_id, payload)
                st.success("Financial assumptions saved to PostgreSQL.")
                st.rerun()
            except APIClientError as exc:
                st.error(exc.message)

    # Dynamic real-time simulation on every input tweak
    try:
        model = client.simulate_financials(venture_id, payload)
    except APIClientError as exc:
        st.error(exc.message)
        return

    base = model["base"]
    opt = model["optimistic"]
    cons = model["conservative"]

    with col_outputs:
        st.subheader("Base Scenario — Customer & Business Economics (Projected)")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("CAC", f"${base['cac']:,.2f}")
        k2.metric("LTV", f"${base['ltv']:,.2f}")
        k3.metric("LTV / CAC", f"{base['ltv_cac_ratio']}x" if base["ltv_cac_ratio"] is not None else "N/A")
        k4.metric("Retention / Churn", f"{base['monthly_retention_rate_pct']}% / {base['monthly_churn_rate_pct']}%")

        b1, b2, b3, b4 = st.columns(4)
        b1.metric("Gross Margin", f"{base['gross_margin_pct']}%")
        b2.metric("Contribution / User", f"${base['contribution_margin_per_user']:,.2f}")
        b3.metric("Break-Even Users", str(base["breakeven_customers"]) if base["breakeven_customers"] is not None else "N/A")
        b4.metric(
            "Cash Runway",
            f"{base['cash_runway_months']} mo" if base["cash_runway_months"] is not None else "12+ mo (Positive)",
        )

        h1, h2, h3 = st.columns(3)
        h1.metric("Month-1 Net Burn", f"${base['month_1_net_burn']:,.2f}")
        h2.metric("Initial Capital Needed", f"${base['initial_capital_requirement']:,.2f}")
        h3.metric("Year-1 Projected Revenue", f"${base['year_1_total_revenue']:,.2f}")

        # Visualizations Tabs (all 6 required Plotly charts)
        t_rev, t_be, t_runway, t_scen, t_formulas = st.tabs(
            [
                "Revenue & Expenses",
                "Break-Even & CAC vs LTV",
                "Cash Runway",
                "Scenario Comparison",
                "Formulas & Assumptions",
            ]
        )

        months = [p["month"] for p in base["monthly_forecast"]]

        with t_rev:
            fig_rev = go.Figure()
            fig_rev.add_trace(go.Scatter(x=months, y=[p["revenue"] for p in opt["monthly_forecast"]], name="Optimistic Revenue", line=dict(color="#16A34A", dash="dot")))
            fig_rev.add_trace(go.Scatter(x=months, y=[p["revenue"] for p in base["monthly_forecast"]], name="Base Revenue", line=dict(color="#2563EB", width=3)))
            fig_rev.add_trace(go.Scatter(x=months, y=[p["revenue"] for p in cons["monthly_forecast"]], name="Conservative Revenue", line=dict(color="#D97706", dash="dash")))
            fig_rev.update_layout(title="12-Month Projected Revenue by Scenario", xaxis_title="Month", yaxis_title="USD", height=270, margin=dict(l=15, r=15, t=35, b=15))
            st.plotly_chart(fig_rev, use_container_width=True)

            fig_exp = go.Figure()
            fig_exp.add_trace(go.Bar(x=months, y=[p["cogs"] for p in base["monthly_forecast"]], name="COGS", marker_color="#6B7280"))
            fig_exp.add_trace(go.Bar(x=months, y=[p["acquisition_spend"] for p in base["monthly_forecast"]], name="Acquisition Spend", marker_color="#D97706"))
            fig_exp.add_trace(go.Bar(x=months, y=[p["operating_expenses"] for p in base["monthly_forecast"]], name="Fixed OpEx", marker_color="#DC2626"))
            fig_exp.update_layout(barmode="stack", title="Base Scenario — Monthly Expense Forecast", xaxis_title="Month", yaxis_title="USD", height=260, margin=dict(l=15, r=15, t=35, b=15))
            st.plotly_chart(fig_exp, use_container_width=True)

        with t_be:
            c_be1, c_be2 = st.columns(2)
            with c_be1:
                fig_be = go.Figure()
                fig_be.add_trace(go.Scatter(x=months, y=[p["revenue"] for p in base["monthly_forecast"]], name="Monthly Revenue", line=dict(color="#16A34A", width=3)))
                fig_be.add_trace(go.Scatter(x=months, y=[p["total_expenses"] for p in base["monthly_forecast"]], name="Total Expenses", line=dict(color="#DC2626", width=3)))
                fig_be.update_layout(title="Break-Even Trajectory (Base)", xaxis_title="Month", yaxis_title="USD", height=300, margin=dict(l=10, r=10, t=35, b=10))
                st.plotly_chart(fig_be, use_container_width=True)
            with c_be2:
                fig_cl = go.Figure(
                    data=[
                        go.Bar(name="CAC", x=["Conservative", "Base", "Optimistic"], y=[cons["cac"], base["cac"], opt["cac"]], marker_color="#DC2626"),
                        go.Bar(name="LTV", x=["Conservative", "Base", "Optimistic"], y=[cons["ltv"], base["ltv"], opt["ltv"]], marker_color="#16A34A"),
                    ]
                )
                fig_cl.update_layout(barmode="group", title="CAC vs. LTV by Scenario", yaxis_title="USD", height=300, margin=dict(l=10, r=10, t=35, b=10))
                st.plotly_chart(fig_cl, use_container_width=True)

        with t_runway:
            fig_run = go.Figure()
            fig_run.add_trace(go.Scatter(x=months, y=[p["ending_cash"] for p in opt["monthly_forecast"]], name="Optimistic Cash", line=dict(color="#16A34A")))
            fig_run.add_trace(go.Scatter(x=months, y=[p["ending_cash"] for p in base["monthly_forecast"]], name="Base Cash", line=dict(color="#2563EB", width=3)))
            fig_run.add_trace(go.Scatter(x=months, y=[p["ending_cash"] for p in cons["monthly_forecast"]], name="Conservative Cash", line=dict(color="#DC2626", dash="dash")))
            fig_run.add_hline(y=0, line_dash="dot", line_color="#111827")
            fig_run.update_layout(title="12-Month Projected Cash Runway", xaxis_title="Month", yaxis_title="Ending Cash (USD)", height=320, margin=dict(l=15, r=15, t=35, b=15))
            st.plotly_chart(fig_run, use_container_width=True)

        with t_scen:
            scen_df = pd.DataFrame(
                [
                    {
                        "Scenario": s["scenario_name"],
                        "ARPU ($)": s["arpu_monthly"],
                        "CAC ($)": s["cac"],
                        "LTV ($)": s["ltv"],
                        "LTV:CAC": s["ltv_cac_ratio"] or "N/A",
                        "Gross Margin %": s["gross_margin_pct"],
                        "Yr-1 Revenue ($)": s["year_1_total_revenue"],
                        "Yr-1 Expenses ($)": s["year_1_total_expenses"],
                        "Month-12 Cash ($)": s["ending_cash_month_12"],
                    }
                    for s in (cons, base, opt)
                ]
            )
            st.dataframe(scen_df, use_container_width=True, hide_index=True)

            fig_sc = go.Figure(
                data=[
                    go.Bar(name="Year-1 Revenue", x=["Conservative", "Base", "Optimistic"], y=[cons["year_1_total_revenue"], base["year_1_total_revenue"], opt["year_1_total_revenue"]], marker_color="#2563EB"),
                    go.Bar(name="Year-1 Expenses", x=["Conservative", "Base", "Optimistic"], y=[cons["year_1_total_expenses"], base["year_1_total_expenses"], opt["year_1_total_expenses"]], marker_color="#D97706"),
                ]
            )
            fig_sc.update_layout(barmode="group", title="Scenario Comparison: Year-1 Revenue vs. Expenses", yaxis_title="USD", height=270, margin=dict(l=15, r=15, t=35, b=15))
            st.plotly_chart(fig_sc, use_container_width=True)

        with t_formulas:
            st.markdown(
                """
                #### Formulas & Scenario Rules
                - **Gross Profit / User** = `ARPU - COGS` | **Gross Margin %** = `(ARPU - COGS) / ARPU`
                - **Contribution Margin / User** = `ARPU - COGS`
                - **LTV** = `Contribution Margin / max(Monthly Churn Rate, 1/36)` *(capped at 36-month lifetime when churn is 0%)*
                - **LTV / CAC Ratio** = `LTV / CAC` | **CAC Payback** = `CAC / Contribution Margin`
                - **Break-Even Customers** = `ceil(Fixed Monthly OpEx / Contribution Margin)`
                - **Optimistic Scenario:** +10% ARPU, -5% COGS, -20% CAC, -25% Churn, +25% New Users
                - **Conservative Scenario:** -10% ARPU, +5% COGS, +30% CAC, +50% Churn, +10% Fixed OpEx, -25% New Users
                """
            )
