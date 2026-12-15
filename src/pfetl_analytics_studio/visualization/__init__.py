"""Framework-independent visualization contracts and typed Plotly adapter.

Owns
----
- Typed visualization contracts (`visualization.contracts`).
- Typed Plotly adapter, tokens, formatters, layout, and static export (`visualization.plotly`).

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
from pfetl_analytics_studio.visualization.plotly import (
    PlotlyFigure,
    StaticExportError,
    compile_figure_spec,
    compile_interaction_metadata,
    export_figure_bytes,
)

__all__ = [
    "AxisSemantics",
    "ClickAction",
    "EmptyVisualReason",
    "EmptyVisualState",
    "FigureSpec",
    "InteractionSpec",
    "PlotlyFigure",
    "ResetBehavior",
    "SelectionMode",
    "SemanticColorRole",
    "StaticExportError",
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
    "compile_figure_spec",
    "compile_interaction_metadata",
    "export_figure_bytes",
]
