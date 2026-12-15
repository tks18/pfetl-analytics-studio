"""Tests for standardized analytical component models and NiceGUI component renderers."""

from __future__ import annotations

from nicegui import Client
from nicegui.page import page

from pfetl_analytics_studio.contracts import SurfaceId, VisualId
from pfetl_analytics_studio.presentation.components import (
    BadgeTone,
    ChartGridLayout,
    ChartHeightRole,
    ChartPanelModel,
    ComparisonViewModel,
    ComponentDensity,
    FilterBarSpec,
    FilterChoiceSpec,
    InsightItem,
    KpiViewModel,
    MethodologyInfo,
    PageStateKind,
    ProvenanceSummary,
    TableColumnSpec,
    TableConfig,
    VisualActionKind,
    render_chart_grid,
    render_chart_panel,
    render_comparison_kpi_card,
    render_detail_dialog,
    render_filter_bar,
    render_insight_strip,
    render_kpi_card,
    render_kpi_strip,
    render_methodology_disclosure,
    render_provenance_bar,
    render_table_panel,
)
from pfetl_analytics_studio.semantic import MetricFormat
from pfetl_analytics_studio.visualization import ValueSemantic, build_trend_figure_spec


def test_kpi_comparison_and_insight_components() -> None:
    """Verify KPI card, unavailable KPI, comparison card, strip, and insight strip."""
    drilled: list[str] = []
    ready_kpi = KpiViewModel(
        kpi_id="net_worth",
        label="Market Net Worth",
        formatted_value="₹1.25 Cr",
        format_semantic=MetricFormat.CURRENCY,
        subtitle="Closing Mar 2026",
        comparison=ComparisonViewModel(
            current_display="₹1.25 Cr",
            reference_display="₹1.10 Cr",
            delta_absolute_display="+₹15.0 L",
            delta_percent_display="+13.6%",
            comparison_label="vs Prior",
            is_favorable=True,
        ),
        status_label="READY",
        status_tone=BadgeTone.SUCCESS,
        methodology=MethodologyInfo(
            definition="Assets minus liabilities.",
            source_tables=("gold.core_monthly_fact",),
            period_label="Mar 2026",
            completeness_caveat="All sources reconciled.",
            is_indicative=False,
        ),
        drill_route="/wealth",
        density=ComponentDensity.STANDARD,
    )
    unavailable_kpi = KpiViewModel(
        kpi_id="tax_gap",
        label="Tax Exposure",
        formatted_value="Unavailable",
        available=False,
        comparison=ComparisonViewModel(
            current_display="Unavailable",
            unavailable_reason="No prior FY baseline",
        ),
        density=ComponentDensity.COMPACT,
    )
    insights = [
        InsightItem(
            insight_id="ins_1",
            severity=BadgeTone.WARNING,
            headline="Partial Month Active",
            explanation="Current selection ends mid-month.",
            action_label="Open Operations",
            action_route="/operations",
            source_ref="gold.core_monthly_fact",
        )
    ]

    client = Client(page("/test_comp_kpis"))
    try:
        with client:
            c1 = render_kpi_card(ready_kpi, on_drill=lambda: drilled.append("net_worth"))
            c2 = render_kpi_card(unavailable_kpi)
            c3 = render_comparison_kpi_card(ready_kpi)
            strip = render_kpi_strip([ready_kpi, unavailable_kpi], on_drill=drilled.append)
            ins = render_insight_strip(insights)
            assert c1 is not None
            assert c2 is not None
            assert c3 is not None
            assert strip is not None
            assert ins is not None
    finally:
        client.delete()


def test_chart_panel_grid_table_methodology_provenance_filter_dialog() -> None:
    """Verify chart panel states, grid, table panel, methodology, provenance, filter, and dialog."""
    spec = build_trend_figure_spec(
        visual_id=VisualId("comp_trend"),
        title="Net Worth Trend",
        dates=["2026-01", "2026-02"],
        values=[100.0, 120.0],
        source_surfaces=(SurfaceId("gold.core_monthly_fact"),),
    )
    meth = MethodologyInfo(
        definition="Monthly market net worth trajectory.",
        source_tables=("gold.core_monthly_fact",),
        period_label="2026-01..2026-02",
        is_indicative=True,
    )
    prov = ProvenanceSummary(
        run_id="run-abc123",
        core_version="2.4.0",
        compatibility_status="COMPATIBLE",
        drift_status="MATCH",
        period_label="FY 2025-26",
        as_of_label="2026-03-31",
    )
    tbl_cfg = TableConfig(
        columns=(
            TableColumnSpec(
                name="month",
                label="Month",
                field="month",
                format_semantic=ValueSemantic.DATE,
                width_hint="120px",
            ),
            TableColumnSpec(
                name="amount",
                label="Amount",
                field="amount",
                align="right",
                numeric=True,
                format_semantic=ValueSemantic.CURRENCY,
            ),
        ),
        title="Monthly Balances",
        row_key="month",
    )
    filter_spec = FilterBarSpec(
        choices=(
            FilterChoiceSpec(
                filter_id="asset_group",
                label="Asset Group",
                options=("Equity", "Debt"),
                selected="Equity",
            ),
        )
    )
    exported: list[bool] = []
    filter_changes: list[tuple[str, str | None]] = []

    client = Client(page("/test_comp_panels"))
    try:
        with client:
            for layout in ChartGridLayout:
                grid = render_chart_grid(layout)
                assert grid is not None
            for state in (
                PageStateKind.LOADING,
                PageStateKind.EMPTY,
                PageStateKind.FAILED,
                None,
            ):
                panel = render_chart_panel(
                    ChartPanelModel(
                        visual_id=VisualId("comp_trend"),
                        title="Net Worth Trend",
                        subtitle="Monthly curve",
                        figure=spec if state is None else None,
                        methodology=meth,
                        source_surfaces=("gold.core_monthly_fact",),
                        state=state,
                        actions=(
                            VisualActionKind.EXPAND,
                            VisualActionKind.METHODOLOGY,
                            VisualActionKind.DRILL,
                        ),
                        height_role=ChartHeightRole.HERO,
                        drill_route="/wealth",
                    ),
                    on_expand=lambda: None,
                )
                assert panel is not None

            assert render_methodology_disclosure(meth) is not None
            assert render_provenance_bar(prov) is not None
            assert (
                render_table_panel(
                    [{"month": "2026-01", "amount": 100.0}],
                    tbl_cfg,
                    on_export=lambda: exported.append(True),
                )
                is not None
            )
            assert (
                render_filter_bar(
                    filter_spec,
                    on_change=lambda k, v: filter_changes.append((k, v)),
                    on_reset=lambda: None,
                )
                is not None
            )
            assert render_detail_dialog("Lot Details", subtitle="ISIN INE001") is not None
    finally:
        client.delete()
