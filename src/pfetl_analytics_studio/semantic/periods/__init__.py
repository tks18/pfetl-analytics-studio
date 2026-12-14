"""Canonical period and comparison resolution subpackage backed by ``silver.dim_calendar``.

Owns
----
- ``PeriodPreset``, ``ComparisonMode``, ``PeriodRequest``, ``ComparisonPeriod``,
  and ``PeriodContext`` models.
- SQL resolution against ``silver.dim_calendar`` (and Gold month boundaries) via
  ``CalendarQueryPort``.
- Display label and cache serialization helpers for periods.

Does not own
------------
- Database connection creation or lifecycle (delegates reads through ``CalendarQueryPort``).
- Financial year rule calculation in Python; ``silver.dim_calendar`` is authoritative.
"""

from __future__ import annotations

from pfetl_analytics_studio.semantic.periods.formatting import (
    format_comparison_label,
    format_period_label,
    preset_display_name,
)
from pfetl_analytics_studio.semantic.periods.models import (
    PRESET_LABELS,
    CalendarQueryPort,
    ComparisonMode,
    ComparisonPeriod,
    PeriodCatalogOptions,
    PeriodContext,
    PeriodPreset,
    PeriodRequest,
)
from pfetl_analytics_studio.semantic.periods.resolver import PeriodResolver

__all__ = [
    "PRESET_LABELS",
    "CalendarQueryPort",
    "ComparisonMode",
    "ComparisonPeriod",
    "PeriodCatalogOptions",
    "PeriodContext",
    "PeriodPreset",
    "PeriodRequest",
    "PeriodResolver",
    "format_comparison_label",
    "format_period_label",
    "preset_display_name",
]
