# pyright: reportPrivateUsage=false
"""Focused unit tests for deterministic Phase 1 narrative summary helpers."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

from pfetl_analytics_studio.analytics.household_models import (
    BudgetMonthlyPoint,
    HouseholdBudgetSnapshot,
    HouseholdExpenseSnapshot,
    HouseholdIncomeSnapshot,
    IncomeCategoryRow,
)
from pfetl_analytics_studio.analytics.overview_models import (
    AttributionBridgeSummary,
    OverviewKPI,
    OverviewSnapshot,
)
from pfetl_analytics_studio.analytics.wealth_models import (
    NetWorthAttributionSnapshot,
    WealthSummarySnapshot,
)
from pfetl_analytics_studio.pages.fire import (  # pyright: ignore[reportPrivateUsage]
    _build_fire_summary,
)
from pfetl_analytics_studio.pages.household import (  # pyright: ignore[reportPrivateUsage]
    _build_budget_summary,
    _build_expense_summary,
    _build_income_summary,
)
from pfetl_analytics_studio.pages.investments import (  # pyright: ignore[reportPrivateUsage]
    _build_portfolio_summary,
)
from pfetl_analytics_studio.pages.operations import (  # pyright: ignore[reportPrivateUsage]
    _build_ops_summary,
)
from pfetl_analytics_studio.pages.overview import (  # pyright: ignore[reportPrivateUsage]
    _build_position_summary,
)
from pfetl_analytics_studio.pages.tax import (  # pyright: ignore[reportPrivateUsage]
    _build_tax_breakdown_summary,
)
from pfetl_analytics_studio.pages.wealth import (  # pyright: ignore[reportPrivateUsage]
    _build_wealth_summary,
)
from pfetl_analytics_studio.semantic import MetricFormat


def _kpi(
    kpi_id: str,
    value: float | None = 100.0,
    delta_value: float | None = None,
    available: bool = True,
) -> OverviewKPI:
    return OverviewKPI(
        kpi_id=kpi_id,
        label=kpi_id,
        value=value,
        format=MetricFormat.PERCENT,
        available=available,
        delta_value=delta_value,
        source_table="gold.test",
        drill_route="/overview",
    )


def test_overview_position_summary_positive_and_negative_and_empty() -> None:
    """Overview summary reflects bridge direction, FI delta, and empty state cleanly."""
    pos_snap = OverviewSnapshot(
        state="ready",
        primary_kpis=(_kpi("fi_coverage", value=0.42, delta_value=0.03),),
        attribution_bridge=AttributionBridgeSummary(
            opening_net_worth=100.0,
            net_savings_flow=20.0,
            market_return_flow=10.0,
            attribution_residual=0.0,
            closing_net_worth=130.0,
        ),
    )
    pos_text = _build_position_summary(pos_snap)
    assert pos_text is not None
    assert "grew" in pos_text
    assert "+30.0%" in pos_text
    assert "cash flow" in pos_text
    assert "market" in pos_text
    assert "FI coverage" in pos_text
    assert "+3.0 pp" in pos_text

    neg_snap = OverviewSnapshot(
        state="ready",
        primary_kpis=(_kpi("fi_coverage", value=0.38, delta_value=-0.02),),
        attribution_bridge=AttributionBridgeSummary(
            opening_net_worth=100.0,
            net_savings_flow=-5.0,
            market_return_flow=-15.0,
            attribution_residual=0.0,
            closing_net_worth=80.0,
        ),
    )
    neg_text = _build_position_summary(neg_snap)
    assert neg_text is not None
    assert "fell" in neg_text
    assert "-20.0%" in neg_text
    assert "cash flow" in neg_text
    assert "market" in neg_text
    assert "FI coverage" in neg_text
    assert "-2.0 pp" in neg_text

    # Absent comparison & no bridge -> None (no misleading sentence)
    empty_snap = OverviewSnapshot(state="ready")
    assert _build_position_summary(empty_snap) is None

    # Partially missing (bridge present, FI delta absent)
    partial_snap = OverviewSnapshot(
        state="ready",
        primary_kpis=(_kpi("fi_coverage", value=0.40, delta_value=None),),
        attribution_bridge=AttributionBridgeSummary(
            opening_net_worth=100.0,
            net_savings_flow=0.0,
            market_return_flow=0.0,
            attribution_residual=0.0,
            closing_net_worth=100.0,
        ),
    )
    partial_text = _build_position_summary(partial_snap)
    assert partial_text is not None
    assert "held flat" in partial_text
    assert "pp" not in partial_text


def test_household_income_expense_budget_summaries() -> None:
    """Household narrative helpers handle ready, partial, and empty snapshots."""
    empty_inc = HouseholdIncomeSnapshot(state="ready")
    assert _build_income_summary(empty_inc) is None

    inc_snap = HouseholdIncomeSnapshot(
        state="ready",
        net_income_total=150_000.0,
        salary_deductions=20_000.0,
        category_rows=(
            IncomeCategoryRow(
                category_id="cat_salary",
                category_name="Salary",
                category_group="Active",
                is_active=True,
                amount=150_000.0,
                share_pct=1.0,
            ),
        ),
    )
    inc_text = _build_income_summary(inc_snap)
    assert inc_text is not None
    assert "Net income" in inc_text
    assert "Salary" in inc_text

    assert _build_expense_summary(HouseholdExpenseSnapshot(state="ready")) is None
    exp_text = _build_expense_summary(
        HouseholdExpenseSnapshot(state="ready", total_spend=100_000.0, core_spend=60_000.0)
    )
    assert exp_text is not None
    assert "60.0%" in exp_text

    assert _build_budget_summary(HouseholdBudgetSnapshot(state="ready")) is None
    bud_snap = HouseholdBudgetSnapshot(
        state="ready",
        monthly_series=(BudgetMonthlyPoint(month_end=date(2026, 3, 31), year_month="2026-03"),),
        total_budget_income=100_000.0,
        total_actual_income=110_000.0,
        total_budget_core=50_000.0,
        total_actual_core=55_000.0,
    )
    bud_text = _build_budget_summary(bud_snap)
    assert bud_text is not None
    assert "Income" in bud_text
    assert "Core" in bud_text


def test_wealth_portfolio_tax_fire_ops_summaries() -> None:
    """Remaining workspace helpers handle populated and empty states cleanly."""
    assert _build_wealth_summary(WealthSummarySnapshot(state="ready")) is None
    wealth_text = _build_wealth_summary(
        WealthSummarySnapshot(
            state="ready",
            attribution=NetWorthAttributionSnapshot(
                state="ready",
                asset_market_delta=250_000.0,
                net_savings_flow=100_000.0,
                market_return_flow=150_000.0,
            ),
        )
    )
    assert wealth_text is not None
    assert "grew" in wealth_text
    assert "savings" in wealth_text
    assert "market" in wealth_text

    port_empty = SimpleNamespace(kpis=(), holdings=(), currency_id="INR_INR")
    assert _build_portfolio_summary(port_empty) is None  # type: ignore[arg-type]
    port_ready = SimpleNamespace(
        currency_id="INR_INR",
        kpis=(
            _kpi("inv_current_value", value=1_500_000.0),
            _kpi("inv_invested_value", value=1_000_000.0),
            _kpi("inv_unrealized_pl", value=500_000.0),
            _kpi("inv_xirr", value=0.142),
            _kpi("inv_after_tax_xirr", value=0.121),
        ),
        holdings=(
            SimpleNamespace(
                instrument_name="NIFTY 50 Index",
                isin="INF0001",
                close_value=900_000.0,
                portfolio_weight=0.60,
            ),
        ),
    )
    port_text = _build_portfolio_summary(port_ready)  # type: ignore[arg-type]
    assert port_text is not None
    assert "Value" in port_text
    assert "unrealized P&L" in port_text
    assert "XIRR" in port_text
    assert "NIFTY 50 Index" in port_text

    assert _build_tax_breakdown_summary(0.0, 0.0, None, 0, "INR_INR") is None
    tax_text = _build_tax_breakdown_summary(100_000.0, 15_000.0, 0.15, 2, "INR_INR")
    assert tax_text is not None
    assert "2 estimates missing" in tax_text

    fire_empty = SimpleNamespace(latest=None, currency_id="INR_INR")
    assert _build_fire_summary(fire_empty) is None  # type: ignore[arg-type]
    fire_ready = SimpleNamespace(
        currency_id="INR_INR",
        latest=SimpleNamespace(
            current_fi_coverage_pct=0.55,
            fi_gap=500_000.0,
            target_fi_today=1_000_000.0,
            probability_of_success_pct=0.88,
        ),
    )
    fire_text = _build_fire_summary(fire_ready)  # type: ignore[arg-type]
    assert fire_text is not None
    assert "FI coverage" in fire_text
    assert "gap" in fire_text

    assert _build_ops_summary(()) is None
    ops_runs = [
        SimpleNamespace(status="SUCCESS", duration_seconds=12.4),
        SimpleNamespace(status="FAILED", duration_seconds=8.0),
    ]
    ops_text = _build_ops_summary(ops_runs)  # type: ignore[arg-type]
    assert ops_text is not None
    assert "1/2 runs succeeded (50%)" in ops_text
    assert "1 failed" in ops_text
    assert "12.4s" in ops_text
