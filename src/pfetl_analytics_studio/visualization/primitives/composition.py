"""Stacked composition bars/100%-normalized views and compact donut primitives.

Owns
----
- `CompositionSeriesSpec`, `build_stacked_composition()`, and `build_composition_donut()`.

Does not own
------------
- Domain allocation rules or SQL aggregation.
"""

from __future__ import annotations

from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import JsonValue, SurfaceId, VisualId
from pfetl_analytics_studio.visualization.contracts import (
    EmptyVisualReason,
    EmptyVisualState,
    FigureSpec,
    InteractionSpec,
    SemanticColorRole,
    TooltipSpec,
    VisualFamily,
)
from pfetl_analytics_studio.visualization.plotly import (
    ChartInteractionMode,
    PlotlyFigure,
    build_bar_trace,
    build_base_layout,
    build_pie_trace,
    compile_figure_spec,
)


class CompositionSeriesSpec(BaseModel):
    """Single component series within a stacked composition visual."""

    model_config = ConfigDict(frozen=True)

    name: str
    values: tuple[float | None, ...]
    role: SemanticColorRole = SemanticColorRole.PRIMARY_SERIES


def build_stacked_composition(
    *,
    visual_id: VisualId,
    title: str,
    categories: Sequence[str],
    series: Sequence[CompositionSeriesSpec],
    normalize_pct: bool = False,
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a stacked bar composition chart with optional 100% normalization."""
    if not categories or not series:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.COMPOSITION,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No composition categories available.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    cat_list = list(categories)
    traces: list[JsonValue] = []
    if normalize_pct:
        totals = [
            sum(
                max(0.0, float(item.values[i] or 0.0))
                for item in series
                if i < len(item.values) and item.values[i] is not None
            )
            for i in range(len(cat_list))
        ]
        for item in series:
            pct_vals: list[float | None] = []
            for i in range(len(cat_list)):
                raw = item.values[i] if i < len(item.values) else None
                if raw is None or totals[i] == 0:
                    pct_vals.append(None)
                else:
                    pct_vals.append((float(raw) / totals[i]) * 100.0)
            traces.append(build_bar_trace(name=item.name, x=cat_list, y=pct_vals, role=item.role))
    else:
        for item in series:
            traces.append(
                build_bar_trace(name=item.name, x=cat_list, y=item.values, role=item.role)
            )

    layout = build_base_layout(
        title=title,
        height=height,
        x_categories=cat_list,
        barmode="stack",
    )
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.COMPOSITION,
        title=title,
        subtitle=subtitle,
        payload={"data": traces, "layout": layout},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        color_roles=tuple(item.role for item in series),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


def build_composition_donut(
    *,
    visual_id: VisualId,
    title: str,
    labels: Sequence[str],
    values: Sequence[float],
    hole: float = 0.5,
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a compact donut chart for small category sets."""
    positive_pairs = [(lbl, float(val)) for lbl, val in zip(labels, values, strict=True) if val > 0]
    if not positive_pairs:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.COMPOSITION,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No positive share values available for donut composition.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    trace = build_pie_trace(
        name=title,
        labels=[lbl for lbl, _ in positive_pairs],
        values=[val for _, val in positive_pairs],
        hole=hole,
    )
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.COMPOSITION,
        title=title,
        subtitle=subtitle,
        payload={"data": [trace], "layout": build_base_layout(title=title, height=height)},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


__all__ = [
    "CompositionSeriesSpec",
    "build_composition_donut",
    "build_stacked_composition",
]
