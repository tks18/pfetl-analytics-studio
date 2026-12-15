"""Hierarchy sunburst and treemap primitives with explicit node/parent validation.

Owns
----
- `HierarchyNode`, `build_hierarchy_sunburst()`, and `build_hierarchy_treemap()`.

Does not own
------------
- Domain asset taxonomy or SQL queries.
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
    build_base_layout,
    build_sunburst_trace,
    build_treemap_trace,
    compile_figure_spec,
    semantic_color,
)


class HierarchyNode(BaseModel):
    """Explicitly keyed hierarchical node with parent reference and non-negative value."""

    model_config = ConfigDict(frozen=True)

    node_id: str
    parent_id: str = ""
    label: str
    value: float
    color_role: SemanticColorRole | None = None
    share: float | None = None


def _validate_hierarchy(nodes: Sequence[HierarchyNode]) -> list[HierarchyNode]:
    """Validate parent references and sort children deterministically."""
    node_ids = {n.node_id for n in nodes}
    for node in nodes:
        if node.parent_id and node.parent_id not in node_ids:
            raise ValueError(
                f"HierarchyNode '{node.node_id}' references unknown parent_id '{node.parent_id}'."
            )
    return [n for n in nodes if n.value > 0]


def _build_hierarchy_figure(
    *,
    kind: str,
    visual_id: VisualId,
    title: str,
    nodes: Sequence[HierarchyNode],
    subtitle: str,
    source_surfaces: tuple[SurfaceId, ...],
    tooltip: TooltipSpec | None,
    interaction: InteractionSpec | None,
    interaction_mode: ChartInteractionMode,
    height: int,
) -> PlotlyFigure:
    valid = _validate_hierarchy(nodes)
    if not valid:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.HIERARCHY,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No positive hierarchy nodes available.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    ids = [n.node_id for n in valid]
    parents = [n.parent_id for n in valid]
    labels = [n.label for n in valid]
    values = [float(n.value) for n in valid]

    trace = (
        build_treemap_trace(labels=labels, parents=parents, values=values)
        if kind == "treemap"
        else build_sunburst_trace(labels=labels, parents=parents, values=values)
    )
    trace["ids"] = list[JsonValue](ids)
    if any(n.color_role is not None for n in valid):
        trace["marker"] = {
            "colors": list[JsonValue](
                [semantic_color(n.color_role or SemanticColorRole.PRIMARY_SERIES) for n in valid]
            )
        }

    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.HIERARCHY,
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


def build_hierarchy_sunburst(
    *,
    visual_id: VisualId,
    title: str,
    nodes: Sequence[HierarchyNode],
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 360,
) -> PlotlyFigure:
    """Build a validated sunburst hierarchy figure."""
    return _build_hierarchy_figure(
        kind="sunburst",
        visual_id=visual_id,
        title=title,
        nodes=nodes,
        subtitle=subtitle,
        source_surfaces=source_surfaces,
        tooltip=tooltip,
        interaction=interaction,
        interaction_mode=interaction_mode,
        height=height,
    )


def build_hierarchy_treemap(
    *,
    visual_id: VisualId,
    title: str,
    nodes: Sequence[HierarchyNode],
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 360,
) -> PlotlyFigure:
    """Build a validated treemap hierarchy figure."""
    return _build_hierarchy_figure(
        kind="treemap",
        visual_id=visual_id,
        title=title,
        nodes=nodes,
        subtitle=subtitle,
        source_surfaces=source_surfaces,
        tooltip=tooltip,
        interaction=interaction,
        interaction_mode=interaction_mode,
        height=height,
    )


__all__ = [
    "HierarchyNode",
    "build_hierarchy_sunburst",
    "build_hierarchy_treemap",
]
