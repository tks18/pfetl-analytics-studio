"""Studio design system: semantic tokens, typography, spacing, breakpoints, and CSS theme.

Owns
----
- Authoritative dark-theme palette (`DesignColor`), `TYPOGRAPHY_SCALE`, `CHART_HEIGHT_PX`.
- Finite spacing scale (`SPACING_SCALE`) and system-wide `DensityMode`.
- Desktop-first `BREAKPOINT_MATRIX` and centralized grid/container class helpers.
- `apply_design_system_theme()` and `build_design_system_css()`.

Does not own
------------
- Domain analytics computations or Plotly figure adapters (`visualization/plotly`).
"""

from __future__ import annotations

from pfetl_analytics_studio.presentation.design_system.responsive import (
    BREAKPOINT_MATRIX,
    BREAKPOINT_PX,
    Breakpoint,
    BreakpointBehavior,
    ChartGridLayout,
    asymmetric_chart_grid_classes,
    chart_grid_classes,
    detail_grid_classes,
    kpi_grid_classes,
    page_container_classes,
    section_gap_classes,
    tabs_classes,
)
from pfetl_analytics_studio.presentation.design_system.spacing import (
    DENSITY_SPECS,
    SPACING_SCALE,
    DensityMode,
    DensitySpec,
    SpacingRole,
)
from pfetl_analytics_studio.presentation.design_system.theme import (
    apply_design_system_theme,
    build_design_system_css,
)
from pfetl_analytics_studio.presentation.design_system.tokens import (
    CHART_HEIGHT_PX,
    THEME_MODE,
    TYPOGRAPHY_SCALE,
    ChartHeightToken,
    DesignColor,
    ElevationTokens,
    RadiusTokens,
    TypographyRole,
    TypographySpec,
)

__all__ = [
    "BREAKPOINT_MATRIX",
    "BREAKPOINT_PX",
    "Breakpoint",
    "BreakpointBehavior",
    "CHART_HEIGHT_PX",
    "ChartGridLayout",
    "ChartHeightToken",
    "DENSITY_SPECS",
    "DensityMode",
    "DensitySpec",
    "DesignColor",
    "ElevationTokens",
    "RadiusTokens",
    "SPACING_SCALE",
    "SpacingRole",
    "THEME_MODE",
    "TYPOGRAPHY_SCALE",
    "TypographyRole",
    "TypographySpec",
    "apply_design_system_theme",
    "asymmetric_chart_grid_classes",
    "build_design_system_css",
    "chart_grid_classes",
    "detail_grid_classes",
    "kpi_grid_classes",
    "page_container_classes",
    "section_gap_classes",
    "tabs_classes",
]
