"""Temporal density heatmap primitives for date/time/calendar grids.

Owns
----
- `DensityMatrix` and `build_temporal_heatmap()`.

Does not own
------------
- Domain spending-intensity queries (`analytics.household`).
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import JsonScalar, SurfaceId, VisualId
from pfetl_analytics_studio.visualization.contracts import (
    EmptyVisualReason,
    EmptyVisualState,
    FigureSpec,
    InteractionSpec,
    TooltipSpec,
    VisualFamily,
)
from pfetl_analytics_studio.visualization.plotly import (
    ChartInteractionMode,
    PlotlyFigure,
    build_base_layout,
    build_heatmap_trace,
    compile_figure_spec,
)


class DensityMatrix(BaseModel):
    """Typed temporal/matrix density payload preserving explicit null cells."""

    model_config = ConfigDict(frozen=True)

    x_labels: tuple[JsonScalar, ...]
    y_labels: tuple[JsonScalar, ...]
    z_values: tuple[tuple[float | None, ...], ...]


def build_temporal_heatmap(
    *,
    visual_id: VisualId,
    title: str,
    matrix: DensityMatrix,
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a temporal density heatmap from explicit date/time buckets."""
    if not matrix.x_labels or not matrix.y_labels or not matrix.z_values:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.TEMPORAL_DENSITY,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No temporal density observations available.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    trace = build_heatmap_trace(x=matrix.x_labels, y=matrix.y_labels, z=matrix.z_values)
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.TEMPORAL_DENSITY,
        title=title,
        subtitle=subtitle,
        payload={
            "data": [trace],
            "layout": build_base_layout(title=title, height=height, show_legend=False),
        },
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


__all__ = ["DensityMatrix", "build_temporal_heatmap"]
