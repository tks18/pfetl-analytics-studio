"""Tests and visual-regression baseline for the Studio design system and responsive layout."""

from __future__ import annotations

from nicegui import Client
from nicegui.page import page

from pfetl_analytics_studio.contracts import SurfaceId, VisualId
from pfetl_analytics_studio.presentation.components import (
    ChartGridLayout,
    ChartHeightRole,
    ChartPanelModel,
    ComparisonViewModel,
    KpiViewModel,
    PageStateKind,
    TableColumnSpec,
    TableConfig,
    render_chart_grid,
    render_chart_panel,
    render_comparison_kpi_card,
    render_kpi_strip,
    render_state_view,
    render_table_panel,
    render_workspace_header,
)
from pfetl_analytics_studio.presentation.design_system import (
    BREAKPOINT_MATRIX,
    BREAKPOINT_PX,
    CHART_HEIGHT_PX,
    DENSITY_SPECS,
    SPACING_SCALE,
    THEME_MODE,
    TYPOGRAPHY_SCALE,
    Breakpoint,
    ChartHeightToken,
    DensityMode,
    DesignColor,
    SpacingRole,
    TypographyRole,
    apply_design_system_theme,
    asymmetric_chart_grid_classes,
    build_design_system_css,
    chart_grid_classes,
    detail_grid_classes,
    kpi_grid_classes,
    page_container_classes,
    section_gap_classes,
    tabs_classes,
)
from pfetl_analytics_studio.visualization import (
    SemanticColorRole,
    build_trend_figure_spec,
)
from pfetl_analytics_studio.visualization.plotly import SEMANTIC_ROLE_COLORS


def test_design_tokens_typography_spacing_and_plotly_alignment() -> None:
    """Verify authoritative token coverage and Plotly semantic color parity."""
    assert THEME_MODE == "dark"
    assert len(DesignColor) == 18
    assert set(TYPOGRAPHY_SCALE.keys()) == set(TypographyRole)
    assert set(SPACING_SCALE.keys()) == set(SpacingRole)
    assert set(CHART_HEIGHT_PX.keys()) == set(ChartHeightToken)
    assert set(BREAKPOINT_PX.keys()) == set(Breakpoint)
    assert set(DENSITY_SPECS.keys()) == set(DensityMode)

    # Zero divergence between DesignColor and Plotly semantic color roles
    assert DesignColor.POSITIVE.value == SEMANTIC_ROLE_COLORS[SemanticColorRole.POSITIVE]
    assert DesignColor.NEGATIVE.value == SEMANTIC_ROLE_COLORS[SemanticColorRole.NEGATIVE]
    assert DesignColor.WARNING.value == SEMANTIC_ROLE_COLORS[SemanticColorRole.WARNING]
    assert DesignColor.BENCHMARK.value == SEMANTIC_ROLE_COLORS[SemanticColorRole.BENCHMARK]
    assert DesignColor.TARGET.value == SEMANTIC_ROLE_COLORS[SemanticColorRole.TARGET]
    assert DesignColor.ACTUAL.value == SEMANTIC_ROLE_COLORS[SemanticColorRole.ACTUAL]
    assert DesignColor.FORECAST.value == SEMANTIC_ROLE_COLORS[SemanticColorRole.FORECAST]


def test_responsive_matrix_and_css_generation() -> None:
    """Verify responsive breakpoint matrix, class helpers, and CSS variables/media queries."""
    assert len(BREAKPOINT_MATRIX) >= 5
    assert page_container_classes() == "w-full gap-4"
    assert section_gap_classes() == "w-full gap-4 mt-2"
    assert kpi_grid_classes() == "studio-kpi-grid"
    assert chart_grid_classes(ChartGridLayout.PAIRED_TWO) == "studio-chart-grid"
    assert asymmetric_chart_grid_classes() == "studio-asymmetric-grid"
    assert detail_grid_classes() == "w-full overflow-x-auto"
    assert "studio-tabs" in tabs_classes()

    css_compact = build_design_system_css(DensityMode.COMPACT)
    css_comf = build_design_system_css(DensityMode.COMFORTABLE)
    assert "--studio-bg:" in css_compact
    assert "--studio-space-section: 32px" in css_compact
    assert "prefers-reduced-motion: reduce" in css_compact
    assert ":focus-visible" in css_compact
    assert f"@media (max-width: {BREAKPOINT_PX[Breakpoint.STANDARD_DESKTOP]}px)" in css_compact
    assert f"@media (max-width: {BREAKPOINT_PX[Breakpoint.NARROW_LAPTOP]}px)" in css_compact
    assert css_compact != css_comf


def test_visual_regression_baseline_views() -> None:
    """Render deterministic baseline views covering shell, KPI, charts, tables, and states."""
    spec = build_trend_figure_spec(
        visual_id=VisualId("vr_trend"),
        title="Net Worth",
        dates=["2026-01", "2026-02"],
        values=[100.0, 120.0],
        source_surfaces=(SurfaceId("gold.core_monthly_fact"),),
    )
    kpi = KpiViewModel(
        kpi_id="vr_kpi",
        label="Market Net Worth",
        formatted_value="₹1.25 Cr",
        comparison=ComparisonViewModel(
            current_display="₹1.25 Cr",
            reference_display="₹1.10 Cr",
            delta_absolute_display="+₹15.0 L",
            is_favorable=True,
        ),
    )
    tbl_cfg = TableConfig(
        columns=(
            TableColumnSpec(name="col", label="Label", field="col"),
            TableColumnSpec(name="val", label="Value", field="val", align="right", numeric=True),
        ),
        title="Baseline Table",
        row_key="col",
    )

    client = Client(page("/test_vr_baseline"))
    try:
        with client:
            apply_design_system_theme(DensityMode.COMPACT)
            render_workspace_header("Baseline Shell", subtitle="Visual regression view")
            render_kpi_strip([kpi])
            render_comparison_kpi_card(kpi)
            with render_chart_grid(ChartGridLayout.PAIRED_TWO):
                render_chart_panel(
                    ChartPanelModel(
                        visual_id=VisualId("vr_trend"),
                        title="Net Worth",
                        figure=spec,
                        height_role=ChartHeightRole.STANDARD,
                    )
                )
            render_table_panel([{"col": "Row 1", "val": 100.0}], tbl_cfg)
            for state in (
                PageStateKind.LOADING,
                PageStateKind.EMPTY,
                PageStateKind.FAILED,
                PageStateKind.LOCKED,
                PageStateKind.INCOMPATIBLE,
            ):
                render_state_view(state, title=f"State {state.value}", message="Baseline")
        assert len(client.elements) > 10
    finally:
        client.delete()
