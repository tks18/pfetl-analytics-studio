"""Grouped bar and ranked lollipop comparison primitives.

Owns
----
- `ComparisonBarSeriesSpec`, `LollipopItem`, `build_grouped_comparison_bars()`,
  and `build_ranked_lollipop()`.

Does not own
------------
- Financial period/benchmark definitions (`semantic/` or `analytics/`).
"""

from __future__ import annotations

from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import JsonValue, SurfaceId, VisualId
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
    build_bar_trace,
    build_base_layout,
    compile_figure_spec,
    semantic_color,
)


class ComparisonBarSeriesSpec(BaseModel):
    """Single bar series in a grouped comparison chart."""

    model_config = ConfigDict(frozen=True)

    name: str
    values: tuple[float | None, ...]
    role: SemanticColorRole = SemanticColorRole.PRIMARY_SERIES


class LollipopItem(BaseModel):
    """Single ranked point-and-baseline item for a lollipop comparison."""

    model_config = ConfigDict(frozen=True)

    label: str
    value: float | None
    baseline: float = 0.0
    role: SemanticColorRole = SemanticColorRole.PRIMARY_SERIES


def build_grouped_comparison_bars(
    *,
    visual_id: VisualId,
    title: str,
    categories: Sequence[str],
    series: Sequence[ComparisonBarSeriesSpec],
    subtitle: str = "",
    x_axis: AxisSemantics | None = None,
    y_axis: AxisSemantics | None = None,
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a grouped comparison bar chart preserving explicit category order."""
    if not categories or not series:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.COMPARISON,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No categories available for comparison.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    cat_list = list(categories)
    traces: list[JsonValue] = [
        build_bar_trace(name=item.name, x=cat_list, y=item.values, role=item.role)
        for item in series
    ]
    layout = build_base_layout(
        title=title,
        height=height,
        x_axis=x_axis or AxisSemantics(value_semantic=ValueSemantic.CATEGORY),
        y_axis=y_axis or AxisSemantics(value_semantic=ValueSemantic.CURRENCY),
        x_categories=cat_list,
        barmode="group",
    )
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.COMPARISON,
        title=title,
        subtitle=subtitle,
        payload={"data": traces, "layout": layout},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        x_axis=x_axis,
        y_axis=y_axis,
        color_roles=tuple(item.role for item in series),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


def build_ranked_lollipop(
    *,
    visual_id: VisualId,
    title: str,
    items: Sequence[LollipopItem],
    subtitle: str = "",
    sort_descending: bool = True,
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a low-ink horizontal ranked lollipop comparison from baseline."""
    valid = [item for item in items if item.value is not None]
    if not valid:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.COMPARISON,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No non-null observations available for ranked comparison.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    ordered = sorted(
        valid,
        key=lambda item: float(item.value or 0.0),
        reverse=not sort_descending,
    )
    labels: list[JsonValue] = [item.label for item in ordered]
    values: list[JsonValue] = [float(item.value or 0.0) for item in ordered]
    colors: list[JsonValue] = [semantic_color(item.role) for item in ordered]

    traces: list[JsonValue] = []
    for item in ordered:
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "x": [float(item.baseline), float(item.value or 0.0)],
                "y": [item.label, item.label],
                "line": {"color": semantic_color(SemanticColorRole.NEUTRAL), "width": 2},
                "showlegend": False,
                "hoverinfo": "skip",
            }
        )
    traces.append(
        {
            "type": "scatter",
            "mode": "markers",
            "name": title,
            "x": values,
            "y": labels,
            "marker": {"size": 10, "color": colors},
        }
    )

    layout = build_base_layout(
        title=title,
        height=height,
        x_categories=None,
        show_legend=False,
    )
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.COMPARISON,
        title=title,
        subtitle=subtitle,
        payload={"data": traces, "layout": layout},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


__all__ = [
    "ComparisonBarSeriesSpec",
    "LollipopItem",
    "build_grouped_comparison_bars",
    "build_ranked_lollipop",
]
