"""Overview KPI card strip renderer.

Owns
----
- `render_kpi_strip()` rendering symmetric 3-column primary and secondary KPI grids.

Does not own
------------
- KPI computation (`analytics.overview`) or page-level routing.
"""

from __future__ import annotations

from nicegui import ui

from pfetl_analytics_studio.analytics import OverviewKPI
from pfetl_analytics_studio.presentation.components import kpi_card
from pfetl_analytics_studio.presentation.pages.overview.view_models import (
    KPI_ICONS,
    format_kpi_card_inputs,
    tone_from_name,
)


def render_kpi_strip(
    kpis: tuple[OverviewKPI, ...],
    currency_id: str,
    *,
    compact: bool = False,
) -> None:
    """Render a symmetric 3-column KPI card grid with inline breakups and crisp contrast."""
    with ui.element("div").classes("studio-kpi-grid"):
        for item in kpis:
            val_str, delta_str, delta_tone, tooltip, breakups = format_kpi_card_inputs(
                item, currency_id
            )
            progress = (
                float(item.value)
                if item.kpi_id == "fi_coverage" and isinstance(item.value, (int, float))
                else None
            )
            kpi_card(
                title=item.label,
                value=val_str,
                subtitle=item.subtitle,
                delta=delta_str,
                delta_tone=delta_tone,
                tooltip=tooltip,
                drill_route=item.drill_route,
                icon=KPI_ICONS.get(item.kpi_id, "insights"),
                available=item.available,
                compact=compact,
                status_pill=item.status_badge,
                status_pill_tone=tone_from_name(item.status_tone),
                progress_fraction=progress,
                breakups=breakups,
            )


__all__ = ["render_kpi_strip"]
