"""Reconciliation bridge, difference waterfall, and matched/unmatched comparison primitives.

Owns
----
- `ReconciliationDeltaRow`, `build_reconciliation_bridge()`,
  and `build_matched_unmatched_comparison()`.

Does not own
------------
- Tax/realized lot reconciliation business logic (`analytics.tax` / `analytics.investments`).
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
    build_waterfall_trace,
    compile_figure_spec,
)


class ReconciliationDeltaRow(BaseModel):
    """Single reconciliation bucket comparing expected/reported vs matched/observed amounts."""

    model_config = ConfigDict(frozen=True)

    label: str
    expected_amount: float | None
    observed_amount: float | None


def build_reconciliation_bridge(
    *,
    visual_id: VisualId,
    title: str,
    opening_label: str,
    opening_value: float | None,
    adjustments: Sequence[tuple[str, float | None]],
    closing_label: str,
    closing_value: float | None,
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a reconciliation difference waterfall connecting opening to closing totals."""
    if opening_value is None and closing_value is None and not adjustments:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.RECONCILIATION,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No reconciliation bridge figures available.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    labels = [opening_label, *[lbl for lbl, _ in adjustments], closing_label]
    values = [opening_value, *[val for _, val in adjustments], closing_value]
    measures = ["absolute", *["relative" for _ in adjustments], "total"]

    trace = build_waterfall_trace(name=title, x=labels, y=values, measure=measures)
    layout = build_base_layout(title=title, height=height, x_categories=labels, show_legend=False)
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.RECONCILIATION,
        title=title,
        subtitle=subtitle,
        payload={"data": [trace], "layout": layout},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


def build_matched_unmatched_comparison(
    *,
    visual_id: VisualId,
    title: str,
    rows: Sequence[ReconciliationDeltaRow],
    expected_label: str = "Expected / Reported",
    observed_label: str = "Matched / Observed",
    subtitle: str = "",
    source_surfaces: tuple[SurfaceId, ...] = (),
    tooltip: TooltipSpec | None = None,
    interaction: InteractionSpec | None = None,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Build a grouped comparison highlighting matched vs unmatched/expected buckets."""
    if not rows:
        spec = FigureSpec(
            visual_id=visual_id,
            family=VisualFamily.RECONCILIATION,
            title=title,
            subtitle=subtitle,
            source_surfaces=source_surfaces,
            empty_state=EmptyVisualState(
                reason=EmptyVisualReason.NO_OBSERVATIONS,
                message="No reconciliation rows available.",
            ),
        )
        return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)

    labels = [row.label for row in rows]
    traces: list[JsonValue] = [
        build_bar_trace(
            name=expected_label,
            x=labels,
            y=[row.expected_amount for row in rows],
            role=SemanticColorRole.BENCHMARK,
        ),
        build_bar_trace(
            name=observed_label,
            x=labels,
            y=[row.observed_amount for row in rows],
            role=SemanticColorRole.ACTUAL,
        ),
    ]
    layout = build_base_layout(title=title, height=height, x_categories=labels, barmode="group")
    spec = FigureSpec(
        visual_id=visual_id,
        family=VisualFamily.RECONCILIATION,
        title=title,
        subtitle=subtitle,
        payload={"data": traces, "layout": layout},
        interaction=interaction or InteractionSpec(),
        tooltip=tooltip or TooltipSpec(),
        source_surfaces=source_surfaces,
    )
    return compile_figure_spec(spec, interaction_mode=interaction_mode, height=height)


__all__ = [
    "ReconciliationDeltaRow",
    "build_matched_unmatched_comparison",
    "build_reconciliation_bridge",
]
