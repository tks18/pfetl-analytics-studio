"""Tax event stream queries.

Owns
----
- Silver SQL queries for filtered tax event rows.

Does not own
------------
- Tax service orchestration (`analytics.tax.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.tax.events.queries import query_tax_events

__all__ = [
    "query_tax_events",
]
