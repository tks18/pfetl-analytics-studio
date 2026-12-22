"""Tax Position Review built-in presentation template and block sources.

Owns
----
- `tax_position_review` built-in `ReportDefinition` (default: FYTD).
- Block sources backed by `TaxAnalytics.fy_summary`, `income_breakdown`, `reconciliation`.

Does not own
------------
- Direct DuckDB SQL queries (`analytics/`) or NiceGUI widgets (`pages/reports.py`).
"""

from __future__ import annotations

from typing import Any

from pfetl_analytics_studio.analytics import TaxAnalytics
from pfetl_analytics_studio.reports.comparison import (
    comparison_period_context,
    format_delta_kpi_fields,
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
    ReportKpiItem,
    TableBlock,
    TitleBlock,
)
from pfetl_analytics_studio.reports.registry_core import (
    RegisteredBlockSource,
    ReportRegistry,
    ReportSourceContext,
    ReportSourceKind,
)
from pfetl_analytics_studio.semantic import FilterSet, MetricFormat, PeriodPreset, PeriodRequest
from pfetl_analytics_studio.ui import (
    build_tax_completeness_figure,
    build_tax_composition_donut_figure,
    build_tax_fy_trend_figure,
    build_tax_recon_bridge_figure,
)
from pfetl_analytics_studio.ui.formatting import format_currency
from pfetl_analytics_studio.ui.theme import StudioColor


