"""Overview cockpit snapshot and chart series DTOs."""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.analytics.shared import (
    OverviewKPI,
    OverviewRunHealth,
)


class NetWorthPoint(BaseModel):
    """Monthly net worth balance and attribution decomposition point."""

    model_config = ConfigDict(frozen=True)

    month_end: date
    net_worth_market: float
    net_worth_book: float | None = None
    net_savings_flow: float | None = None
    market_return_flow: float | None = None
    attribution_residual: float | None = None


class CashflowPoint(BaseModel):
    """Monthly household income, expense, deployment, and net cashflow point."""

    model_config = ConfigDict(frozen=True)

    month_end: date
    income: float
    expense: float
    core_expense: float | None = None
    net_cashflow: float
    savings_rate: float | None = None
    investment_rate: float | None = None
    deployed: float | None = None
    redeemed: float | None = None
    net_investment_flow: float | None = None


class PortfolioPoint(BaseModel):
    """Portfolio valuation and return comparison point anchored on `Closing_Date`."""

    model_config = ConfigDict(frozen=True)

    closing_date: date
    current_value: float
    invested_value: float | None = None
    xirr: float | None = None
    bm_xirr: float | None = None
    active_return: float | None = None


class FirePoint(BaseModel):
    """Monthly Financial Independence progress and simulation trajectory point."""

    model_config = ConfigDict(frozen=True)

    month_end: date
    fi_coverage: float | None = None
    success_probability: float | None = None
    target_fi_today: float | None = None
    projected_fi_date: date | None = None


class CategoryBreakupPoint(BaseModel):
    """Ranked income or expense group/category total for the selected period."""

    model_config = ConfigDict(frozen=True)

    label: str
    group: str
    amount: float
    bucket: str


class AssetClassPoint(BaseModel):
    """Instrument class valuation, weight, XIRR, and benchmark alpha summary."""

    model_config = ConfigDict(frozen=True)

    instrument_class: str
    closing_date: date
    current_value: float
    invested_value: float | None = None
    unrealized_pl: float | None = None
    weight: float | None = None
    xirr: float | None = None
    bm_xirr: float | None = None
    active_return: float | None = None


class WealthAssetSplitPoint(BaseModel):
    """Net worth split by asset group from `gold.wealth_asset_breakdown`."""

    model_config = ConfigDict(frozen=True)

    asset_group: str
    market_value: float
    book_value: float
    unrealized_pl: float | None = None
    cumulative_savings: float | None = None
    all_time_high: float | None = None
    weight: float | None = None


class AttributionBridgeSummary(BaseModel):
    """Period-level opening-to-closing market net worth attribution bridge."""

    model_config = ConfigDict(frozen=True)

    opening_net_worth: float
    net_savings_flow: float
    market_return_flow: float
    attribution_residual: float
    closing_net_worth: float
    closing_book_worth: float | None = None
    unrealized_cushion: float | None = None


class OverviewSnapshot(BaseModel):
    """Complete immutable cockpit snapshot consumed by the Overview page renderer."""

    model_config = ConfigDict(frozen=True)

    state: Literal["ready", "no_run", "locked", "empty"]
    currency_id: str = "INR_INR"
    as_of_date: date | None = None
    period_label: str = ""
    chart_window_label: str = ""
    comp_label: str = ""
    primary_kpis: tuple[OverviewKPI, ...] = ()
    secondary_kpis: tuple[OverviewKPI, ...] = ()
    net_worth_series: tuple[NetWorthPoint, ...] = ()
    comp_net_worth_series: tuple[NetWorthPoint, ...] = ()
    cashflow_series: tuple[CashflowPoint, ...] = ()
    comp_cashflow_series: tuple[CashflowPoint, ...] = ()
    portfolio_series: tuple[PortfolioPoint, ...] = ()
    fire_series: tuple[FirePoint, ...] = ()
    income_breakup: tuple[CategoryBreakupPoint, ...] = ()
    expense_breakup: tuple[CategoryBreakupPoint, ...] = ()
    asset_class_mix: tuple[AssetClassPoint, ...] = ()
    wealth_split: tuple[WealthAssetSplitPoint, ...] = ()
    comp_wealth_split: tuple[WealthAssetSplitPoint, ...] = ()
    attribution_bridge: AttributionBridgeSummary | None = None
    run_health: OverviewRunHealth = OverviewRunHealth()
    diagnostics: tuple[str, ...] = ()
