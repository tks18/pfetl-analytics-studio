"""Wealth foundational and Guided Explorer enrichment metrics."""

from __future__ import annotations

from pfetl_analytics_studio.semantic.metrics.contracts import (
    MetricAggregation,
    MetricFormat,
    MetricSpec,
    make_metric,
)

_WEALTH_ASSET_DIMS = ("MONTH_START_DATE", "MONTH_END_DATE", "ASSET_SUBCATEGORY_ID")

WEALTH_FOUNDATIONAL_METRICS: tuple[MetricSpec, ...] = (
    make_metric(
        "asset_closing_balance_market",
        "Asset Market Balance",
        "wealth_asset_breakdown",
        '"Closing_Balance_Market"',
        MetricAggregation.LATEST,
        MetricFormat.CURRENCY,
        "base_currency",
        ("MONTH_START_DATE", "MONTH_END_DATE", "ASSET_SUBCATEGORY_ID"),
        False,
        "Point-in-time market balance per asset subcategory at month end.",
    ),
)

WEALTH_ENRICHMENT_METRICS: tuple[MetricSpec, ...] = (
    make_metric(
        "asset_closing_balance_book",
        "Closing Balance (Book)",
        "wealth_asset_breakdown",
        '"Closing_Balance"',
        MetricAggregation.LATEST,
        MetricFormat.CURRENCY,
        "base_currency",
        _WEALTH_ASSET_DIMS,
        False,
        "Point-in-time asset book balance (non-additive across months).",
    ),
    make_metric(
        "asset_liquid_market",
        "Liquid Assets (Market)",
        "wealth_asset_breakdown",
        '"Liquid_Assets_Market"',
        MetricAggregation.LATEST,
        MetricFormat.CURRENCY,
        "base_currency",
        _WEALTH_ASSET_DIMS,
        False,
        "Point-in-time liquid asset market balance (non-additive across months).",
    ),
    make_metric(
        "asset_income_inflow",
        "Asset Income Inflow",
        "wealth_asset_breakdown",
        '"Income_Inflow"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        _WEALTH_ASSET_DIMS,
        True,
        "Monthly income inflow credited to the asset.",
    ),
    make_metric(
        "asset_expense_outflow",
        "Asset Expense Outflow",
        "wealth_asset_breakdown",
        '"Expense_Outflow"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        _WEALTH_ASSET_DIMS,
        True,
        "Monthly expense outflow debited from the asset.",
    ),
    make_metric(
        "asset_net_cashflow_month",
        "Asset Net Cashflow",
        "wealth_asset_breakdown",
        '"Net_Cashflow_Month"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        _WEALTH_ASSET_DIMS,
        True,
        "Monthly net cashflow for the asset.",
    ),
    make_metric(
        "asset_organic_growth",
        "Asset Organic Growth",
        "wealth_asset_breakdown",
        '"Organic_Growth_Value"',
        MetricAggregation.SUM,
        MetricFormat.CURRENCY,
        "base_currency",
        _WEALTH_ASSET_DIMS,
        True,
        "Monthly organic balance growth excluding transfers.",
    ),
    make_metric(
        "silver_opening_balance_amount",
        "Opening Balance Amount",
        "silver_fact_opening_balances",
        '"ZAMOUNTACCOUNT"',
        MetricAggregation.LATEST,
        MetricFormat.CURRENCY,
        "account_currency",
        ("ZASSETUID", "ZTXDATESTR"),
        False,
        "Account opening balance in account currency (non-additive across currencies).",
    ),
)

__all__ = ["WEALTH_FOUNDATIONAL_METRICS", "WEALTH_ENRICHMENT_METRICS"]
