"""Semantic metric registry subpackage enforcing additivity and dimension safety.

Owns
----
- ``MetricAggregation``, ``MetricFormat``, ``MetricOrigin``, ``MetricSpec``, and
  ``MetricRegistry``.
- ``FOUNDATIONAL_METRICS``, ``ENRICHMENT_METRICS``, and ``DEFAULT_METRICS`` across
  Overview, Household, Wealth, FIRE, Investments, and Tax domains.
- Guardrails rejecting invalid ``SUM``/``AVG`` aggregations on non-additive ratios,
  rates, and balances.

Does not own
------------
- PFETL financial calculation methodology.
- Exhaustive column browsing (owned by Explorer raw catalog).
"""

from __future__ import annotations

from pfetl_analytics_studio.semantic.metrics.contracts import (
    MetricAggregation,
    MetricFormat,
    MetricOrigin,
    MetricSpec,
    make_metric,
)
from pfetl_analytics_studio.semantic.metrics.registry import (
    DEFAULT_METRICS,
    ENRICHMENT_METRICS,
    FOUNDATIONAL_METRICS,
    MetricRegistry,
)

__all__ = [
    "DEFAULT_METRICS",
    "ENRICHMENT_METRICS",
    "FOUNDATIONAL_METRICS",
    "MetricAggregation",
    "MetricFormat",
    "MetricOrigin",
    "MetricRegistry",
    "MetricSpec",
    "make_metric",
]
