"""Desktop-first responsive breakpoints, grid matrix, and layout class helpers.

Owns
----
- `Breakpoint`, `BREAKPOINT_PX`, and `BREAKPOINT_MATRIX`.
- Centralized layout helpers (`page_container_classes`, `section_gap_classes`,
  `kpi_grid_classes`, `chart_grid_classes`, `asymmetric_chart_grid_classes`,
  `detail_grid_classes`, `tabs_classes`).

Does not own
------------
- Domain chart selection or analytical data suppression.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class ChartGridLayout(StrEnum):
    """Semantic responsive grid compositions for analytical chart sections."""

    HERO_SINGLE = "hero_single"
    PAIRED_TWO = "paired_two"
    DIAGNOSTICS_THREE = "diagnostics_three"
    SPLIT_TWO_ONE = "split_two_one"


class Breakpoint(StrEnum):
    """Canonical desktop-first viewport breakpoints."""

    WIDE_DESKTOP = "wide_desktop"
    STANDARD_DESKTOP = "standard_desktop"
    NARROW_LAPTOP = "narrow_laptop"
    MOBILE_FALLBACK = "mobile_fallback"


BREAKPOINT_PX: dict[Breakpoint, int] = {
    Breakpoint.WIDE_DESKTOP: 1440,
    Breakpoint.STANDARD_DESKTOP: 1120,
    Breakpoint.NARROW_LAPTOP: 680,
    Breakpoint.MOBILE_FALLBACK: 0,
}


@dataclass(frozen=True, slots=True)
class BreakpointBehavior:
    """Expected layout behavior across viewport classes."""

    component_family: str
    wide: str
    standard: str
    narrow: str


BREAKPOINT_MATRIX: tuple[BreakpointBehavior, ...] = (
    BreakpointBehavior("kpi_grid", "3-6 columns", "3 columns", "1-2 columns"),
    BreakpointBehavior("paired_charts", "2 columns (1:1)", "2 columns (1:1)", "1 column stacked"),
    BreakpointBehavior("asymmetric_2_1", "2:1 split", "2:1 split", "1 column stacked"),
    BreakpointBehavior("diagnostic_trio", "3 columns", "2+1 wrap", "1 column stacked"),
    BreakpointBehavior("tables", "full width", "full width", "horizontal scroll"),
)


def page_container_classes() -> str:
    """Return canonical top-level workspace container classes."""
    return "w-full gap-4"


def section_gap_classes() -> str:
    """Return canonical vertical spacing classes between analytical sections."""
    return "w-full gap-4 mt-2"


def kpi_grid_classes() -> str:
    """Return canonical responsive KPI grid class."""
    return "studio-kpi-grid"


def chart_grid_classes(layout: ChartGridLayout = ChartGridLayout.PAIRED_TWO) -> str:
    """Return canonical responsive chart grid class for a ``ChartGridLayout``."""
    mapping = {
        ChartGridLayout.HERO_SINGLE: "w-full grid grid-cols-1 gap-4",
        ChartGridLayout.PAIRED_TWO: "studio-chart-grid",
        ChartGridLayout.DIAGNOSTICS_THREE: "studio-diagnostic-grid",
        ChartGridLayout.SPLIT_TWO_ONE: "studio-asymmetric-grid",
    }
    return mapping[layout]


def asymmetric_chart_grid_classes() -> str:
    """Return 2:1 asymmetric chart row class collapsing cleanly on narrow viewports."""
    return "studio-asymmetric-grid"


def detail_grid_classes() -> str:
    """Return canonical full-width detail/table region classes."""
    return "w-full overflow-x-auto"


def tabs_classes() -> str:
    """Return standardized workspace tab-bar classes with overflow scroll safety."""
    return "studio-tabs w-full"


__all__ = [
    "BREAKPOINT_MATRIX",
    "BREAKPOINT_PX",
    "Breakpoint",
    "BreakpointBehavior",
    "ChartGridLayout",
    "asymmetric_chart_grid_classes",
    "chart_grid_classes",
    "detail_grid_classes",
    "kpi_grid_classes",
    "page_container_classes",
    "section_gap_classes",
    "tabs_classes",
]
