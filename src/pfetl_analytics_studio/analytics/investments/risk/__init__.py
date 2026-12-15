"""Investment FX and portfolio risk exposure queries.

Owns
----
- Gold SQL queries for currency/FX exposure breakdown.

Does not own
------------
- Investment service orchestration (`analytics.investments.service`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.investments.risk.queries import (
    query_fx_exposure,
)

__all__ = [
    "query_fx_exposure",
]
