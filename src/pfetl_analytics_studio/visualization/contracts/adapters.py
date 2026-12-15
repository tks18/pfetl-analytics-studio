"""Representative contract adapters across six semantic visualization families.

Owns
----
- `adapt_payload_to_figure_spec()` narrowing legacy figure mappings into typed `FigureSpec`.
- Representative six-family contract builders (`trend`, `attribution`, `flow`, `hierarchy`,
  `target_progress`, `risk_reward`) proving contract generality across visual families.

Does not own
------------
- NiceGUI rendering, theme CSS, or direct Plotly trace compilation.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from pfetl_analytics_studio.contracts import JsonObject, SurfaceId, VisualId
from pfetl_analytics_studio.contracts.narrowing import narrow_json_object
from pfetl_analytics_studio.visualization.contracts.figure import (
    EmptyVisualReason,
    EmptyVisualState,
    FigureSpec,
)
from pfetl_analytics_studio.visualization.contracts.interaction import (
    ClickAction,
    InteractionSpec,
    SelectionMode,
)
from pfetl_analytics_studio.visualization.contracts.semantics import (
    AxisSemantics,
    SemanticColorRole,
    ValueSemantic,
    VisualFamily,
)
from pfetl_analytics_studio.visualization.contracts.tooltip import (
    TooltipFieldSpec,
    TooltipSpec,
)


def adapt_payload_to_figure_spec(
    *,
    visual_id: VisualId,
    family: VisualFamily,
    raw_payload: Mapping[object, object] | None,
    title: str = "",
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    value_semantics: tuple[ValueSemantic, ...] = (),
    color_roles: tuple[SemanticColorRole, ...] = (),
    x_axis: AxisSemantics | None = None,
    y_axis: AxisSemantics | None = None,
    interaction: InteractionSpec | None = None,
    tooltip: TooltipSpec | None = None,
    empty_reason: EmptyVisualReason = EmptyVisualReason.NO_OBSERVATIONS,
    empty_message: str = "No observations available for the selected horizon.",
) -> FigureSpec:
    """Adapt an untyped or legacy figure dictionary into a validated ``FigureSpec``."""
    if raw_payload is None or len(raw_payload) == 0:
        return FigureSpec(
            visual_id=visual_id,
            family=family,
            title=title,
            subtitle=subtitle,
            interaction=interaction or InteractionSpec(),
            tooltip=tooltip or TooltipSpec(),
            value_semantics=value_semantics,
            x_axis=x_axis,
            y_axis=y_axis,
            color_roles=color_roles,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(reason=empty_reason, message=empty_message),
        )
    narrowed: JsonObject = narrow_json_object(dict(raw_payload))
    return FigureSpec(
        visual_id=visual_id,
        family=family,
        title=title,
        subtitle=subtitle,
        payload=narrowed,
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        value_semantics=value_semantics,
        x_axis=x_axis,
        y_axis=y_axis,
        color_roles=color_roles,
        source_surfaces=source_surfaces,
    )


def build_trend_figure_spec(
    *,
    visual_id: VisualId,
    title: str,
    dates: Sequence[str],
    values: Sequence[float],
    source_surfaces: tuple[SurfaceId, ...],
) -> FigureSpec:
    """Build a representative ``VisualFamily.TREND`` contract."""
    payload: Mapping[object, object] | None = (
        {
            "data": [
                {"type": "scatter", "mode": "lines+markers", "x": list(dates), "y": list(values)}
            ],
            "layout": {"title": title},
        }
        if dates and values
        else None
    )
    return adapt_payload_to_figure_spec(
        visual_id=visual_id,
        family=VisualFamily.TREND,
        raw_payload=payload,
        title=title,
        source_surfaces=source_surfaces,
        value_semantics=(ValueSemantic.DATE, ValueSemantic.CURRENCY),
        color_roles=(SemanticColorRole.PRIMARY_SERIES, SemanticColorRole.ACTUAL),
        x_axis=AxisSemantics(title="Month", value_semantic=ValueSemantic.DATE),
        y_axis=AxisSemantics(title="Amount", value_semantic=ValueSemantic.CURRENCY),
        tooltip=TooltipSpec(
            fields=(
                TooltipFieldSpec(
                    key="date", label="Period", value_key="x", semantic=ValueSemantic.DATE
                ),
                TooltipFieldSpec(
                    key="value", label="Value", value_key="y", semantic=ValueSemantic.CURRENCY
                ),
            )
        ),
    )


def build_attribution_figure_spec(
    *,
    visual_id: VisualId,
    title: str,
    steps: Sequence[tuple[str, float]],
    source_surfaces: tuple[SurfaceId, ...],
) -> FigureSpec:
    """Build a representative ``VisualFamily.ATTRIBUTION`` (waterfall) contract."""
    payload: Mapping[object, object] | None = (
        {
            "data": [
                {
                    "type": "waterfall",
                    "x": [lbl for lbl, _ in steps],
                    "y": [val for _, val in steps],
                }
            ],
            "layout": {"title": title},
        }
        if steps
        else None
    )
    return adapt_payload_to_figure_spec(
        visual_id=visual_id,
        family=VisualFamily.ATTRIBUTION,
        raw_payload=payload,
        title=title,
        source_surfaces=source_surfaces,
        value_semantics=(ValueSemantic.CATEGORY, ValueSemantic.CURRENCY),
        color_roles=(SemanticColorRole.POSITIVE, SemanticColorRole.NEGATIVE),
    )


def build_flow_figure_spec(
    *,
    visual_id: VisualId,
    title: str,
    labels: Sequence[str],
    sources: Sequence[int],
    targets: Sequence[int],
    values: Sequence[float],
    source_surfaces: tuple[SurfaceId, ...],
) -> FigureSpec:
    """Build a representative ``VisualFamily.FLOW`` (Sankey) contract."""
    payload: Mapping[object, object] | None = (
        {
            "data": [
                {
                    "type": "sankey",
                    "node": {"label": list(labels)},
                    "link": {
                        "source": list(sources),
                        "target": list(targets),
                        "value": list(values),
                    },
                }
            ],
            "layout": {"title": title},
        }
        if labels and values
        else None
    )
    return adapt_payload_to_figure_spec(
        visual_id=visual_id,
        family=VisualFamily.FLOW,
        raw_payload=payload,
        title=title,
        source_surfaces=source_surfaces,
        value_semantics=(ValueSemantic.CATEGORY, ValueSemantic.CURRENCY),
        color_roles=(SemanticColorRole.PRIMARY_SERIES, SemanticColorRole.NEUTRAL),
    )


def build_hierarchy_figure_spec(
    *,
    visual_id: VisualId,
    title: str,
    labels: Sequence[str],
    parents: Sequence[str],
    values: Sequence[float],
    source_surfaces: tuple[SurfaceId, ...],
) -> FigureSpec:
    """Build a representative ``VisualFamily.HIERARCHY`` (sunburst) contract."""
    payload: Mapping[object, object] | None = (
        {
            "data": [
                {
                    "type": "sunburst",
                    "labels": list(labels),
                    "parents": list(parents),
                    "values": list(values),
                }
            ],
            "layout": {"title": title},
        }
        if labels and values
        else None
    )
    return adapt_payload_to_figure_spec(
        visual_id=visual_id,
        family=VisualFamily.HIERARCHY,
        raw_payload=payload,
        title=title,
        source_surfaces=source_surfaces,
        value_semantics=(ValueSemantic.CATEGORY, ValueSemantic.CURRENCY),
        interaction=InteractionSpec(
            selection_mode=SelectionMode.SINGLE,
            click_action=ClickAction.DRILL,
            drill_target="allocation_detail",
            semantic_key="label",
        ),
    )


def build_target_progress_figure_spec(
    *,
    visual_id: VisualId,
    title: str,
    actual: float | None,
    target: float,
    source_surfaces: tuple[SurfaceId, ...],
) -> FigureSpec:
    """Build a representative ``VisualFamily.TARGET_PROGRESS`` (gauge) contract."""
    payload: Mapping[object, object] | None = (
        {
            "data": [{"type": "indicator", "mode": "gauge+number", "value": actual}],
            "layout": {"title": title},
        }
        if actual is not None
        else None
    )
    return adapt_payload_to_figure_spec(
        visual_id=visual_id,
        family=VisualFamily.TARGET_PROGRESS,
        raw_payload=payload,
        title=title,
        source_surfaces=source_surfaces,
        value_semantics=(ValueSemantic.PERCENT,),
        color_roles=(SemanticColorRole.ACTUAL, SemanticColorRole.TARGET),
        empty_reason=EmptyVisualReason.ALL_VALUES_NULL,
        empty_message=f"Target {target:.1f}% has no non-null observation.",
    )


def build_risk_reward_figure_spec(
    *,
    visual_id: VisualId,
    title: str,
    labels: Sequence[str],
    risks: Sequence[float],
    returns: Sequence[float],
    source_surfaces: tuple[SurfaceId, ...],
) -> FigureSpec:
    """Build a representative ``VisualFamily.RISK_REWARD`` (quadrant) contract."""
    payload: Mapping[object, object] | None = (
        {
            "data": [
                {
                    "type": "scatter",
                    "mode": "markers",
                    "text": list(labels),
                    "x": list(risks),
                    "y": list(returns),
                }
            ],
            "layout": {"title": title},
        }
        if labels and risks and returns
        else None
    )
    return adapt_payload_to_figure_spec(
        visual_id=visual_id,
        family=VisualFamily.RISK_REWARD,
        raw_payload=payload,
        title=title,
        source_surfaces=source_surfaces,
        value_semantics=(ValueSemantic.PERCENT, ValueSemantic.RATIO),
        color_roles=(SemanticColorRole.PRIMARY_SERIES, SemanticColorRole.BENCHMARK),
    )


__all__ = [
    "adapt_payload_to_figure_spec",
    "build_attribution_figure_spec",
    "build_flow_figure_spec",
    "build_hierarchy_figure_spec",
    "build_risk_reward_figure_spec",
    "build_target_progress_figure_spec",
    "build_trend_figure_spec",
]
