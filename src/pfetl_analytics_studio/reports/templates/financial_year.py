"""Financial Year Review built-in presentation template and block sources.

Owns
----
- `financial_year_review` built-in `ReportDefinition` (default: FYTD / Selected FY).
- Block sources for FY Headline KPIs, Income/Expense Mix chart, Cashflow Statement table,
  and Indicative Tax Position summary table.

Does not own
------------
- Direct DuckDB SQL queries (`analytics/`) or NiceGUI widgets (`pages/reports.py`).
"""

from __future__ import annotations

from typing import Any

from pfetl_analytics_studio.analytics import HouseholdAnalytics, OverviewService, TaxAnalytics
from pfetl_analytics_studio.reports.comparison import (
    comparison_period_context,
    enrich_table_with_comparison,
    kpi_items_from_overview_kpis,
)
from pfetl_analytics_studio.reports.models import (
    ChartBlock,
    KPIGroupBlock,
    NarrativeBlock,
    PageBreakBlock,
    ProvenanceBlock,
    RenderedChartBlock,
    RenderedKPIGroupBlock,
    RenderedTableBlock,
    ReportDefinition,
    TableBlock,
    TitleBlock,
)
from pfetl_analytics_studio.reports.registry_core import (
    RegisteredBlockSource,
    ReportRegistry,
    ReportSourceContext,
    ReportSourceKind,
)
from pfetl_analytics_studio.semantic import FilterSet, PeriodPreset, PeriodRequest
from pfetl_analytics_studio.ui.theme import StudioColor


def _exec_fy_headline_kpis(ctx: ReportSourceContext, block_id: str) -> RenderedKPIGroupBlock:
    """Build FY headline KPIs from `OverviewService.get_snapshot`."""
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    snap = OverviewService.get_snapshot(
        profile=profile,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        compatibility=ctx.app_context.compatibility,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        filters=ctx.report_context.filters,
        cache=ctx.cache,
    )
    items = kpi_items_from_overview_kpis(snap.primary_kpis, snap.currency_id, limit=9)
    return RenderedKPIGroupBlock(
        block_id=block_id,
        source_id="fy.headline_kpis",
        title=ctx.title_override or f"FY Headline Metrics ({snap.period_label})",
        items=tuple(items),
        source_tables=("gold.core_monthly_fact", "gold.cashflow_efficiency_analytics"),
    )


def _exec_fy_income_expense_mix(ctx: ReportSourceContext, block_id: str) -> RenderedChartBlock:
    """Build FY Income & Expense category contribution chart."""
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    snap = OverviewService.get_snapshot(
        profile=profile,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        compatibility=ctx.app_context.compatibility,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        filters=ctx.report_context.filters,
        cache=ctx.cache,
    )
    inc_top = sorted(snap.income_breakup, key=lambda x: x.amount, reverse=True)[:6]
    exp_top = sorted(snap.expense_breakup, key=lambda x: x.amount, reverse=True)[:6]
    figure_dict: dict[str, Any] = {
        "data": [
            {
                "type": "bar",
                "name": "Top Income Categories",
                "x": [p.label for p in inc_top],
                "y": [p.amount for p in inc_top],
                "marker": {"color": StudioColor.SUCCESS},
            },
            {
                "type": "bar",
                "name": "Top Expense Categories",
                "x": [p.label for p in exp_top],
                "y": [p.amount for p in exp_top],
                "marker": {"color": StudioColor.ERROR},
            },
        ],
        "layout": {
            "barmode": "group",
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(13,17,23,0.65)",
            "font": {"color": StudioColor.TEXT},
            "xaxis": {"title": "Category"},
            "yaxis": {"title": "FY Amount (INR)"},
        },
    }
    return RenderedChartBlock(
        block_id=block_id,
        source_id="fy.income_expense_mix_chart",
        title=ctx.title_override or f"FY Top Income & Expense Categories ({snap.period_label})",
        figure_dict=figure_dict,
        source_tables=("gold.cashflow_income_breakdown", "gold.cashflow_expense_breakdown"),
        caption=f"Period: {snap.period_label} · Source: gold.cashflow_income/expense_breakdown",
    )


