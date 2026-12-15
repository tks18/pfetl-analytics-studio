"""Investment portfolio performance trajectory and KPI queries.

Owns
----
- Gold SQL queries for portfolio XIRR/benchmark history and performance KPIs.

Does not own
------------
- Investment service orchestration (`analytics.investments.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.investments.performance.queries import (
    build_performance_kpis,
    query_portfolio_performance_history,
)

__all__ = [
    "build_performance_kpis",
    "query_portfolio_performance_history",
]
