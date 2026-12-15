"""Overview KPI card strip renderer.

Owns
----
- `render_kpi_strip()` adapting `OverviewKPI` DTOs into standardized `KpiViewModel` strips.

Does not own
------------
- KPI computation (`analytics.overview`) or page-level routing.
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics import OverviewKPI
from pfetl_analytics_studio.presentation.components import (
    render_kpi_strip as render_component_kpi_strip,
)
from pfetl_analytics_studio.presentation.pages.overview.view_models import to_kpi_view_model


def render_kpi_strip(
    kpis: tuple[OverviewKPI, ...],
    currency_id: str,
    *,
    compact: bool = False,
) -> None:
    """Render a symmetric 3-column KPI card grid via standardized ``KpiViewModel``."""
    models = [to_kpi_view_model(item, currency_id, compact=compact) for item in kpis]
    render_component_kpi_strip(models)


__all__ = ["render_kpi_strip"]
