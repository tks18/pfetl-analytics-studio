"""Application-level navigation metadata and route filter scopes."""

from __future__ import annotations

from dataclasses import dataclass

from pfetl_analytics_studio.semantic import FilterField


@dataclass(frozen=True)
class NavRoute:
    """Fixed left-navigation route metadata descriptor."""

    route_id: str
    path: str
    label: str
    icon: str
    description: str
    requires_warehouse: bool = True


@dataclass(frozen=True)
class RouteFilterScope:
    """Toolbar filterability and scope caption metadata for a route."""

    filters_enabled: bool
    allowed_fields: tuple[FilterField, ...]
    scope_caption: str


NAV_ROUTES: tuple[NavRoute, ...] = (
    NavRoute(
        route_id="overview",
        path="/overview",
        label="Overview",
        icon="dashboard",
        description="Monthly financial cockpit, attribution bridge, and data-health strip",
    ),
    NavRoute(
        route_id="household",
        path="/household",
        label="Household",
        icon="account_balance_wallet",
        description="Income resilience, core/non-core expenses, budget variance, and cashflow",
    ),
    NavRoute(
        route_id="wealth",
        path="/wealth",
        label="Wealth",
        icon="savings",
        description="Net worth balance sheet, liquidity runway, drawdown, and attribution",
    ),
    NavRoute(
        route_id="investments",
        path="/investments",
        label="Investments",
        icon="trending_up",
        description="Allocation, XIRR performance, benchmarks, FX, lots, and reconciliation",
    ),
    NavRoute(
        route_id="tax",
        path="/tax",
        label="Tax",
        icon="receipt_long",
        description="Financial-year tax position, reconciliation, and harvesting exposure",
    ),
    NavRoute(
        route_id="fire",
        path="/fire",
        label="FIRE",
        icon="local_fire_department",
        description="Financial independence targets, runway trajectories, and simulations",
    ),
    NavRoute(
        route_id="operations",
        path="/operations",
        label="Operations",
        icon="engineering",
        description="PFETL runs, sync health, artifacts, providers, and forensic JSONL logs",
        requires_warehouse=False,
    ),
    NavRoute(
        route_id="explorer",
        path="/explorer",
        label="Explorer",
        icon="explore",
        description="82-surface data catalog, guided safe analytics, and read-only SQL",
    ),
    NavRoute(
        route_id="reports",
        path="/reports",
        label="Reports",
        icon="description",
        description="Prebuilt and custom multi-format PDF, XLSX, CSV, and chart reports",
    ),
)

ROUTES_BY_ID: dict[str, NavRoute] = {r.route_id: r for r in NAV_ROUTES}

ROUTE_FILTER_SCOPE: dict[str, RouteFilterScope] = {
    "overview": RouteFilterScope(
        filters_enabled=True,
        allowed_fields=(
            FilterField.FY,
            FilterField.INCOME_GROUP,
            FilterField.EXPENSE_GROUP,
            FilterField.INSTRUMENT_CLASS,
            FilterField.CURRENCY_ID,
        ),
        scope_caption="Scope: Global Period + Income/Expense/Investment breakups",
    ),
    "household": RouteFilterScope(
        filters_enabled=True,
        allowed_fields=(
            FilterField.FY,
            FilterField.INCOME_GROUP,
            FilterField.INCOME_CATEGORY,
            FilterField.EXPENSE_GROUP,
            FilterField.EXPENSE_CATEGORY,
            FilterField.IS_CORE_EXPENSE,
            FilterField.IS_ACTIVE_INCOME,
            FilterField.IS_PASSIVE_INCOME,
            FilterField.ASSET_ID,
            FilterField.CURRENCY_ID,
        ),
        scope_caption="Scope: Global Period + Income, Expense, Budget & Silver Transactions",
    ),
    "wealth": RouteFilterScope(
        filters_enabled=True,
        allowed_fields=(
            FilterField.FY,
            FilterField.ASSET_GROUP,
            FilterField.ASSET_ID,
            FilterField.CURRENCY_ID,
        ),
        scope_caption="Scope: Global Period + Asset Group, Account & Currency",
    ),
    "investments": RouteFilterScope(
        filters_enabled=True,
        allowed_fields=(
            FilterField.FY,
            FilterField.INSTRUMENT_CLASS,
            FilterField.SECTOR,
            FilterField.CURRENCY_ID,
            FilterField.ISIN,
        ),
        scope_caption="Scope: Global Period + Class, Sector, Currency & ISIN",
    ),
    "tax": RouteFilterScope(
        filters_enabled=True,
        allowed_fields=(
            FilterField.FY,
            FilterField.INCOME_HEAD,
            FilterField.TAX_STATUS,
            FilterField.ISIN,
        ),
        scope_caption="Scope: Financial Year (FY) + Income Head, Tax Status & ISIN",
    ),
    "fire": RouteFilterScope(
        filters_enabled=True,
        allowed_fields=(FilterField.FY,),
        scope_caption="Scope: Global Period + Financial Year (FY)",
    ),
    "operations": RouteFilterScope(
        filters_enabled=False,
        allowed_fields=(),
        scope_caption="Scope: Run-Date Windows (Operations uses historical run selector above)",
    ),
    "explorer": RouteFilterScope(
        filters_enabled=True,
        allowed_fields=(
            FilterField.FY,
            FilterField.INCOME_GROUP,
            FilterField.EXPENSE_GROUP,
            FilterField.INSTRUMENT_CLASS,
            FilterField.SECTOR,
            FilterField.CURRENCY_ID,
            FilterField.ISIN,
        ),
        scope_caption="Scope: Guided Analytics respects Global Period & compatible domain filters",
    ),
    "reports": RouteFilterScope(
        filters_enabled=True,
        allowed_fields=(
            FilterField.FY,
            FilterField.ASSET_GROUP,
            FilterField.INCOME_CATEGORY,
            FilterField.EXPENSE_CATEGORY,
            FilterField.INSTRUMENT_CLASS,
            FilterField.CURRENCY_ID,
        ),
        scope_caption=(
            "Scope: Select 'Use Global Period & Filters' in Reports to apply global period & filters"
        ),
    ),
}

__all__ = [
    "NAV_ROUTES",
    "ROUTES_BY_ID",
    "ROUTE_FILTER_SCOPE",
    "NavRoute",
    "RouteFilterScope",
]
