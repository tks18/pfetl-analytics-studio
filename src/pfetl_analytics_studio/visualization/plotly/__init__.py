"""Typed Plotly adapter layer translating `FigureSpec` contracts into `PlotlyFigure`.

Owns
----
- `PlotlyFigure` typed figure wrapper and `StaticExportError`.
- `compile_figure_spec()`, `compile_interaction_metadata()`, and `export_figure_bytes()`.
- Centralized layout defaults, semantic color tokens, trace helpers, and formatters.

Does not own
------------
- NiceGUI chart containers (`presentation.components.charts`) or domain queries (`analytics/`).
"""

from __future__ import annotations

from pfetl_analytics_studio.visualization.plotly.adapter import (
    PlotlyFigure,
    StaticExportError,
    compile_figure_spec,
    compile_interaction_metadata,
    export_figure_bytes,
)
from pfetl_analytics_studio.visualization.plotly.formatting import (
    currency_symbol,
    currency_ticks,
    escape_hover_text,
    format_compact_axis_value,
    format_currency,
    format_metric_value,
    format_months,
    format_percent,
    format_ratio,
    format_semantic_value,
    percent_ticks,
    to_percent_points,
)
from pfetl_analytics_studio.visualization.plotly.layout import (
    ChartInteractionMode,
    apply_category_order,
    build_base_layout,
    build_semantic_annotation,
    null_preserving_series,
    plotly_config,
)
from pfetl_analytics_studio.visualization.plotly.tokens import (
    PLOT_FONT_FAMILY,
    PLOT_SERIES_PALETTE,
    SEMANTIC_ROLE_COLORS,
    PlotColor,
    semantic_color,
)
from pfetl_analytics_studio.visualization.plotly.traces import (
    build_area_trace,
    build_bar_trace,
    build_gauge_trace,
    build_heatmap_trace,
    build_line_trace,
    build_pie_trace,
    build_sankey_trace,
    build_sunburst_trace,
    build_treemap_trace,
    build_waterfall_trace,
    compile_hover_template,
)

__all__ = [
    "ChartInteractionMode",
    "PLOT_FONT_FAMILY",
    "PLOT_SERIES_PALETTE",
    "PlotColor",
    "PlotlyFigure",
    "SEMANTIC_ROLE_COLORS",
    "StaticExportError",
    "apply_category_order",
    "build_area_trace",
    "build_bar_trace",
    "build_base_layout",
    "build_gauge_trace",
    "build_heatmap_trace",
    "build_line_trace",
    "build_pie_trace",
    "build_sankey_trace",
    "build_semantic_annotation",
    "build_sunburst_trace",
    "build_treemap_trace",
    "build_waterfall_trace",
    "compile_figure_spec",
    "compile_hover_template",
    "compile_interaction_metadata",
    "currency_symbol",
    "currency_ticks",
    "escape_hover_text",
    "export_figure_bytes",
    "format_compact_axis_value",
    "format_currency",
    "format_metric_value",
    "format_months",
    "format_percent",
    "format_ratio",
    "format_semantic_value",
    "null_preserving_series",
    "percent_ticks",
    "plotly_config",
    "semantic_color",
    "to_percent_points",
]