def _exec_fy_cashflow_statement(ctx: ReportSourceContext, block_id: str) -> RenderedTableBlock:
    """Build FY Operating / Investing / Financing cashflow statement table."""
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    cf = HouseholdAnalytics.cashflow_statement(
        profile=profile,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        compatibility=ctx.app_context.compatibility,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        filters=ctx.report_context.filters,
        cache=ctx.cache,
    )
    rows: list[dict[str, Any]] = [
        {"Activity": "Opening Cash Balance", "Amount": cf.opening_cash},
        {"Activity": "Operating Cashflow (Net)", "Amount": cf.net_operating},
        {"Activity": "Investing Cashflow (Net)", "Amount": cf.net_investing},
        {"Activity": "Financing Cashflow (Net)", "Amount": cf.net_financing},
        {"Activity": "Internal Transfers (Net)", "Amount": cf.net_transfers},
        {"Activity": "Calculated Net Cashflow", "Amount": cf.calculated_net_cashflow},
        {"Activity": "Closing Cash Balance", "Amount": cf.closing_cash},
        {"Activity": "Actual Cash Change", "Amount": cf.actual_cash_change},
        {"Activity": "Unreconciled Difference", "Amount": cf.unreconciled_difference},
    ]
    cols: tuple[str, ...] = ("Activity", "Amount")
    comp_ctx = comparison_period_context(ctx.report_context.period)
    if comp_ctx is not None:
        prior_cf = HouseholdAnalytics.cashflow_statement(
            profile=profile,
            period_context=comp_ctx,
            run_id=ctx.report_context.pfetl_run_id,
            provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
            compatibility=ctx.app_context.compatibility,
            catalog_snapshot=ctx.app_context.catalog_snapshot,
            filters=ctx.report_context.filters,
            cache=ctx.cache,
        )
        prior_by_key = {
            "Opening Cash Balance": {"Amount": prior_cf.opening_cash},
            "Operating Cashflow (Net)": {"Amount": prior_cf.net_operating},
            "Investing Cashflow (Net)": {"Amount": prior_cf.net_investing},
            "Financing Cashflow (Net)": {"Amount": prior_cf.net_financing},
            "Internal Transfers (Net)": {"Amount": prior_cf.net_transfers},
            "Calculated Net Cashflow": {"Amount": prior_cf.calculated_net_cashflow},
            "Closing Cash Balance": {"Amount": prior_cf.closing_cash},
            "Actual Cash Change": {"Amount": prior_cf.actual_cash_change},
            "Unreconciled Difference": {"Amount": prior_cf.unreconciled_difference},
        }
        cols, rows = enrich_table_with_comparison(
            cols,
            rows,
            prior_by_key,
            key_col="Activity",
            value_col="Amount",
            comparison_label=comp_ctx.label,
        )
    return RenderedTableBlock(
        block_id=block_id,
        source_id="fy.cashflow_statement_table",
        title=ctx.title_override or "FY Cashflow Statement & Reconciliation",
        columns=cols,
        rows=tuple(rows[: ctx.max_rows]),
        total_rows=len(rows),
        truncated=len(rows) > ctx.max_rows,
        source_tables=("gold.cashflow_activity_summary",),
    )