def _exec_tax_pos_kpis(ctx: ReportSourceContext, block_id: str) -> RenderedKPIGroupBlock:
    """Build FY Tax Position & Completeness KPIs."""
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    snap = TaxAnalytics.fy_summary(
        profile=profile,
        fy=ctx.report_context.period.financial_year,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    cid = snap.currency_id
    comp_ctx = comparison_period_context(ctx.report_context.period)
    prior_inc: float | None = None
    prior_gain: float | None = None
    prior_lbl = comp_ctx.label if comp_ctx else "Prior"
    if comp_ctx is not None and comp_ctx.end_date is not None:
        comp_fy = (
            f"FY{comp_ctx.end_date.year}-{str(comp_ctx.end_date.year + 1)[-2:]}"
            if comp_ctx.end_date.month >= 4
            else f"FY{comp_ctx.end_date.year - 1}-{str(comp_ctx.end_date.year)[-2:]}"
        )
        prior_snap = TaxAnalytics.fy_summary(
            profile=profile,
            fy=comp_fy,
            run_id=ctx.report_context.pfetl_run_id,
            provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
            catalog_snapshot=ctx.app_context.catalog_snapshot,
            cache=ctx.cache,
        )
        prior_inc = prior_snap.total_ledger_income
        prior_gain = prior_snap.total_investment_gain_loss
    inc_d, inc_tone, inc_br = format_delta_kpi_fields(
        snap.total_ledger_income,
        prior_inc,
        MetricFormat.CURRENCY,
        currency_id=cid,
        comparison_label=prior_lbl,
    )
    gain_d, gain_tone, gain_br = format_delta_kpi_fields(
        snap.total_investment_gain_loss,
        prior_gain,
        MetricFormat.CURRENCY,
        currency_id=cid,
        comparison_label=prior_lbl,
    )
    items = (
        ReportKpiItem(
            label="Total Ledger Income",
            value=snap.total_ledger_income,
            formatted_value=format_currency(snap.total_ledger_income, currency_id=cid),
            subtitle=f"{snap.fy or 'Latest'} · Ready: {snap.ready_count}/{snap.total_event_count}",
            source_table="gold.tax_financial_year_summary",
            delta_text=inc_d,
            delta_tone=inc_tone,
            breakups=inc_br,
        ),
        ReportKpiItem(
            label="Investment Gain / Loss",
            value=snap.total_investment_gain_loss,
            formatted_value=format_currency(snap.total_investment_gain_loss, currency_id=cid),
            subtitle=f"Check required: {snap.check_required_count}",
            source_table="gold.tax_financial_year_summary",
            delta_text=gain_d,
            delta_tone=gain_tone,
            breakups=gain_br,
        ),
        ReportKpiItem(
            label="Est. Ledger Tax (Indicative)",
            value=snap.total_estimated_ledger_tax,
            formatted_value=format_currency(snap.total_estimated_ledger_tax, currency_id=cid),
            subtitle=(
                "Complete"
                if snap.ledger_tax_estimate_complete
                else f"Incomplete ({snap.ledger_tax_estimate_missing_count} missing)"
            ),
            source_table="gold.tax_financial_year_summary",
        ),
        ReportKpiItem(
            label="Est. Inv. Tax (Indicative)",
            value=snap.total_estimated_investment_tax,
            formatted_value=(
                format_currency(snap.total_estimated_investment_tax, currency_id=cid)
                if snap.total_estimated_investment_tax is not None
                else "N/A"
            ),
            subtitle=(
                "Complete"
                if snap.investment_tax_estimate_complete
                and snap.total_estimated_investment_tax is not None
                else f"Incomplete ({snap.investment_tax_estimate_missing_count} missing)"
            ),
            source_table="gold.tax_financial_year_summary",
        ),
        ReportKpiItem(
            label="Total Tax Credits",
            value=snap.total_tax_credits,
            formatted_value=format_currency(snap.total_tax_credits, currency_id=cid),
            subtitle="Signed TDS / advance tax credits",
            source_table="gold.tax_financial_year_summary",
        ),
        ReportKpiItem(
            label="Liquidation Tax If Sold",
            value=snap.liquidation_total_tax,
            formatted_value=(
                format_currency(snap.liquidation_total_tax, currency_id=cid)
                if snap.liquidation_total_tax is not None
                else "N/A"
            ),
            subtitle=(
                f"As of {snap.liquidation_as_of_date.isoformat()} (not added to FY flow)"
                if snap.liquidation_as_of_date is not None
                else "No dated portfolio snapshot in FY"
            ),
            source_table="gold.investment_by_portfolio",
        ),
    )
    return RenderedKPIGroupBlock(
        block_id=block_id,
        source_id="tax_pos.kpis",
        title=ctx.title_override or f"Indicative FY Tax Position ({snap.fy or 'Latest'})",
        items=items,
        source_tables=("gold.tax_financial_year_summary",),
    )


def _exec_head_breakdown_chart(ctx: ReportSourceContext, block_id: str) -> RenderedChartBlock:
    """Build Income Head & Sub-Head Tax Breakdown chart."""
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    fy_snap = TaxAnalytics.fy_summary(
        profile=profile,
        fy=ctx.report_context.period.financial_year,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    inc = TaxAnalytics.income_breakdown(
        profile=profile,
        fy=fy_snap.fy or "FY2025-26",
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    top_rows = sorted(inc.rows, key=lambda r: abs(r.event_amount_inr), reverse=True)[:10]
    labels = [f"{r.income_head}: {r.tax_sub_head}"[:24] for r in top_rows]
    figure_dict: dict[str, Any] = {
        "data": [
            {
                "type": "bar",
                "name": "Event Amount",
                "x": labels,
                "y": [r.event_amount_inr for r in top_rows],
                "marker": {"color": StudioColor.ACCENT},
            },
            {
                "type": "bar",
                "name": "Est. Tax (Indicative)",
                "x": labels,
                "y": [r.estimated_tax_inr for r in top_rows],
                "marker": {"color": StudioColor.WARNING},
            },
        ],
        "layout": {
            "barmode": "group",
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(13,17,23,0.65)",
            "font": {"color": StudioColor.TEXT},
            "xaxis": {"title": "Income Head / Sub-Head"},
            "yaxis": {"title": "Amount (INR)"},
        },
    }
    return RenderedChartBlock(
        block_id=block_id,
        source_id="tax_pos.head_breakdown_chart",
        title=ctx.title_override or f"Tax Income Head Breakdown ({inc.fy})",
        figure_dict=figure_dict,
        source_tables=("gold.tax_income_breakdown",),
        caption="Indicative / estimated, not statutory liability · Source: gold.tax_income_breakdown",
    )


def _exec_tax_reconciliation_table(ctx: ReportSourceContext, block_id: str) -> RenderedTableBlock:
    """Build Ledger-vs-Quant Tax Reconciliation & Exclusions table."""
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    fy_snap = TaxAnalytics.fy_summary(
        profile=profile,
        fy=ctx.report_context.period.financial_year,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    recon = TaxAnalytics.reconciliation(
        profile=profile,
        fy=fy_snap.fy or "FY2025-26",
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    rows: list[dict[str, Any]] = [
        {
            "Sub-Head": r.tax_sub_head,
            "Ledger Tax Events": r.ledger_tax_event_amount,
            "Excl. Non-Taxable": r.excluded_non_taxable_amount,
            "Quant Gain/Loss": r.quant_realized_gain_loss,
            "Est. Inv Tax": r.estimated_investment_tax,
            "Est. Ledger Tax": r.estimated_ledger_tax,
            "Tax Credits": r.tax_credit_amount,
            "Source Diff (INR)": r.investment_source_difference_inr,
        }
        for r in recon.rows
    ]
    return RenderedTableBlock(
        block_id=block_id,
        source_id="tax_pos.reconciliation_table",
        title=ctx.title_override or f"Ledger vs Quant Tax Reconciliation ({recon.fy})",
        columns=(
            "Sub-Head",
            "Ledger Tax Events",
            "Excl. Non-Taxable",
            "Quant Gain/Loss",
            "Est. Inv Tax",
            "Est. Ledger Tax",
            "Tax Credits",
            "Source Diff (INR)",
        ),
        rows=tuple(rows[: ctx.max_rows]),
        total_rows=len(rows),
        truncated=len(rows) > ctx.max_rows,
        source_tables=("gold.tax_reconciliation",),
    )


def _exec_tax_fy_trend_chart(ctx: ReportSourceContext, block_id: str) -> RenderedChartBlock:
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    summary = TaxAnalytics.fy_summary(
        profile=profile,
        fy=ctx.report_context.period.financial_year,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    fig = (
        build_tax_fy_trend_figure(summary.all_fy_rows, summary.currency_id)
        if summary.all_fy_rows
        else {}
    )
    return RenderedChartBlock(
        block_id=block_id,
        source_id="tax_pos.fy_trend_chart",
        title=ctx.title_override or "Multi-FY Tax & Income Trend",
        figure_dict=fig or {},
        source_tables=("gold.tax_financial_year_summary",),
    )


def _exec_tax_comp_donut_chart(ctx: ReportSourceContext, block_id: str) -> RenderedChartBlock:
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    summary = TaxAnalytics.fy_summary(
        profile=profile,
        fy=ctx.report_context.period.financial_year,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    fig = build_tax_composition_donut_figure(summary, summary.currency_id) or {}
    return RenderedChartBlock(
        block_id=block_id,
        source_id="tax_pos.comp_donut_chart",
        title=ctx.title_override or f"FY {summary.fy} Tax Composition",
        figure_dict=fig,
        source_tables=("gold.tax_financial_year_summary",),
    )


def _exec_tax_recon_bridge_chart(ctx: ReportSourceContext, block_id: str) -> RenderedChartBlock:
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    summary = TaxAnalytics.fy_summary(
        profile=profile,
        fy=ctx.report_context.period.financial_year,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    recon = TaxAnalytics.reconciliation(
        profile=profile,
        fy=summary.fy or "FY2025-26",
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    fig = build_tax_recon_bridge_figure(recon.rows, recon.currency_id) if recon.rows else {}
    return RenderedChartBlock(
        block_id=block_id,
        source_id="tax_pos.recon_bridge_chart",
        title=ctx.title_override or f"FY {recon.fy} Ledger vs Quant Bridge",
        figure_dict=fig or {},
        source_tables=("gold.tax_reconciliation",),
    )


def _exec_tax_readiness_chart(ctx: ReportSourceContext, block_id: str) -> RenderedChartBlock:
    profile = ctx.app_context.profile
    if profile is None:
        raise ValueError("No active PFETL profile is selected.")
    summary = TaxAnalytics.fy_summary(
        profile=profile,
        fy=ctx.report_context.period.financial_year,
        period_context=ctx.report_context.period,
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    recon = TaxAnalytics.reconciliation(
        profile=profile,
        fy=summary.fy or "FY2025-26",
        run_id=ctx.report_context.pfetl_run_id,
        provenance=ctx.app_context.analytical_provenance or ctx.app_context.provenance,
        catalog_snapshot=ctx.app_context.catalog_snapshot,
        cache=ctx.cache,
    )
    fig = build_tax_completeness_figure(recon.rows) if recon.rows else {}
    return RenderedChartBlock(
        block_id=block_id,
        source_id="tax_pos.readiness_chart",
        title=ctx.title_override or f"FY {recon.fy} Event Readiness by Sub-Head",
        figure_dict=fig or {},
        source_tables=("gold.tax_reconciliation",),
    )


TAX_POSITION_REVIEW_DEF = ReportDefinition(
    id="tax_position_review",
    name="Tax Position Review",
    display_order=10,
    description=(
        "Selected FY tax evidence deck: ledger income, investment gain/loss, tax credits, "
        "estimate completeness flags, head breakdown, and ledger-vs-quant reconciliation."
    ),
    default_period=PeriodRequest(preset=PeriodPreset.FYTD),
    default_filters=FilterSet(),
    builtin=True,
    blocks=(
        TitleBlock(
            block_id="tax_pos_title",
            title="Tax Position Review",
            subtitle="Indicative / Estimated FY Tax Evidence & Reconciliation Deck",
        ),
        ProvenanceBlock(block_id="tax_pos_prov", show_snapshots=True, show_disclaimer=True),
        NarrativeBlock(
            block_id="tax_pos_scope",
            heading="Estimate Completeness & Indicative Disclaimer",
            body=(
                "Indicative / estimated, not statutory tax liability. Incomplete estimate counts "
                "are surfaced explicitly and are never presented as final determined tax."
            ),
        ),
        KPIGroupBlock(
            block_id="tax_pos_kpis",
            source_id="tax_pos.kpis",
            title="Tax Payable, Credits & Completeness",
        ),
        PageBreakBlock(block_id="pb_tax_pos_1"),
        ChartBlock(
            block_id="tax_pos_chart",
            source_id="tax_pos.head_breakdown_chart",
            title="Where the Tax Liability Comes From",
        ),
        ChartBlock(
            block_id="tax_pos_comp_donut_chart",
            source_id="tax_pos.comp_donut_chart",
            title="What Makes Up This Year’s Tax",
        ),
        ChartBlock(
            block_id="tax_pos_fy_trend_chart",
            source_id="tax_pos.fy_trend_chart",
            title="How Income & Tax Are Trending",
        ),
        ChartBlock(
            block_id="tax_pos_recon_bridge_chart",
            source_id="tax_pos.recon_bridge_chart",
            title="Ledger vs Quant Tax Reconciliation",
        ),
        ChartBlock(
            block_id="tax_pos_readiness_chart",
            source_id="tax_pos.readiness_chart",
            title="Tax Evidence Completeness by Sub-Head",
        ),
        PageBreakBlock(block_id="pb_tax_pos_2"),
        TableBlock(
            block_id="tax_pos_recon_tbl",
            source_id="tax_pos.reconciliation_table",
            title="Ledger-vs-Quant Tax Reconciliation & Exclusions",
            max_rows=30,
        ),
        PageBreakBlock(block_id="pb_tax_pos_3"),
        TableBlock(
            block_id="tax_pos_events_tbl",
            source_id="tax_inv.realized_events_table",
            title="Canonical Tax Events Appendix",
            max_rows=30,
        ),
    ),
)


def register_tax_position_sources(registry: ReportRegistry) -> None:
    """Register Tax Position Review sources and template."""
    registry.register_source(
        RegisteredBlockSource(
            source_id="tax_pos.kpis",
            kind=ReportSourceKind.KPI_GROUP,
            title="FY Tax Position KPIs",
            source_tables=("gold.tax_financial_year_summary",),
            executor=_exec_tax_pos_kpis,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="tax_pos.head_breakdown_chart",
            kind=ReportSourceKind.CHART,
            title="Tax Income Head Breakdown",
            source_tables=("gold.tax_income_breakdown",),
            executor=_exec_head_breakdown_chart,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="tax_pos.reconciliation_table",
            kind=ReportSourceKind.TABLE,
            title="Tax Reconciliation Table",
            source_tables=("gold.tax_reconciliation",),
            executor=_exec_tax_reconciliation_table,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="tax_pos.fy_trend_chart",
            kind=ReportSourceKind.CHART,
            title="Multi-FY Tax & Income Trend",
            source_tables=("gold.tax_financial_year_summary",),
            executor=_exec_tax_fy_trend_chart,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="tax_pos.comp_donut_chart",
            kind=ReportSourceKind.CHART,
            title="FY Tax Composition",
            source_tables=("gold.tax_financial_year_summary",),
            executor=_exec_tax_comp_donut_chart,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="tax_pos.recon_bridge_chart",
            kind=ReportSourceKind.CHART,
            title="Ledger vs Quant Bridge",
            source_tables=("gold.tax_reconciliation",),
            executor=_exec_tax_recon_bridge_chart,
        )
    )
    registry.register_source(
        RegisteredBlockSource(
            source_id="tax_pos.readiness_chart",
            kind=ReportSourceKind.CHART,
            title="Event Readiness by Sub-Head",
            source_tables=("gold.tax_reconciliation",),
            executor=_exec_tax_readiness_chart,
        )
    )
    registry.register_definition(TAX_POSITION_REVIEW_DEF)
