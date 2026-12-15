"""Cross-domain analytics primitives: coercion, shared KPI DTOs, and capability probes.

Owns
----
- Numeric, date, chart-window, and filter-slicing helpers (`coercion`).
- Cross-domain KPI and run-health DTOs (`OverviewBreakupItem`, `OverviewKPI`, `OverviewRunHealth`).
- Catalog snapshot capability binding and `table_exists` / `table_has_column` probes.

Does not own
------------
- Domain-specific analytics logic, snapshots, or NiceGUI presentation components.
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.shared.coercion import (
    as_date,
    as_float,
    chart_window_start,
    is_partial_month_selection,
    month_overlaps_period,
    shift_months_start,
    slice_filters,
)
from pfetl_analytics_studio.analytics.shared.models import (
    OverviewBreakupItem,
    OverviewKPI,
    OverviewRunHealth,
)
from pfetl_analytics_studio.analytics.shared.queries import (
    enrich_meta_counts,
    reset_catalog_snapshot,
    table_exists,
    table_has_column,
    use_catalog_snapshot,
)

__all__ = [
    "OverviewBreakupItem",
    "OverviewKPI",
    "OverviewRunHealth",
    "as_date",
    "as_float",
    "chart_window_start",
    "enrich_meta_counts",
    "is_partial_month_selection",
    "month_overlaps_period",
    "reset_catalog_snapshot",
    "shift_months_start",
    "slice_filters",
    "table_exists",
    "table_has_column",
    "use_catalog_snapshot",
]
