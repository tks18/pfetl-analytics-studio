"""Wealth and net worth analytics service, DTOs, and query helpers.

Owns
----
- `WealthAnalytics` and wealth snapshot/breakdown DTOs (`WealthSummarySnapshot`,
  `AssetBreakdownSnapshot`, `NetWorthAttributionSnapshot`, `WealthMonthlyPoint`,
  `AssetGroupMixRow`, `CurrencyExposureRow`, `WealthAssetRow`).
- Wealth Gold SQL query helpers (`wealth.queries`).

Does not own
------------
- Cross-domain coercion or capability probes (`analytics.shared`).
- NiceGUI wealth page components (`pages/wealth.py`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.wealth.models import (
    AssetBreakdownSnapshot,
    AssetGroupMixRow,
    CurrencyExposureRow,
    NetWorthAttributionSnapshot,
    WealthAssetRow,
    WealthMonthlyPoint,
    WealthSummarySnapshot,
)
from pfetl_analytics_studio.analytics.wealth.service import WealthAnalytics

__all__ = [
    "AssetBreakdownSnapshot",
    "AssetGroupMixRow",
    "CurrencyExposureRow",
    "NetWorthAttributionSnapshot",
    "WealthAnalytics",
    "WealthAssetRow",
    "WealthMonthlyPoint",
    "WealthSummarySnapshot",
]
