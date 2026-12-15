"""Report source and template registry with stable-ID uniqueness checks.

Owns
----
- `ReportRegistry` registering analytical block sources and built-in `ReportDefinition` templates.
- Built-in demonstration definition (`builtin.executive_snapshot`) backed by `OverviewService`.

Does not own
------------
- NiceGUI widgets, PFETL SQLite/DuckDB connections, or PDF/XLSX serialization.
"""

from __future__ import annotations

from typing import Any

from pfetl_analytics_studio.analytics import OverviewService
from pfetl_analytics_studio.analytics.overview_models import (
    CashflowPoint,
    NetWorthPoint,
    OverviewSnapshot,
)
from pfetl_analytics_studio.reports.comparison import kpi_items_from_overview_kpis
from pfetl_analytics_studio.reports.models import (
    RenderedChartBlock,
    RenderedKPIGroupBlock,
    RenderedTableBlock,
)
from pfetl_analytics_studio.reports.registry_core import (
    BlockSourceExecutor,
    DuplicateReportRegistrationError,
    RegisteredBlockSource,
    ReportRegistry,
    ReportSourceContext,
    ReportSourceKind,
)
from pfetl_analytics_studio.reports.templates import (
    register_cashflow_expense_income_templates,
    register_investment_reports_templates,
    register_monthly_fy_wealth_templates,
    register_operations_forensic_evidence_templates,
    register_tax_fire_templates,
)
from pfetl_analytics_studio.ui.theme import StudioColor

__all__ = [
    "DEFAULT_REPORT_REGISTRY",
    "BlockSourceExecutor",
    "DuplicateReportRegistrationError",
    "RegisteredBlockSource",
    "ReportRegistry",
    "ReportSourceContext",
    "ReportSourceKind",
    "build_default_report_registry",
]


def _load_overview_snapshot(ctx: ReportSourceContext) -> OverviewSnapshot:
    """Load `OverviewSnapshot` pinned to the active `ReportContext` run & period."""
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected for report execution.")
    return OverviewService.get_snapshot(
        profile=profile,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        compatibility=ctx.app_context.compatibility,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        filters=ctx.report_context.filters,
        cache=ctx.cache,
    )


def _execute_overview_kpis(ctx: ReportSourceContext, block_id: str) -> RenderedKPIGroupBlock:
    """Build exporter-neutral KPI items from `OverviewService.get_snapshot`."""
    snapshot = _load_overview_snapshot(ctx)
    items = kpi_items_from_overview_kpis(snapshot.primary_kpis, snapshot.currency_id, limit=9)
    return RenderedKPIGroupBlock(
        block_id=block_id,
        source_id="overview.kpis",
        title=ctx.title_override or f"Executive KPI Snapshot ({snapshot.period_label})",
        items=tuple(items),
        source_tables=(
            "gold.core_monthly_fact",
            "gold.cashflow_efficiency_analytics",
            "gold.investment_by_portfolio",
            "gold.wealth_fire_analytics",
        ),
    )


def _execute_overview_net_worth_chart(
    ctx: ReportSourceContext, block_id: str
) -> RenderedChartBlock:
    """Build an exporter-neutral Plotly figure dict for Net Worth & Savings Flow."""
    snapshot = _load_overview_snapshot(ctx)
    dates = [pt.month_end.isoformat() for pt in snapshot.net_worth_series]
    nw_values = [pt.net_worth_market for pt in snapshot.net_worth_series]
    savings_values = [pt.net_savings_flow or 0.0 for pt in snapshot.net_worth_series]

    figure_dict: dict[str, Any] = {
        "data": [
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Market Net Worth",
                "x": dates,
                "y": nw_values,
                "line": {"color": StudioColor.ACCENT, "width": 2.5},
            },
            {
                "type": "bar",
                "name": "Net Savings Flow",
                "x": dates,
                "y": savings_values,
                "yaxis": "y2",
                "marker": {"color": StudioColor.SUCCESS, "opacity": 0.45},
            },
        ],
        "layout": {
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(13,17,23,0.65)",
            "font": {"color": StudioColor.TEXT},
            "margin": {"l": 56, "r": 56, "t": 32, "b": 40},
            "legend": {"orientation": "h", "y": 1.12, "x": 0},
            "xaxis": {"gridcolor": StudioColor.BORDER, "title": "Month End"},
            "yaxis": {"gridcolor": StudioColor.BORDER, "title": "Net Worth"},
            "yaxis2": {
                "overlaying": "y",
                "side": "right",
                "showgrid": False,
                "title": "Net Savings Flow",
            },
        },
    }
    return RenderedChartBlock(
        block_id=block_id,
        source_id="overview.net_worth_trend",
        title=ctx.title_override
        or f"Market Net Worth & Savings Flow ({snapshot.chart_window_label})",
        figure_dict=figure_dict,
        source_tables=("gold.core_monthly_fact",),
        caption=f"Window: {snapshot.chart_window_label} · Source: gold.core_monthly_fact",
    )


