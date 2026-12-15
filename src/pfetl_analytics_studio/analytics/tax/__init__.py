"""Tax analytics domain: FY position, reconciliation, and tax events.

Owns
----
- `TaxAnalytics` facade service and tax snapshot/row DTOs.
- Subpackages for `position`, `reconciliation`, and `events`.

Does not own
------------
- Cross-domain coercion or capability probes (`analytics.shared`).
- NiceGUI tax page components (`pages/tax.py`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.tax.models import (
    TaxEventFilter,
    TaxEventRow,
    TaxEventsSnapshot,
    TaxFYParameters,
    TaxFYSummarySnapshot,
    TaxHarvestingSnapshot,
    TaxIncomeBreakdownRow,
    TaxIncomeBreakdownSnapshot,
    TaxReconciliationRow,
    TaxReconciliationSnapshot,
)
from pfetl_analytics_studio.analytics.tax.service import TaxAnalytics

__all__ = [
    "TaxAnalytics",
    "TaxEventFilter",
    "TaxEventRow",
    "TaxEventsSnapshot",
    "TaxFYParameters",
    "TaxFYSummarySnapshot",
    "TaxHarvestingSnapshot",
    "TaxIncomeBreakdownRow",
    "TaxIncomeBreakdownSnapshot",
    "TaxReconciliationRow",
    "TaxReconciliationSnapshot",
]
