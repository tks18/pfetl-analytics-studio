"""Investment tax-lot queries and streaming row iterators.

Owns
----
- Silver SQL queries for closing-date resolution, lot summaries, KPIs, paging,
  CSV streaming, and lot detail inspection.

Does not own
------------
- Investment service orchestration (`analytics.investments.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.investments.lots.queries import (
    query_lot_detail,
    query_lot_rows,
    query_lot_summary_and_kpis,
    resolve_lot_closing_date,
    stream_lot_rows,
)

__all__ = [
    "query_lot_detail",
    "query_lot_rows",
    "query_lot_summary_and_kpis",
    "resolve_lot_closing_date",
    "stream_lot_rows",
]
