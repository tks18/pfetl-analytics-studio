"""Target, gauge, bullet, and progress-band primitives.

Owns
----
- `ProgressBand`, `build_target_gauge()`, and `build_target_bullet()`.

Does not own
------------
- Domain FIRE or savings-target formulas (`analytics/`).
"""

from __future__ import annotations

from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import JsonObject, JsonValue, SurfaceId, VisualId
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
    build_base_layout,
    build_gauge_trace,
    compile_figure_spec,
    semantic_color,
)


class ProgressBand(BaseModel):
    """Qualitative range band inside a gauge or bullet chart."""

    model_config = ConfigDict(frozen=True)

    low: float
    high: float
    role: SemanticColorRole = SemanticColorRole.NEUTRAL


def build_target_gauge(
    *,
    visual_id: VisualId,
    title: str,
    current: float | None,
    target: float | None = None,
    min_value: float = 0.0,
    max_value: float = 100.0,
    bands: Sequence[ProgressBand] = (),
    suffix: str = "%",
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 320,
) -> PlotlyFigure:
    """Build a bounded target/progress gauge preserving explicit ``None`` state."""
    if current is None:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.TARGET_PROGRESS,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.ALL_VALUES_NULL,
                message="No current observation available for target gauge.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    trace = build_gauge_trace(
        title=title,
        value=float(current),
        max_value=float(max_value),
        target_value=target,
        suffix=suffix,
    )
    gauge_obj = trace.get("gauge")
    if isinstance(gauge_obj, dict):
        gauge_obj["axis"] = {"range": [float(min_value), float(max_value)]}
        if bands:
            steps_list: list[JsonValue] = [
                {
                    "range": [float(band.low), float(band.high)],
                    "color": semantic_color(band.role),
                }
                for band in bands
            ]
            gauge_obj["steps"] = steps_list

    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.TARGET_PROGRESS,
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


def build_target_bullet(
    *,
    visual_id: VisualId,
    title: str,
    current: float | None,
    target: float | None = None,
    max_value: float = 100.0,
    suffix: str = "%",
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 240,
) -> PlotlyFigure:
    """Build a compact horizontal bullet progress indicator."""
    if current is None:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.TARGET_PROGRESS,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.ALL_VALUES_NULL,
                message="No current observation available for target bullet.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    trace: JsonObject = build_gauge_trace(
        title=title,
        value=float(current),
        max_value=float(max_value),
        target_value=target,
        suffix=suffix,
    )
    gauge_obj = trace.get("gauge")
    if isinstance(gauge_obj, dict):
        gauge_obj["shape"] = "bullet"

    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.TARGET_PROGRESS,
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


__all__ = ["ProgressBand", "build_target_bullet", "build_target_gauge"]
