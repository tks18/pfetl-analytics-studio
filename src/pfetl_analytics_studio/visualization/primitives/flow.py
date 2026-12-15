"""Sankey/alluvial flow primitives keyed by stable node identifiers.

Owns
----
- `FlowNode`, `FlowLink`, and `build_flow_sankey()`.

Does not own
------------
- Domain cashflow/lineage classification rules (`analytics/`).
"""

from __future__ import annotations

from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict, model_validator

from pfetl_analytics_studio.contracts import SurfaceId, VisualId
from pfetl_analytics_studio.visualization.contracts import (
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
    build_sankey_trace,
    compile_figure_spec,
    semantic_color,
)


class FlowNode(BaseModel):
    """Typed Sankey node identified by stable ``node_id`` rather than display label."""

    model_config = ConfigDict(frozen=True)

    node_id: str
    label: str
    color_role: SemanticColorRole = SemanticColorRole.PRIMARY_SERIES


class FlowLink(BaseModel):
    """Directed non-negative Sankey flow link referencing ``FlowNode.node_id``."""

    model_config = ConfigDict(frozen=True)

    source_id: str
    target_id: str
    value: float

    @model_validator(mode="after")
    def _validate_non_negative(self) -> FlowLink:
        if self.value < 0:
            raise ValueError("FlowLink 'value' must be non-negative.")
        return self


def build_flow_sankey(
    *,
    visual_id: VisualId,
    title: str,
    nodes: Sequence[FlowNode],
    links: Sequence[FlowLink],
    value_semantic: ValueSemantic = ValueSemantic.CURRENCY,
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a deterministic Sankey flow figure from stable node/link IDs."""
    id_to_idx = {node.node_id: idx for idx, node in enumerate(nodes)}
    valid_links = [
        link
        for link in links
        if link.value > 0 and link.source_id in id_to_idx and link.target_id in id_to_idx
    ]
    if not nodes or not valid_links:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.FLOW,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No positive flow links available.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    trace = build_sankey_trace(
        labels=[n.label for n in nodes],
        sources=[id_to_idx[link.source_id] for link in valid_links],
        targets=[id_to_idx[link.target_id] for link in valid_links],
        values=[float(link.value) for link in valid_links],
        node_colors=[semantic_color(n.color_role) for n in nodes],
    )
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.FLOW,
        title=title,
        subtitle=subtitle,
        payload={
            "data": [trace],
            "layout": build_base_layout(title=title, height=height, show_legend=False),
        },
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        value_semantics=(value_semantic,),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


__all__ = ["FlowLink", "FlowNode", "build_flow_sankey"]
