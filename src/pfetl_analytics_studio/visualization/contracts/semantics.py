"""Semantic visual families, color roles, value semantics, and axis metadata.

Owns
----
- Closed `VisualFamily`, `SemanticColorRole`, and `ValueSemantic` enums.
- `AxisSemantics` value model describing semantic axis intent without Plotly types.

Does not own
------------
- Concrete hex/RGB color palettes or Plotly layout dictionaries.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class VisualFamily(StrEnum):
    """Closed semantic taxonomy of analytical visualization families."""

    TREND = "trend"
    COMPARISON = "comparison"
    COMPOSITION = "composition"
    HIERARCHY = "hierarchy"
    FLOW = "flow"
    ATTRIBUTION = "attribution"
    DISTRIBUTION = "distribution"
    RELATIONSHIP = "relationship"
    RISK_REWARD = "risk_reward"
    UNCERTAINTY = "uncertainty"
    TEMPORAL_DENSITY = "temporal_density"
    TARGET_PROGRESS = "target_progress"
    RECONCILIATION = "reconciliation"
    LIFECYCLE = "lifecycle"
    PROVENANCE = "provenance"


class SemanticColorRole(StrEnum):
    """Framework-neutral semantic color roles resolved later by theme adapters."""

    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    BENCHMARK = "benchmark"
    TARGET = "target"
    ACTUAL = "actual"
    FORECAST = "forecast"
    WARNING = "warning"
    INCOMPLETE = "incomplete"
    PRIMARY_SERIES = "primary_series"
    COMPARISON_SERIES = "comparison_series"


class ValueSemantic(StrEnum):
    """Semantic value/axis units guiding deterministic formatting across UI and reports."""

    CURRENCY = "currency"
    PERCENT = "percent"
    RATIO = "ratio"
    COUNT = "count"
    MONTHS = "months"
    DATE = "date"
    CATEGORY = "category"


class AxisSemantics(BaseModel):
    """Semantic axis description without Plotly layout coupling."""

    model_config = ConfigDict(frozen=True)

    title: str = ""
    value_semantic: ValueSemantic = ValueSemantic.CATEGORY
    unit_suffix: str = ""
    include_zero: bool = False


__all__ = [
    "AxisSemantics",
    "SemanticColorRole",
    "ValueSemantic",
    "VisualFamily",
]
