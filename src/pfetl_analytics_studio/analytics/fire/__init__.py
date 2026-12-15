"""Financial Independence and Retire Early (FIRE) analytics service and DTOs.

Owns
----
- `FireAnalytics` and FIRE snapshot DTOs (`FireSummarySnapshot`,
  `SimulationHistorySnapshot`, `FireMonthlyPoint`, `SimulationRunRecord`).
- FIRE Gold & Control Plane query helpers (`fire.queries`).

Does not own
------------
- Cross-domain coercion or capability probes (`analytics.shared`).
- NiceGUI FIRE page components (`pages/fire.py`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.fire.models import (
    FireMonthlyPoint,
    FireSummarySnapshot,
    SimulationHistorySnapshot,
    SimulationRunRecord,
)
from pfetl_analytics_studio.analytics.fire.service import FireAnalytics

__all__ = [
    "FireAnalytics",
    "FireMonthlyPoint",
    "FireSummarySnapshot",
    "SimulationHistorySnapshot",
    "SimulationRunRecord",
]