def _exec_fy_tax_position(ctx: ReportSourceContext, block_id: str) -> RenderedTableBlock:
    """Build Indicative FY Tax Position table from `TaxAnalytics.fy_summary`."""
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    tax = TaxAnalytics.fy_summary(
        profile=profile,
        fy=ctx.report_context.period.financial_year,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    rows: list[dict[str, Any]] = [
        {"Tax Dimension": "Selected FY", "Value": tax.fy or "Latest"},
        {"Tax Dimension": "Total Ledger Income", "Value": tax.total_ledger_income},
        {
            "Tax Dimension": "Realized Investment Gain / Loss",
            "Value": tax.total_investment_gain_loss,
        },
        {"Tax Dimension": "Total Tax Credits", "Value": tax.total_tax_credits},
        {
            "Tax Dimension": "Gross Estimated Investment Tax (Events)",
            "Value": tax.gross_estimated_investment_tax,
        },
        {
            "Tax Dimension": "Annual Exemption Adjustment (Signed)",
            "Value": tax.annual_exemption_adjustment,
        },
        {
            "Tax Dimension": "Modelled Realised Investment Tax (Adjusted)",
            "Value": tax.total_estimated_investment_tax,
        },
        {
            "Tax Dimension": "Estimated Ledger Tax (Indicative)",
            "Value": tax.total_estimated_ledger_tax,
        },
        {
            "Tax Dimension": "Indicative Realised Tax Liability",
            "Value": tax.total_indicative_tax_liability,
        },
        {
            "Tax Dimension": "Total Tax Credits (Signed)",
            "Value": tax.total_tax_credits,
        },
        {
            "Tax Dimension": "Indicative Net Tax Payable",
            "Value": tax.indicative_net_tax_payable,
        },
        {
            "Tax Dimension": (
                f"Portfolio Liquidation Tax If Sold (as of {tax.liquidation_as_of_date.isoformat()})"
                if tax.liquidation_as_of_date is not None
                else "Portfolio Liquidation Tax If Sold (dated snapshot unavailable)"
            ),
            "Value": tax.liquidation_total_tax,
        },
    ]
    return RenderedTableBlock(
        block_id=block_id,
        source_id="fy.tax_position_table",
        title=ctx.title_override
        or "Indicative FY Tax Position (Estimated, Not Statutory Liability)",
        columns=("Tax Dimension", "Value"),
        rows=tuple(rows[: ctx.max_rows]),
        total_rows=len(rows),
        truncated=len(rows) > ctx.max_rows,
        source_tables=("gold.tax_financial_year_summary",),
    )


FINANCIAL_YEAR_REVIEW_DEF = ReportDefinition(
    id="financial_year_review",
    name="Financial Year Review",
    display_order=2,
    description=(
        "FYTD / Selected FY executive deck: income & expense composition, cashflow statement, "
        "net worth attribution, portfolio results, and indicative FY tax summary."
    ),
    default_period=PeriodRequest(preset=PeriodPreset.FYTD),
    default_filters=FilterSet(),
    builtin=True,
    blocks=(
        TitleBlock(
            block_id="fy_title",
            title="Financial Year Review",
            subtitle="PFETL Financial Year Performance, Cashflow & Indicative Tax Deck",
        ),
        ProvenanceBlock(block_id="fy_provenance", show_snapshots=True, show_disclaimer=True),
        NarrativeBlock(
            block_id="fy_scope",
            heading="FY Boundary & Tax Disclaimer",
            body=(
                "FY boundaries use silver.dim_calendar. Tax figures reflect PFETL rules and "
                "estimate completeness metadata (indicative / estimated, not statutory liability)."
            ),
        ),
        KPIGroupBlock(
            block_id="fy_kpis",
            source_id="fy.headline_kpis",
            title="Financial Year at a Glance",
        ),
        PageBreakBlock(block_id="pb_fy_1"),
        ChartBlock(
            block_id="fy_cashflow_trend",
            source_id="monthly.income_expense_cashflow_chart",
            title="FY Monthly Income, Expense & Net Cashflow",
        ),
        PageBreakBlock(block_id="pb_fy_2"),
        ChartBlock(
            block_id="fy_mix_chart",
            source_id="fy.income_expense_mix_chart",
            title="Where FY Income Came From & Spending Went",
        ),
        ChartBlock(
            block_id="fy_nw_trend",
            source_id="overview.net_worth_trend",
            title="How Net Worth Changed During the FY",
        ),
        ChartBlock(
            block_id="fy_alloc_donut",
            source_id="monthly.alloc_donut_chart",
            title="FY Portfolio Asset Class Allocation",
        ),
        ChartBlock(
            block_id="fy_tax_comp_chart",
            source_id="tax_pos.head_breakdown_chart",
            title="FY Tax Breakdown by Income Head",
        ),
        PageBreakBlock(block_id="pb_fy_3"),
        TableBlock(
            block_id="fy_cashflow_tbl",
            source_id="fy.cashflow_statement_table",
            title="FY Cashflow Statement & Reconciliation",
            max_rows=20,
        ),
        PageBreakBlock(block_id="pb_fy_4"),
        TableBlock(
            block_id="fy_tax_tbl",
            source_id="fy.tax_position_table",
            title="Indicative FY Tax Position",
            max_rows=20,
        ),
    ),
)


def register_financial_year_sources(registry: ReportRegistry) -> None:
    """Register Financial Year Review sources and template."""
    registry.register_source(
        RegisteredBlockSource(
            source_id="fy.headline_kpis",
            kind=ReportSourceKind.KPI_GROUP,
            title="FY Headline Metrics",
            source_tables=("gold.core_monthly_fact", "gold.cashflow_efficiency_analytics"),
            executor=_exec_fy_headline_kpis,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="fy.income_expense_mix_chart",
            kind=ReportSourceKind.CHART,
            title="FY Income & Expense Category Mix",
            source_tables=("gold.cashflow_income_breakdown", "gold.cashflow_expense_breakdown"),
            executor=_exec_fy_income_expense_mix,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="fy.cashflow_statement_table",
            kind=ReportSourceKind.TABLE,
            title="FY Cashflow Statement",
            source_tables=("gold.cashflow_activity_summary",),
            executor=_exec_fy_cashflow_statement,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="fy.tax_position_table",
            kind=ReportSourceKind.TABLE,
            title="Indicative FY Tax Position",
            source_tables=("gold.tax_financial_year_summary",),
            executor=_exec_fy_tax_position,
        )
    )
    registry.register_definition(FINANCIAL_YEAR_REVIEW_DEF)
