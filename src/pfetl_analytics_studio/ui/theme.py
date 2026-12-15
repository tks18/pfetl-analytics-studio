"""Compatibility theme palette and `apply_studio_theme()` delegating to design_system.

Owns
----
- `StudioColor`, `CHART_SERIES_COLORS`, `ChartColorRole`, and `CHART_ROLE_COLORS`
  compatibility symbols for unmigrated `ui/` and `reports/` callers.
- `apply_studio_theme()` delegating to `presentation.design_system.apply_design_system_theme()`.

Does not own
------------
- Authoritative CSS rules or token definitions (`presentation/design_system/`).
"""

from __future__ import annotations

from enum import StrEnum

from pfetl_analytics_studio.presentation.design_system import apply_design_system_theme


class StudioColor(StrEnum):
    """Canonical high-contrast color palette tokens for PFETL Analytics Studio."""

    BG = "#080C14"
    SIDEBAR = "#0C1220"
    CARD = "#111827"
    SURFACE_ALT = "#1A253B"
    HEADER = "#080C14"
    BORDER = "#1E293B"
    ACCENT = "#3B82F6"
    ACC_HOV = "#60A5FA"
    SUCCESS = "#10B981"
    WARNING = "#F59E0B"
    ERROR = "#EF4444"
    RECOVERY = "#A855F7"
    TEXT = "#F8FAFC"
    MUTED = "#CBD5E1"
    DIM = "#94A3B8"
    LOG_BG = "#060910"


CHART_SERIES_COLORS: tuple[str, ...] = (
    "#60A5FA",
    "#38BDF8",
    "#34D399",
    "#C084FC",
    "#FBBF24",
    "#F472B6",
    "#2DD4BF",
    "#F87171",
)


class ChartColorRole(StrEnum):
    """Consistent semantic color roles across all domain Plotly charts."""

    ACTUAL = "actual"
    BENCHMARK = "benchmark"
    TARGET = "target"
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MARKET = "market"
    BOOK = "book"
    ACTIVE = "active"
    PASSIVE = "passive"
    NON_CASH = "non_cash"
    FX = "fx"


CHART_ROLE_COLORS: dict[ChartColorRole, str] = {
    ChartColorRole.ACTUAL: "#60A5FA",
    ChartColorRole.BENCHMARK: "#FBBF24",
    ChartColorRole.TARGET: "#FBBF24",
    ChartColorRole.POSITIVE: "#34D399",
    ChartColorRole.NEGATIVE: "#F87171",
    ChartColorRole.NEUTRAL: "#94A3B8",
    ChartColorRole.MARKET: "#38BDF8",
    ChartColorRole.BOOK: "#CBD5E1",
    ChartColorRole.ACTIVE: "#38BDF8",
    ChartColorRole.PASSIVE: "#34D399",
    ChartColorRole.NON_CASH: "#C084FC",
    ChartColorRole.FX: "#2DD4BF",
}


def apply_studio_theme() -> None:
    """Apply PFETL Core-aligned dark theme tokens and stylesheet rules to active page."""
    apply_design_system_theme()
