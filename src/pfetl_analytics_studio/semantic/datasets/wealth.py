"""Wealth, Overview/Wealth, and FIRE semantic dataset definitions."""

from __future__ import annotations

from pfetl_analytics_studio.semantic.datasets.contracts import DatasetSpec
from pfetl_analytics_studio.semantic.filters import FilterField

WEALTH_DATASETS: tuple[DatasetSpec, ...] = (
    DatasetSpec(
        id="core_monthly_fact",
        physical_table="gold.core_monthly_fact",
        label="Monthly Financial Cockpit",
        domain="Overview / Wealth",
        grain="Month",
        date_field="MONTH_END_DATE",
        default_dimensions=("MONTH_START_DATE", "MONTH_END_DATE"),
        allowed_dimensions=("MONTH_START_DATE", "MONTH_END_DATE", "YEAR_MONTH"),
        allowed_filters=(),
        description="Canonical monthly household cashflow, assets, net worth, and attribution.",
    ),
    DatasetSpec(
        id="wealth_asset_breakdown",
        physical_table="gold.wealth_asset_breakdown",
        label="Monthly Asset & Wealth Breakdown",
        domain="Wealth",
        grain="Month-Asset",
        date_field="MONTH_END_DATE",
        default_dimensions=("MONTH_END_DATE", "ASSET_SUBCATEGORY_ID"),
        allowed_dimensions=(
            "MONTH_START_DATE",
            "MONTH_END_DATE",
            "YEAR_MONTH",
            "ASSET_SUBCATEGORY_ID",
            "ASSET_NAME",
            "ASSET_GROUP",
            "CURRENCY_ID",
            "Is_Liquid",
        ),
        allowed_filters=(
            FilterField.ASSET_ID,
            FilterField.ASSET_GROUP,
            FilterField.IS_LIQUID,
            FilterField.IS_CASH_POOL,
        ),
        description="Asset-level monthly balances, liquidity, drawdown, flows, and runway.",
    ),
    DatasetSpec(
        id="wealth_fire_analytics",
        physical_table="gold.wealth_fire_analytics",
        label="FIRE & Trajectory Analytics",
        domain="FIRE",
        grain="Month",
        date_field="MONTH_END_DATE",
        default_dimensions=("YEAR_MONTH",),
        allowed_dimensions=("MONTH_START_DATE", "MONTH_END_DATE", "YEAR_MONTH"),
        allowed_filters=(),
        description="Financial independence targets, coverage, P50 date, and Monte Carlo success.",
    ),
    DatasetSpec(
        id="silver_fact_opening_balances",
        physical_table="silver.fact_opening_balances",
        label="Opening Account Balances (Silver Context)",
        domain="Wealth",
        grain="Balance",
        date_field="ZTXDATESTR",
        default_dimensions=("ZASSETUID", "ZTXDATESTR"),
        allowed_dimensions=("ZASSETUID", "ZTXDATESTR"),
        allowed_filters=(),
        description="Opening account balances feeding wealth state context.",
    ),
)

__all__ = ["WEALTH_DATASETS"]
