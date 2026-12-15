"""Tax reconciliation queries.

Owns
----
- Gold SQL queries for tax reconciliation rows.

Does not own
------------
- Tax service orchestration (`analytics.tax.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.tax.reconciliation.queries import (
    query_tax_reconciliation,
)

__all__ = [
    "query_tax_reconciliation",
]