def _execute_overview_monthly_table(ctx: ReportSourceContext, block_id: str) -> RenderedTableBlock:
    """Build an exporter-neutral monthly summary table from `OverviewSnapshot`."""
    snapshot = _load_overview_snapshot(ctx)
    nw_by_date: dict[str, NetWorthPoint] = {
        pt.month_end.isoformat(): pt for pt in snapshot.net_worth_series
    }
    cf_by_date: dict[str, CashflowPoint] = {
        pt.month_end.isoformat(): pt for pt in snapshot.cashflow_series
    }
    all_dates = sorted(set(nw_by_date.keys()) | set(cf_by_date.keys()), reverse=True)
    total_rows = len(all_dates)
    sliced_dates = all_dates[: ctx.max_rows]

    rows: list[dict[str, Any]] = []
    for dt in sliced_dates:
        nw = nw_by_date.get(dt)
        cf = cf_by_date.get(dt)
        rows.append(
            {
                "Month End": dt,
                "Market Net Worth": nw.net_worth_market if nw is not None else None,
                "Net Savings Flow": nw.net_savings_flow if nw is not None else None,
                "Market Return Flow": nw.market_return_flow if nw is not None else None,
                "Income": cf.income if cf is not None else None,
                "Expense": cf.expense if cf is not None else None,
                "Net Cashflow": cf.net_cashflow if cf is not None else None,
            }
        )

    columns = (
        "Month End",
        "Market Net Worth",
        "Net Savings Flow",
        "Market Return Flow",
        "Income",
        "Expense",
        "Net Cashflow",
    )
    return RenderedTableBlock(
        block_id=block_id,
        source_id="overview.monthly_summary_table",
        title=ctx.title_override or "Monthly Net Worth & Cashflow Summary",
        columns=columns,
        rows=tuple(rows),
        total_rows=total_rows,
        truncated=total_rows > len(rows),
        source_tables=("gold.core_monthly_fact",),
    )


def build_default_report_registry() -> ReportRegistry:
    """Create the default `ReportRegistry` with all analytical block sources & built-in templates."""
    registry = ReportRegistry()
    registry.register_source(
        RegisteredBlockSource(
            source_id="overview.kpis",
            kind=ReportSourceKind.KPI_GROUP,
            title="Executive KPI Snapshot",
            description="Headline Net Worth, Cashflow, Portfolio, and FIRE KPIs from OverviewService.",
            source_tables=(
                "gold.core_monthly_fact",
                "gold.cashflow_efficiency_analytics",
                "gold.investment_by_portfolio",
                "gold.wealth_fire_analytics",
            ),
            executor=_execute_overview_kpis,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="overview.net_worth_trend",
            kind=ReportSourceKind.CHART,
            title="Market Net Worth & Savings Flow",
            description="Dual-axis monthly Market Net Worth and Net Savings Flow trajectory.",
            source_tables=("gold.core_monthly_fact",),
            executor=_execute_overview_net_worth_chart,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="overview.monthly_summary_table",
            kind=ReportSourceKind.TABLE,
            title="Monthly Net Worth & Cashflow Table",
            description="Chronological monthly balances, savings flow, market return, and cashflow.",
            source_tables=("gold.core_monthly_fact",),
            executor=_execute_overview_monthly_table,
        )
    )

    register_monthly_fy_wealth_templates(registry)
    register_cashflow_expense_income_templates(registry)
    register_investment_reports_templates(registry)
    register_tax_fire_templates(registry)
    register_operations_forensic_evidence_templates(registry)
    return registry


DEFAULT_REPORT_REGISTRY = build_default_report_registry()
