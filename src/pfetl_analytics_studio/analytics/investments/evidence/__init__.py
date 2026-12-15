"""Trade lineage and market evidence queries.

Owns
----
- Gold & Silver SQL queries for trade lineage traces and market/benchmark/FX observations.

Does not own
------------
- Investment service orchestration (`analytics.investments.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.investments.evidence.queries import (
    query_market_evidence,
    query_trace_lineage,
)

__all__ = [
    "query_market_evidence",
    "query_trace_lineage",
]
