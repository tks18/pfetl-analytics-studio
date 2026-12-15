"""Tests for typed Plotly adapter, layout, trace helpers, formatting, and static exports."""

from __future__ import annotations

from datetime import date

import pytest

from pfetl_analytics_studio.contracts import SurfaceId, VisualId
from pfetl_analytics_studio.visualization import (
    ClickAction,
    FigureSpec,
    InteractionSpec,
    PlotlyFigure,
    SelectionMode,
    SemanticColorRole,
    StaticExportError,
    TooltipFieldSpec,
    TooltipSpec,
    ValueSemantic,
    VisualFamily,
    build_trend_figure_spec,
    compile_figure_spec,
    export_figure_bytes,
)
from pfetl_analytics_studio.visualization.plotly import (
    SEMANTIC_ROLE_COLORS,
    apply_category_order,
    build_area_trace,
    build_bar_trace,
    build_base_layout,
    build_gauge_trace,
    build_heatmap_trace,
    build_line_trace,
    build_pie_trace,
    build_sankey_trace,
    build_semantic_annotation,
    build_sunburst_trace,
    build_treemap_trace,
    build_waterfall_trace,
    compile_hover_template,
    currency_ticks,
    escape_hover_text,
    format_currency,
    format_months,
    format_percent,
    format_ratio,
    format_semantic_value,
    null_preserving_series,
    percent_ticks,
)


def test_semantic_color_roles_and_formatting() -> None:
    """Verify all 11 semantic color roles resolve and formatters preserve locale rules."""
    assert set(SEMANTIC_ROLE_COLORS.keys()) == set(SemanticColorRole)
    assert format_currency(12500000.0, "INR_INR") == "₹1.25 Cr"
    assert format_currency(2500000.0, "USD_USD") == "$2.50M"
    assert format_currency(None, "INR_INR") == "—"
    assert format_percent(0.276, decimals=1) == "27.6%"
    assert format_ratio(1.45, decimals=2) == "1.45x"
    assert format_months(18.4) == "18.4 mos"

    assert format_semantic_value(100000.0, ValueSemantic.CURRENCY) == "₹1.00 L"
    assert format_semantic_value(None, ValueSemantic.PERCENT, null_label="Missing") == "Missing"
    assert format_semantic_value(date(2026, 3, 31), ValueSemantic.DATE) == "2026-03-31"
    assert format_semantic_value(42, ValueSemantic.COUNT) == "42"

    ticks = currency_ticks([0.0, 500000.0, 1000000.0], "INR_INR", include_zero=True)
    assert ticks is not None and len(ticks[0]) == 5
    pticks = percent_ticks([0.1, 0.25], is_fraction=True)
    assert pticks is not None and pticks[1][0].endswith("%")
    assert "&lt;script&gt;" in escape_hover_text("<script>x</script>")


def test_layout_category_order_and_null_gaps() -> None:
    """Verify deterministic category sorting, null preservation, and annotations."""
    cats = ["C", "A", "B"]
    vals: list[float | None] = [10.0, 50.0, None]
    assert apply_category_order(cats, mode="chronological") == ["A", "B", "C"]
    assert apply_category_order(cats, mode="descending_value", values=vals) == ["A", "C", "B"]
    assert null_preserving_series([1.0, None, 0.0]) == [1.0, None, 0.0]

    layout = build_base_layout(title="Test", x_categories=["A", "C", "B"])
    assert isinstance(layout["xaxis"], dict)
    assert layout["xaxis"]["categoryarray"] == ["A", "C", "B"]
    note = build_semantic_annotation("Target 100%", role=SemanticColorRole.TARGET, x=0.95, y=0.9)
    assert note["bordercolor"] == SEMANTIC_ROLE_COLORS[SemanticColorRole.TARGET]


def test_all_ten_trace_builders_and_hover_template() -> None:
    """Verify all ten trace helpers construct deterministic JSON-safe traces."""
    traces = [
        build_bar_trace(name="Bar", x=["Jan", "Feb"], y=[10.0, None]),
        build_line_trace(name="Line", x=["Jan", "Feb"], y=[10.0, 20.0]),
        build_area_trace(name="Area", x=["Jan", "Feb"], y=[5.0, 15.0]),
        build_waterfall_trace(
            name="WF", x=["Open", "Close"], y=[100.0, 20.0], measure=["absolute", "total"]
        ),
        build_pie_trace(name="Pie", labels=["A", "B"], values=[60.0, 40.0]),
        build_sankey_trace(labels=["In", "Out"], sources=[0], targets=[1], values=[100.0]),
        build_sunburst_trace(labels=["All", "Eq"], parents=["", "All"], values=[100.0, 100.0]),
        build_treemap_trace(labels=["All", "Debt"], parents=["", "All"], values=[100.0, 100.0]),
        build_heatmap_trace(x=["Mon"], y=["Week1"], z=[[12.5]]),
        build_gauge_trace(title="FI", value=75.0, target_value=100.0),
    ]
    assert len(traces) == 10
    assert traces[0]["y"] == [10.0, None]
    assert traces[1]["connectgaps"] is False

    hover = compile_hover_template(
        TooltipSpec(
            fields=(
                TooltipFieldSpec(key="period", label="Month <1>", value_key="x", emphasized=True),
                TooltipFieldSpec(key="amt", label="Amount", value_key="y"),
            ),
            completeness_indicator="Complete",
        )
    )
    assert hover is not None
    assert "Month &lt;1&gt;" in hover
    assert "%{y}" in hover


def test_compile_figure_spec_serialization_and_static_export() -> None:
    """Verify FigureSpec -> PlotlyFigure -> dict/go.Figure/PNG/SVG and error handling."""
    spec = build_trend_figure_spec(
        visual_id=VisualId("overview_nw_trend"),
        title="Net Worth Trajectory",
        dates=["2026-01", "2026-02", "2026-03"],
        values=[1000.0, 1050.0, 1120.0],
        source_surfaces=(SurfaceId("gold.core_monthly_fact"),),
    ).model_copy(
        update={
            "interaction": InteractionSpec(
                selection_mode=SelectionMode.SINGLE,
                click_action=ClickAction.NAVIGATE,
                route_target="/wealth",
            )
        }
    )

    compiled = compile_figure_spec(spec, interaction_mode="analytical")
    assert isinstance(compiled, PlotlyFigure)
    assert compiled.is_empty is False
    assert compiled.config["displayModeBar"] is True

    plotly_dict = compiled.to_plotly_dict()
    assert "data" in plotly_dict and "layout" in plotly_dict
    go_fig = compiled.to_go_figure()
    assert go_fig is not None

    svg_bytes = export_figure_bytes(compiled, image_format="svg", width=800, height=400)
    assert b"<svg" in svg_bytes
    png_bytes = export_figure_bytes(spec, image_format="png", width=800, height=400)
    assert png_bytes.startswith(b"\x89PNG")

    empty_spec = FigureSpec(visual_id=VisualId("empty_fig"), family=VisualFamily.TREND)
    with pytest.raises(StaticExportError):
        export_figure_bytes(empty_spec, image_format="png")
