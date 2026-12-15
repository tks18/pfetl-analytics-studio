"""Framework-neutral color, semantic-role, and typography tokens for Plotly visuals.

Owns
----
- `PlotColor` palette constants and `PLOT_SERIES_PALETTE`.
- `SEMANTIC_ROLE_COLORS` mapping every `SemanticColorRole` to a concrete hex color.
- `semantic_color()` lookup helper.

Does not own
------------
- NiceGUI CSS themes or Quasar widget styling (`presentation/design_system/`).
"""

from __future__ import annotations

from enum import StrEnum

from pfetl_analytics_studio.visualization.contracts import SemanticColorRole


class PlotColor(StrEnum):
    """High-contrast dark terminal colors for Plotly surfaces, axes, and series."""

    TEXT = "#F8FAFC"
    MUTED = "#CBD5E1"
    DIM = "#94A3B8"
    SURFACE = "#111827"
    GRID = "rgba(148, 163, 184, 0.14)"
    BORDER = "rgba(148, 163, 184, 0.25)"
    HOVER_BG = "#0F172A"
    HOVER_BORDER = "#334155"
    PRIMARY = "#60A5FA"
    SECONDARY = "#38BDF8"
    POSITIVE = "#10B981"
    NEGATIVE = "#EF4444"
    WARNING = "#F59E0B"
    FORECAST = "#A855F7"
    BENCHMARK = "#FBBF24"
    TARGET = "#34D399"


PLOT_FONT_FAMILY = "Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, sans-serif"

PLOT_SERIES_PALETTE: tuple[str, ...] = (
    "#60A5FA",
    "#38BDF8",
    "#34D399",
    "#FBBF24",
    "#A855F7",
    "#F472B6",
    "#FB923C",
    "#94A3B8",
)

SEMANTIC_ROLE_COLORS: dict[SemanticColorRole, str] = {
    SemanticColorRole.POSITIVE: PlotColor.POSITIVE.value,
    SemanticColorRole.NEGATIVE: PlotColor.NEGATIVE.value,
    SemanticColorRole.NEUTRAL: PlotColor.DIM.value,
    SemanticColorRole.BENCHMARK: PlotColor.BENCHMARK.value,
    SemanticColorRole.TARGET: PlotColor.TARGET.value,
    SemanticColorRole.ACTUAL: PlotColor.PRIMARY.value,
    SemanticColorRole.FORECAST: PlotColor.FORECAST.value,
    SemanticColorRole.WARNING: PlotColor.WARNING.value,
    SemanticColorRole.INCOMPLETE: PlotColor.MUTED.value,
    SemanticColorRole.PRIMARY_SERIES: PlotColor.PRIMARY.value,
    SemanticColorRole.COMPARISON_SERIES: PlotColor.SECONDARY.value,
}


def semantic_color(role: SemanticColorRole) -> str:
    """Resolve a ``SemanticColorRole`` to its concrete hex/rgba Plotly color."""
    return SEMANTIC_ROLE_COLORS[role]


__all__ = [
    "PLOT_FONT_FAMILY",
    "PLOT_SERIES_PALETTE",
    "PlotColor",
    "SEMANTIC_ROLE_COLORS",
    "semantic_color",
]
