"""Reusable analytical visualization primitives built over `FigureSpec` and `PlotlyFigure`.

Owns
----
- Confirmed-consumer primitive builders for `trend`, `comparison`, `composition`,
  `hierarchy`, `flow`, `attribution`, `risk/reward`, `temporal density`,
  `target/progress`, and `reconciliation`.

Does not own
------------
- Domain-specific analytics DTO interpretation, SQL queries, or NiceGUI widgets.
- Deferred distribution/uncertainty/lifecycle primitives prior to their first consumer.
"""

from __future__ import annotations

from pfetl_analytics_studio.visualization.primitives.attribution import (
    AttributionStep,
    WaterfallStepKind,
    build_attribution_waterfall,
)
from pfetl_analytics_studio.visualization.primitives.comparison import (
    ComparisonBarSeriesSpec,
    LollipopItem,
    build_grouped_comparison_bars,
    build_ranked_lollipop,
)
from pfetl_analytics_studio.visualization.primitives.composition import (
    CompositionSeriesSpec,
    build_composition_donut,
    build_stacked_composition,
)
from pfetl_analytics_studio.visualization.primitives.density import (
    DensityMatrix,
    build_temporal_heatmap,
)
from pfetl_analytics_studio.visualization.primitives.flow import (
    FlowLink,
    FlowNode,
    build_flow_sankey,
)
from pfetl_analytics_studio.visualization.primitives.hierarchy import (
    HierarchyNode,
    build_hierarchy_sunburst,
    build_hierarchy_treemap,
)
from pfetl_analytics_studio.visualization.primitives.reconciliation import (
    ReconciliationDeltaRow,
    build_matched_unmatched_comparison,
    build_reconciliation_bridge,
)
from pfetl_analytics_studio.visualization.primitives.risk import (
    QuadrantPoint,
    build_risk_quadrant,
)
from pfetl_analytics_studio.visualization.primitives.target import (
    ProgressBand,
    build_target_bullet,
    build_target_gauge,
)
from pfetl_analytics_studio.visualization.primitives.trend import (
    ReferenceBandSpec,
    TrendSeriesSpec,
    build_trend_area,
    build_trend_lines,
)

__all__ = [
    "AttributionStep",
    "ComparisonBarSeriesSpec",
    "CompositionSeriesSpec",
    "DensityMatrix",
    "FlowLink",
    "FlowNode",
    "HierarchyNode",
    "LollipopItem",
    "ProgressBand",
    "QuadrantPoint",
    "ReconciliationDeltaRow",
    "ReferenceBandSpec",
    "TrendSeriesSpec",
    "WaterfallStepKind",
    "build_attribution_waterfall",
    "build_composition_donut",
    "build_flow_sankey",
    "build_grouped_comparison_bars",
    "build_hierarchy_sunburst",
    "build_hierarchy_treemap",
    "build_matched_unmatched_comparison",
    "build_ranked_lollipop",
    "build_reconciliation_bridge",
    "build_risk_quadrant",
    "build_stacked_composition",
    "build_target_bullet",
    "build_target_gauge",
    "build_temporal_heatmap",
    "build_trend_area",
    "build_trend_lines",
]
