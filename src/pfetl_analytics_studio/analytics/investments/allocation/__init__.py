"""Investment portfolio allocation, holdings, and KPI queries.

Owns
----
- Gold SQL queries for portfolio header, holdings, allocation dimensions, instrument detail,
  and portfolio headline KPIs.

Does not own
------------
- Investment service orchestration (`analytics.investments.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.investments.allocation.queries import (
    build_investment_kpis,
    query_allocation,
    query_instrument_detail,
    query_portfolio_header,
    query_portfolio_holdings,
)

__all__ = [
    "build_investment_kpis",
    "query_allocation",
    "query_instrument_detail",
    "query_portfolio_header",
    "query_portfolio_holdings",
]
