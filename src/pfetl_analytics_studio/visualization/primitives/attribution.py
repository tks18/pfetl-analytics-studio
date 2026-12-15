"""Attribution waterfall and bridge primitives with explicit step semantics.

Owns
----
- `WaterfallStepKind`, `AttributionStep`, and `build_attribution_waterfall()`.

Does not own
------------
- Domain net-worth attribution math (`analytics.wealth`).
"""

from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import SurfaceId, VisualId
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
    build_waterfall_trace,
    compile_figure_spec,
)


class WaterfallStepKind(StrEnum):
    """Semantic step role avoiding raw Plotly measure strings at domain call sites."""

    OPENING_TOTAL = "opening_total"
    POSITIVE_STEP = "positive_step"
    NEGATIVE_STEP = "negative_step"
    SUBTOTAL = "subtotal"
    CLOSING_TOTAL = "closing_total"


_MEASURE_MAP: dict[WaterfallStepKind, str] = {
    WaterfallStepKind.OPENING_TOTAL: "absolute",
    WaterfallStepKind.POSITIVE_STEP: "relative",
    WaterfallStepKind.NEGATIVE_STEP: "relative",
    WaterfallStepKind.SUBTOTAL: "total",
    WaterfallStepKind.CLOSING_TOTAL: "total",
}


class AttributionStep(BaseModel):
    """Single step in an opening-to-closing attribution waterfall."""

    model_config = ConfigDict(frozen=True)

    label: str
    value: float | None
    kind: WaterfallStepKind


def build_attribution_waterfall(
    *,
    visual_id: VisualId,
    title: str,
    steps: Sequence[AttributionStep],
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a deterministic waterfall attribution bridge preserving null semantics."""
    if not steps or all(s.value is None for s in steps):
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.ATTRIBUTION,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No attribution steps available.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    labels = [step.label for step in steps]
    values = [step.value for step in steps]
    measures = [_MEASURE_MAP[step.kind] for step in steps]

    trace = build_waterfall_trace(name=title, x=labels, y=values, measure=measures)
    layout = build_base_layout(title=title, height=height, x_categories=labels, show_legend=False)
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.ATTRIBUTION,
        title=title,
        subtitle=subtitle,
        payload={"data": [trace], "layout": layout},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


__all__ = ["AttributionStep", "WaterfallStepKind", "build_attribution_waterfall"]
