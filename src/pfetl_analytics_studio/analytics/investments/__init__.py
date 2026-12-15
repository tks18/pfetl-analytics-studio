"""Investments analytics domain: allocation, performance, risk, lots, realized, and evidence.

Owns
----
- `InvestmentAnalytics` facade service and all investment DTOs.
- Subpackages for `allocation`, `performance`, `risk`, `lots`, `realized`, and `evidence`.

Does not own
------------
- Cross-domain coercion or capability probes (`analytics.shared`).
- NiceGUI investments pages (`pages/investments.py`, `pages/investments_evidence.py`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.investments.models import (
    AllocationDimension,
    AllocationRow,
    AllocationSnapshot,
    BenchmarkObservationPoint,
    ConcentrationSummary,
    FxExposureRow,
    FxObservationPoint,
    InstrumentDetailSnapshot,
    InvestmentHoldingRow,
    InvestmentPerformanceSnapshot,
    InvestmentPortfolioSnapshot,
    LotDetailSection,
    LotDetailSnapshot,
    LotFilter,
    LotKpiSummary,
    LotPageSnapshot,
    LotSummaryRow,
    MarketEvidenceSnapshot,
    MarketObservationPoint,
    PerformanceHistoryPoint,
    RealizedEventFilter,
    RealizedEventRow,
    RealizedReconciliationSnapshot,
    ReconciliationEventRow,
    ReconciliationGroupRow,
    TradeLineageTrace,
)
from pfetl_analytics_studio.analytics.investments.service import InvestmentAnalytics

__all__ = [
    "AllocationDimension",
    "AllocationRow",
    "AllocationSnapshot",
    "BenchmarkObservationPoint",
    "ConcentrationSummary",
    "FxExposureRow",
    "FxObservationPoint",
    "InstrumentDetailSnapshot",
    "InvestmentAnalytics",
    "InvestmentHoldingRow",
    "InvestmentPerformanceSnapshot",
    "InvestmentPortfolioSnapshot",
    "LotDetailSection",
    "LotDetailSnapshot",
    "LotFilter",
    "LotKpiSummary",
    "LotPageSnapshot",
    "LotSummaryRow",
    "MarketEvidenceSnapshot",
    "MarketObservationPoint",
    "PerformanceHistoryPoint",
    "RealizedEventFilter",
    "RealizedEventRow",
    "RealizedReconciliationSnapshot",
    "ReconciliationEventRow",
    "ReconciliationGroupRow",
    "TradeLineageTrace",
]
