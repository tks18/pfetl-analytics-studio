"""Quadrant and bubble scatter risk/reward primitives.

Owns
----
- `QuadrantPoint` and `build_risk_quadrant()` with explicit reference lines and quadrant labels.

Does not own
------------
- Domain risk/alpha definitions (`analytics.investments` / `analytics.wealth`).
"""

from __future__ import annotations

from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import JsonObject, JsonValue, SurfaceId, VisualId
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
    build_base_layout,
    build_semantic_annotation,
    compile_figure_spec,
    semantic_color,
)


class QuadrantPoint(BaseModel):
    """Single observation in a 2D risk/reward or concentration scatter."""

    model_config = ConfigDict(frozen=True)

    label: str
    x: float
    y: float
    size: float | None = None
    rank: int | None = None
    color_role: SemanticColorRole = SemanticColorRole.PRIMARY_SERIES


def build_risk_quadrant(
    *,
    visual_id: VisualId,
    title: str,
    points: Sequence[QuadrantPoint],
    x_reference: float | None = None,
    y_reference: float | None = None,
    quadrant_labels: tuple[str, str, str, str] | None = None,
    x_axis: AxisSemantics | None = None,
    y_axis: AxisSemantics | None = None,
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 360,
) -> PlotlyFigure:
    """Build a quadrant or bubble scatter without hard-coding direction assumptions."""
    if not points:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.RISK_REWARD,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No risk/reward points available.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    sizes: list[JsonValue] = [
        max(8.0, float(p.size)) if p.size is not None else 11.0 for p in points
    ]
    trace: JsonObject = {
        "type": "scatter",
        "mode": "markers+text",
        "name": title,
        "x": list[JsonValue]([float(p.x) for p in points]),
        "y": list[JsonValue]([float(p.y) for p in points]),
        "text": list[JsonValue]([p.label for p in points]),
        "textposition": "top center",
        "marker": {
            "size": sizes,
            "color": list[JsonValue]([semantic_color(p.color_role) for p in points]),
            "line": {"width": 1, "color": semantic_color(SemanticColorRole.NEUTRAL)},
        },
    }

    layout = build_base_layout(
        title=title,
        height=height,
        x_axis=x_axis or AxisSemantics(value_semantic=ValueSemantic.PERCENT),
        y_axis=y_axis or AxisSemantics(value_semantic=ValueSemantic.PERCENT),
        show_legend=False,
    )

    shapes: list[JsonValue] = []
    if x_reference is not None:
        shapes.append(
            {
                "type": "line",
                "xref": "x",
                "yref": "paper",
                "x0": float(x_reference),
                "x1": float(x_reference),
                "y0": 0,
                "y1": 1,
                "line": {
                    "color": semantic_color(SemanticColorRole.BENCHMARK),
                    "dash": "dash",
                    "width": 1.2,
                },
            }
        )
    if y_reference is not None:
        shapes.append(
            {
                "type": "line",
                "xref": "paper",
                "yref": "y",
                "x0": 0,
                "x1": 1,
                "y0": float(y_reference),
                "y1": float(y_reference),
                "line": {
                    "color": semantic_color(SemanticColorRole.BENCHMARK),
                    "dash": "dash",
                    "width": 1.2,
                },
            }
        )
    if shapes:
        layout["shapes"] = shapes

    if quadrant_labels is not None:
        top_left, top_right, bottom_left, bottom_right = quadrant_labels
        layout["annotations"] = [
            build_semantic_annotation(top_left, role=SemanticColorRole.NEUTRAL, x=0.04, y=0.96),
            build_semantic_annotation(top_right, role=SemanticColorRole.NEUTRAL, x=0.96, y=0.96),
            build_semantic_annotation(bottom_left, role=SemanticColorRole.NEUTRAL, x=0.04, y=0.04),
            build_semantic_annotation(bottom_right, role=SemanticColorRole.NEUTRAL, x=0.96, y=0.04),
        ]

    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.RISK_REWARD,
        title=title,
        subtitle=subtitle,
        payload={"data": [trace], "layout": layout},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        x_axis=x_axis,
        y_axis=y_axis,
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


__all__ = ["QuadrantPoint", "build_risk_quadrant"]
