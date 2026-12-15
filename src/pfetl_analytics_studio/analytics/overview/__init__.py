"""Overview cockpit analytics service, snapshots, and Gold query helpers.

Owns
----
- `OverviewService` and overview-specific chart/snapshot DTOs (`OverviewSnapshot`,
  `NetWorthPoint`, `CashflowPoint`, `PortfolioPoint`, `FirePoint`,
  `CategoryBreakupPoint`, `AssetClassPoint`, `WealthAssetSplitPoint`,
  `AttributionBridgeSummary`).
- Overview Gold SQL query helpers (`overview.queries`).

Does not own
------------
- Cross-domain coercion or capability probes (`analytics.shared`).
- NiceGUI widgets (`pages/overview.py`) or PDF/HTML report rendering (`reports/`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.overview.models import (
    AssetClassPoint,
    AttributionBridgeSummary,
    CashflowPoint,
    CategoryBreakupPoint,
    FirePoint,
    NetWorthPoint,
    OverviewSnapshot,
    PortfolioPoint,
    WealthAssetSplitPoint,
)
from pfetl_analytics_studio.analytics.overview.service import OverviewService

__all__ = [
    "AssetClassPoint",
    "AttributionBridgeSummary",
    "CashflowPoint",
    "CategoryBreakupPoint",
    "FirePoint",
    "NetWorthPoint",
    "OverviewService",
    "OverviewSnapshot",
    "PortfolioPoint",
    "WealthAssetSplitPoint",
]
