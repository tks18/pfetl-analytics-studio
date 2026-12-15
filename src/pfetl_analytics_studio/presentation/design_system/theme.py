"""Centralized NiceGUI CSS generation and design-system theme application.

Owns
----
- `build_design_system_css()` generating CSS custom properties, responsive grids,
  table/tab/tooltip styling, focus-visible rings, and reduced-motion media queries.
- `apply_design_system_theme()` binding dark colors and stylesheet into NiceGUI.

Does not own
------------
- Page composition or Plotly chart compilation (`visualization/plotly`).
"""

from __future__ import annotations

from nicegui import ui

from pfetl_analytics_studio.presentation.design_system.responsive import BREAKPOINT_PX, Breakpoint
from pfetl_analytics_studio.presentation.design_system.spacing import (
    DENSITY_SPECS,
    SPACING_SCALE,
    DensityMode,
    SpacingRole,
)
from pfetl_analytics_studio.presentation.design_system.tokens import (
    CHART_HEIGHT_PX,
    ChartHeightToken,
    DesignColor,
    ElevationTokens,
    RadiusTokens,
)


def build_design_system_css(density: DensityMode = DensityMode.COMPACT) -> str:
    """Generate authoritative dark-terminal CSS stylesheet from design-system tokens."""
    d_spec = DENSITY_SPECS[density]
    bp_std = BREAKPOINT_PX[Breakpoint.STANDARD_DESKTOP]
    bp_narrow = BREAKPOINT_PX[Breakpoint.NARROW_LAPTOP]
    return f"""
<style>
  :root {{
    color-scheme: dark;
    --studio-bg: {DesignColor.BACKGROUND.value};
    --studio-surface: {DesignColor.SURFACE.value};
    --studio-surface-alt: {DesignColor.ELEVATED_SURFACE.value};
    --studio-sidebar: {DesignColor.SIDEBAR.value};
    --studio-border: {DesignColor.BORDER.value};
    --studio-text: {DesignColor.TEXT_PRIMARY.value};
    --studio-muted: {DesignColor.TEXT_SECONDARY.value};
    --studio-dim: {DesignColor.MUTED.value};
    --studio-accent: {DesignColor.ACCENT.value};
    --studio-positive: {DesignColor.POSITIVE.value};
    --studio-negative: {DesignColor.NEGATIVE.value};
    --studio-warning: {DesignColor.WARNING.value};
    --studio-space-xs: {SPACING_SCALE[SpacingRole.SPACE_XS]};
    --studio-space-sm: {SPACING_SCALE[SpacingRole.SPACE_SM]};
    --studio-space-md: {SPACING_SCALE[SpacingRole.SPACE_MD]};
    --studio-space-lg: {SPACING_SCALE[SpacingRole.SPACE_LG]};
    --studio-space-xl: {SPACING_SCALE[SpacingRole.SPACE_XL]};
    --studio-space-section: {SPACING_SCALE[SpacingRole.SPACE_SECTION]};
    --studio-card-padding: {d_spec.card_padding};
    --studio-grid-gap: {d_spec.grid_gap};
    --studio-chart-compact: {CHART_HEIGHT_PX[ChartHeightToken.COMPACT]}px;
    --studio-chart-standard: {CHART_HEIGHT_PX[ChartHeightToken.STANDARD]}px;
    --studio-chart-tall: {CHART_HEIGHT_PX[ChartHeightToken.TALL]}px;
    --studio-chart-hero: {CHART_HEIGHT_PX[ChartHeightToken.HERO]}px;
  }}
  body, .q-page-container {{
    background: radial-gradient(ellipse at top left, #121C33 0%, var(--studio-bg) 52%);
    background-color: var(--studio-bg) !important;
    color: var(--studio-text) !important;
    font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .font-mono, code, pre {{
    font-family: "JetBrains Mono", "Cascadia Mono", Consolas, monospace;
  }}
  .tabular-nums {{
    font-variant-numeric: tabular-nums;
  }}
  :focus-visible {{
    outline: 2px solid var(--studio-accent) !important;
    outline-offset: 2px !important;
  }}
  .q-drawer {{
    background-color: var(--studio-sidebar) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    transition: width 180ms ease !important;
  }}
  .q-drawer--mini .studio-drawer-hide {{
    display: none !important;
  }}
  .q-drawer:not(.q-drawer--mini) .studio-drawer-mini-only {{
    display: none !important;
  }}
  .q-drawer--mini .studio-drawer-inner {{
    padding: 14px 8px !important;
  }}
  .q-drawer--mini .studio-nav-item {{
    justify-content: center !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
    gap: 0 !important;
  }}
  .q-header {{
    background-color: rgba(8, 12, 20, 0.90) !important;
    backdrop-filter: blur(12px);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
  }}
  .studio-card {{
    background: linear-gradient(180deg, rgba(22, 32, 52, 0.88) 0%, rgba(14, 21, 36, 0.97) 100%) !important;
    border: 1px solid rgba(255, 255, 255, 0.09) !important;
    box-shadow: {ElevationTokens.CARD.value} !important;
    color: var(--studio-text) !important;
    transition: border-color 160ms ease, transform 160ms ease;
  }}
  .studio-card:hover {{
    border-color: rgba(96, 165, 250, 0.35) !important;
  }}
  .studio-toolbar {{
    background: rgba(15, 23, 42, 0.74) !important;
    border: 1px solid rgba(255, 255, 255, 0.09) !important;
    backdrop-filter: blur(10px);
    box-shadow: none !important;
  }}
  .studio-kpi-grid {{
    display: grid !important;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: var(--studio-grid-gap);
    width: 100%;
  }}
  .studio-chart-grid {{
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: var(--studio-grid-gap);
    width: 100%;
  }}
  .studio-asymmetric-grid {{
    display: grid !important;
    grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
    gap: var(--studio-grid-gap);
    width: 100%;
  }}
  .studio-diagnostic-grid {{
    display: grid !important;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: var(--studio-grid-gap);
    width: 100%;
  }}
  @media (max-width: {bp_std}px) {{
    .studio-kpi-grid {{
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
    .studio-chart-grid,
    .studio-asymmetric-grid {{
      grid-template-columns: minmax(0, 1fr);
    }}
    .studio-diagnostic-grid {{
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
  }}
  @media (max-width: {bp_narrow}px) {{
    .studio-kpi-grid,
    .studio-diagnostic-grid {{
      grid-template-columns: minmax(0, 1fr);
    }}
  }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
      transition-duration: 0.01ms !important;
      animation-duration: 0.01ms !important;
    }}
  }}
  .studio-tabs .q-tab {{
    min-height: 38px !important;
    font-weight: 600 !important;
    text-transform: none !important;
    color: var(--studio-muted) !important;
  }}
  .studio-tabs .q-tab--active {{
    color: var(--studio-text) !important;
  }}
  .studio-field .q-field__control {{
    background-color: rgba(255, 255, 255, 0.05) !important;
    border: 1px solid rgba(255, 255, 255, 0.13) !important;
    border-radius: {RadiusTokens.MD.value} !important;
    min-height: 40px !important;
  }}
  .studio-field .q-field__control:before,
  .studio-field .q-field__control:after {{
    display: none !important;
  }}
  .studio-field.q-field--focused .q-field__control {{
    border-color: rgba(96, 165, 250, 0.65) !important;
    background-color: rgba(59, 130, 246, 0.08) !important;
  }}
  .studio-field .q-field__label {{
    color: var(--studio-dim) !important;
    font-size: 11px !important;
  }}
  .studio-field .q-field__native,
  .studio-field .q-select__dropdown-icon {{
    color: var(--studio-text) !important;
  }}
  .q-tooltip.studio-tooltip {{
    background-color: #0F172A !important;
    color: var(--studio-text) !important;
    border: 1px solid rgba(148, 163, 184, 0.35) !important;
    border-radius: {RadiusTokens.MD.value} !important;
    padding: 8px 12px !important;
    font-size: 12px !important;
    line-height: 1.45 !important;
    max-width: 340px !important;
    box-shadow: {ElevationTokens.TOOLTIP.value} !important;
    white-space: pre-line !important;
  }}
  .studio-table .q-table__top,
  .studio-table .q-table__bottom,
  .studio-table thead tr:first-child th {{
    background-color: var(--studio-sidebar) !important;
    color: var(--studio-muted) !important;
    border-color: rgba(255, 255, 255, 0.10) !important;
    font-weight: 600;
  }}
  .studio-table tbody td {{
    border-color: rgba(255, 255, 255, 0.08) !important;
    color: var(--studio-text) !important;
    padding: {d_spec.table_cell_padding} !important;
    font-variant-numeric: tabular-nums;
  }}
</style>
"""


def apply_design_system_theme(density: DensityMode = DensityMode.COMPACT) -> None:
    """Apply authoritative dark design-system tokens and CSS rules to active NiceGUI page."""
    ui.dark_mode(True)
    ui.colors(
        primary=DesignColor.ACCENT.value,
        secondary="#0EA5E9",
        accent=DesignColor.FORECAST.value,
        dark=DesignColor.SIDEBAR.value,
        positive=DesignColor.POSITIVE.value,
        negative=DesignColor.NEGATIVE.value,
        info=DesignColor.ACTUAL.value,
        warning=DesignColor.WARNING.value,
    )
    ui.add_head_html(build_design_system_css(density))


__all__ = ["apply_design_system_theme", "build_design_system_css"]
