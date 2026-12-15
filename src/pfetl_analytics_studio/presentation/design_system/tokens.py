"""Authoritative design-system color, typography, chart-height, and elevation tokens.

Owns
----
- `DesignColor` (18 semantic color roles synchronized with `visualization.plotly.tokens`).
- `TypographyRole` and `TYPOGRAPHY_SCALE` (12 semantic typographic roles).
- `ChartHeightToken`, `CHART_HEIGHT_PX`, `RadiusTokens`, `ElevationTokens`, and `THEME_MODE`.

Does not own
------------
- NiceGUI CSS generation (`theme.py`) or responsive breakpoints (`responsive.py`).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from pfetl_analytics_studio.visualization.contracts import SemanticColorRole
from pfetl_analytics_studio.visualization.plotly import SEMANTIC_ROLE_COLORS, PlotColor

THEME_MODE = "dark"


class DesignColor(StrEnum):
    """Authoritative 18 semantic color roles shared across UI and Plotly visuals."""

    BACKGROUND = "#080C14"
    SURFACE = "#111827"
    ELEVATED_SURFACE = "#1A253B"
    SIDEBAR = "#0C1220"
    BORDER = "#1E293B"
    TEXT_PRIMARY = PlotColor.TEXT.value
    TEXT_SECONDARY = PlotColor.MUTED.value
    MUTED = PlotColor.DIM.value
    ACCENT = "#3B82F6"
    POSITIVE = SEMANTIC_ROLE_COLORS[SemanticColorRole.POSITIVE]
    NEGATIVE = SEMANTIC_ROLE_COLORS[SemanticColorRole.NEGATIVE]
    WARNING = SEMANTIC_ROLE_COLORS[SemanticColorRole.WARNING]
    INFO = PlotColor.SECONDARY.value
    BENCHMARK = SEMANTIC_ROLE_COLORS[SemanticColorRole.BENCHMARK]
    TARGET = SEMANTIC_ROLE_COLORS[SemanticColorRole.TARGET]
    ACTUAL = SEMANTIC_ROLE_COLORS[SemanticColorRole.ACTUAL]
    FORECAST = SEMANTIC_ROLE_COLORS[SemanticColorRole.FORECAST]
    INCOMPLETE = SEMANTIC_ROLE_COLORS[SemanticColorRole.INCOMPLETE]
    DISABLED = "#475569"


class TypographyRole(StrEnum):
    """Closed set of semantic typography roles across all workspace pages."""

    WORKSPACE_TITLE = "workspace_title"
    WORKSPACE_DESCRIPTION = "workspace_description"
    SECTION_TITLE = "section_title"
    SUBSECTION_TITLE = "subsection_title"
    KPI_VALUE = "kpi_value"
    KPI_LABEL = "kpi_label"
    COMPARISON_LABEL = "comparison_label"
    BODY = "body"
    CAPTION = "caption"
    METHODOLOGY = "methodology"
    TABLE_HEADER = "table_header"
    TABLE_BODY = "table_body"


@dataclass(frozen=True, slots=True)
class TypographySpec:
    """Explicit font size, weight, line-height, and CSS utility classes for a role."""

    font_size: str
    font_weight: int
    line_height: str
    utility_classes: str


TYPOGRAPHY_SCALE: dict[TypographyRole, TypographySpec] = {
    TypographyRole.WORKSPACE_TITLE: TypographySpec(
        "1.5rem", 700, "1.25", "text-2xl font-bold tracking-tight"
    ),
    TypographyRole.WORKSPACE_DESCRIPTION: TypographySpec("0.875rem", 400, "1.45", "text-sm"),
    TypographyRole.SECTION_TITLE: TypographySpec("1rem", 600, "1.35", "text-base font-semibold"),
    TypographyRole.SUBSECTION_TITLE: TypographySpec(
        "0.75rem", 600, "1.35", "text-xs font-semibold uppercase tracking-wider"
    ),
    TypographyRole.KPI_VALUE: TypographySpec(
        "1.5rem", 700, "1.2", "text-2xl font-bold tabular-nums"
    ),
    TypographyRole.KPI_LABEL: TypographySpec(
        "0.75rem", 600, "1.3", "text-xs font-semibold uppercase tracking-wider"
    ),
    TypographyRole.COMPARISON_LABEL: TypographySpec("0.75rem", 500, "1.35", "text-xs tabular-nums"),
    TypographyRole.BODY: TypographySpec("0.875rem", 400, "1.5", "text-sm leading-relaxed"),
    TypographyRole.CAPTION: TypographySpec("0.75rem", 400, "1.4", "text-xs"),
    TypographyRole.METHODOLOGY: TypographySpec("0.75rem", 400, "1.45", "text-xs leading-relaxed"),
    TypographyRole.TABLE_HEADER: TypographySpec(
        "0.75rem", 600, "1.3", "text-xs font-semibold uppercase tracking-wider"
    ),
    TypographyRole.TABLE_BODY: TypographySpec("0.8125rem", 400, "1.4", "text-xs tabular-nums"),
}


class ChartHeightToken(StrEnum):
    """Standardized chart height roles replacing arbitrary pixel literals."""

    COMPACT = "compact"
    STANDARD = "standard"
    TALL = "tall"
    HERO = "hero"


CHART_HEIGHT_PX: dict[ChartHeightToken, int] = {
    ChartHeightToken.COMPACT: 240,
    ChartHeightToken.STANDARD: 340,
    ChartHeightToken.TALL: 400,
    ChartHeightToken.HERO: 440,
}


class RadiusTokens(StrEnum):
    """Consistent border radius tokens."""

    SM = "8px"
    MD = "10px"
    LG = "12px"
    XL = "16px"
    PILL = "9999px"


class ElevationTokens(StrEnum):
    """Subtle dark-terminal elevation shadows."""

    CARD = "0 8px 24px -8px rgba(2, 6, 23, 0.55)"
    TOOLTIP = "0 12px 28px rgba(0, 0, 0, 0.65)"


__all__ = [
    "CHART_HEIGHT_PX",
    "ChartHeightToken",
    "DesignColor",
    "ElevationTokens",
    "RadiusTokens",
    "THEME_MODE",
    "TYPOGRAPHY_SCALE",
    "TypographyRole",
    "TypographySpec",
]
