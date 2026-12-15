"""Trend line, area, stacked-area, target-line, and reference-band primitives.

Owns
----
- `TrendSeriesSpec`, `ReferenceBandSpec`, `build_trend_lines()`, and `build_trend_area()`.

Does not own
------------
- Domain metric definitions or SQL queries (`analytics/`).
"""

from __future__ import annotations

from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import JsonObject, JsonScalar, JsonValue, SurfaceId, VisualId
from pfetl_analytics_studio.visualization.contracts import (
    AxisSemantics,
    EmptyVisualReason,
    EmptyVisualState,
    FigureSpec,
    InteractionSpec,
    SemanticColorRole,
    TooltipSpec,
    ValueSemantic,
    VisualFamily,
)
from pfetl_analytics_studio.visualization.plotly import (
    ChartInteractionMode,
    PlotlyFigure,
    build_area_trace,
    build_base_layout,
    build_line_trace,
    compile_figure_spec,
    semantic_color,
)


class TrendSeriesSpec(BaseModel):
    """Single deterministic time or category series for trend visuals."""

    model_config = ConfigDict(frozen=True)

    name: str
    y: tuple[float | None, ...]
    role: SemanticColorRole = SemanticColorRole.PRIMARY_SERIES
    dash: str = "solid"
    show_markers: bool = True


class ReferenceBandSpec(BaseModel):
    """Horizontal target/tolerance band overlaid on a trend chart."""

    model_config = ConfigDict(frozen=True)

    label: str
    y0: float
    y1: float
    role: SemanticColorRole = SemanticColorRole.TARGET


def _empty_trend_figure(
    visual_id: VisualId,
    title: str,
    subtitle: str,
    source_surfaces: tuple[SurfaceId, ...],
    interaction_mode: ChartInteractionMode,
    height: int,
) -> PlotlyFigure:
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.TREND,
        title=title,
        subtitle=subtitle,
        source_surfaces=source_surfaces,
        empty_state=EmptyVisualState(
            reason=EmptyVisualReason.NO_OBSERVATIONS,
            message="No observations available for trend series.",
        ),
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


def build_trend_lines(
    *,
    visual_id: VisualId,
    title: str,
    x: Sequence[JsonScalar],
    series: Sequence[TrendSeriesSpec],
    subtitle: str = "",
    target_value: float | None = None,
    target_label: str = "Target",
    reference_bands: Sequence[ReferenceBandSpec] = (),
    x_axis: AxisSemantics | None = None,
    y_axis: AxisSemantics | None = None,
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a multi-series trend line figure preserving null gaps."""
    if not x or not series or all(all(v is None for v in s.y) for s in series):
        return _empty_trend_figure(
            visual_id, title, subtitle, source_surfaces, interaction_mode, height
        )

    x_list = list(x)
    traces: list[JsonValue] = [
        build_line_trace(
            name=item.name,
            x=x_list,
            y=item.y,
            role=item.role,
            dash=item.dash,
            show_markers=item.show_markers,
        )
        for item in series
    ]

    layout: JsonObject = build_base_layout(
        title=title,
        height=height,
        x_axis=x_axis or AxisSemantics(title="", value_semantic=ValueSemantic.DATE),
        y_axis=y_axis or AxisSemantics(title="", value_semantic=ValueSemantic.CURRENCY),
    )

    shapes: list[JsonValue] = []
    for band in reference_bands:
        shapes.append(
            {
                "type": "rect",
                "xref": "paper",
                "yref": "y",
                "x0": 0,
                "x1": 1,
                "y0": float(band.y0),
                "y1": float(band.y1),
                "fillcolor": semantic_color(band.role),
                "opacity": 0.12,
                "line": {"width": 0},
            }
        )
    if target_value is not None:
        shapes.append(
            {
                "type": "line",
                "xref": "paper",
                "yref": "y",
                "x0": 0,
                "x1": 1,
                "y0": float(target_value),
                "y1": float(target_value),
                "line": {
                    "color": semantic_color(SemanticColorRole.TARGET),
                    "width": 1.5,
                    "dash": "dot",
                },
            }
        )
        traces.append(
            build_line_trace(
                name=target_label,
                x=[x_list[0], x_list[-1]],
                y=[target_value, target_value],
                role=SemanticColorRole.TARGET,
                dash="dot",
                width=1.5,
                show_markers=False,
            )
        )
    if shapes:
        layout["shapes"] = shapes

    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.TREND,
        title=title,
        subtitle=subtitle,
        payload={"data": traces, "layout": layout},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        value_semantics=(
            x_axis.value_semantic if x_axis else ValueSemantic.DATE,
            y_axis.value_semantic if y_axis else ValueSemantic.CURRENCY,
        ),
        x_axis=x_axis,
        y_axis=y_axis,
        color_roles=tuple(item.role for item in series),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


def build_trend_area(
    *,
    visual_id: VisualId,
    title: str,
    x: Sequence[JsonScalar],
    series: Sequence[TrendSeriesSpec],
    stacked: bool = False,
    subtitle: str = "",
    x_axis: AxisSemantics | None = None,
    y_axis: AxisSemantics | None = None,
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a single or stacked area trend figure preserving null gaps."""
    if not x or not series or all(all(v is None for v in s.y) for s in series):
        return _empty_trend_figure(
            visual_id, title, subtitle, source_surfaces, interaction_mode, height
        )

    x_list = list(x)
    traces: list[JsonValue] = []
    for idx, item in enumerate(series):
        trace = build_area_trace(
            name=item.name,
            x=x_list,
            y=item.y,
            role=item.role,
            fill="tonexty" if stacked and idx > 0 else "tozeroy",
        )
        if stacked:
            trace["stackgroup"] = "one"
        traces.append(trace)

    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.TREND,
        title=title,
        subtitle=subtitle,
        payload={"data": traces, "layout": build_base_layout(title=title, height=height)},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        x_axis=x_axis,
        y_axis=y_axis,
        color_roles=tuple(item.role for item in series),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


__all__ = [
    "ReferenceBandSpec",
    "TrendSeriesSpec",
    "build_trend_area",
    "build_trend_lines",
]
