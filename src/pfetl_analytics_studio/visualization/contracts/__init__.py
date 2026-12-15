"""Framework-independent visualization contract models and adapters.

Owns
----
- `FigureSpec`, `EmptyVisualState`, `EmptyVisualReason`.
- `VisualFamily`, `SemanticColorRole`, `ValueSemantic`, `AxisSemantics`.
- `InteractionSpec`, `ClickAction`, `SelectionMode`, `ResetBehavior`.
- `TooltipSpec`, `TooltipFieldSpec`, and representative family contract adapters.

Does not own
------------
- Plotly rendering (`visualization.plotly`), NiceGUI widgets (`presentation.components`),
  or database readers.
"""

from __future__ import annotations

from pfetl_analytics_studio.visualization.contracts.adapters import (
    adapt_payload_to_figure_spec,
    build_attribution_figure_spec,
    build_flow_figure_spec,
    build_hierarchy_figure_spec,
    build_risk_reward_figure_spec,
    build_target_progress_figure_spec,
    build_trend_figure_spec,
)
from pfetl_analytics_studio.visualization.contracts.figure import (
    EmptyVisualReason,
    EmptyVisualState,
    FigureSpec,
)
from pfetl_analytics_studio.visualization.contracts.interaction import (
    ClickAction,
    InteractionSpec,
    ResetBehavior,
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
