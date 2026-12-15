"""Framework-independent visualization contracts and visual builders.

Owns
----
- Typed visualization contracts (`visualization.contracts`).

Does not own
------------
- NiceGUI widgets (`presentation/`), persistence, or warehouse database readers.
"""

from __future__ import annotations

from pfetl_analytics_studio.visualization.contracts import (
    AxisSemantics,
    ClickAction,
    EmptyVisualReason,
    EmptyVisualState,
    FigureSpec,
    InteractionSpec,
    ResetBehavior,
    SelectionMode,
    SemanticColorRole,
    TooltipFieldSpec,
    TooltipSpec,
    ValueSemantic,
    VisualFamily,
    adapt_payload_to_figure_spec,
    build_attribution_figure_spec,
    build_flow_figure_spec,
    build_hierarchy_figure_spec,
    build_risk_reward_figure_spec,
    build_target_progress_figure_spec,
    build_trend_figure_spec,
)

__all__ = [
    "AxisSemantics",
    "ClickAction",
    "EmptyVisualReason",
    "EmptyVisualState",
    "FigureSpec",
    "InteractionSpec",
    "ResetBehavior",
    "SelectionMode",
    "SemanticColorRole",
    "TooltipFieldSpec",
    "TooltipSpec",
    "ValueSemantic",
    "VisualFamily",
    "adapt_payload_to_figure_spec",
    "build_attribution_figure_spec",
    "build_flow_figure_spec",
    "build_hierarchy_figure_spec",
    "build_risk_reward_figure_spec",
    "build_target_progress_figure_spec",
    "build_trend_figure_spec",
]
