"""Pure numeric, date, chart-window, and filter-slicing coercion helpers."""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import date, datetime
from decimal import Decimal

from pfetl_analytics_studio.semantic import FilterField, FilterSet


def as_float(value: object) -> float | None:
    """Safely convert numeric database values into `float`, returning `None` for null/NaN."""
    if value is None:
        return None
    if not isinstance(value, (int, float, Decimal, str, bytes, bytearray)):
        return None
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(num):
        return None
    return num


def as_date(value: object) -> date | None:
    """Convert DuckDB date/datetime/ISO strings cleanly to `datetime.date`."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            return date.fromisoformat(text[:10])
        except ValueError:
            return None
    return None


def shift_months_start(anchor: date, months_back: int) -> date:
    """Return the first day of the calendar month `months_back` prior to `anchor`."""
    total_months = anchor.year * 12 + (anchor.month - 1) - months_back
    target_year, target_month_zero = divmod(total_months, 12)
    return date(target_year, target_month_zero + 1, 1)


def chart_window_start(start_date: date, end_date: date) -> tuple[date, str]:
    """Expand single/two-month KPI windows to a trailing 12M chart trajectory."""
    if (end_date - start_date).days >= 60:
        return start_date, f"{start_date.strftime('%b %Y')} – {end_date.strftime('%b %Y')}"
    chart_start = shift_months_start(end_date, 11)
    return chart_start, f"Trailing 12M to {end_date.strftime('%b %Y')}"


def month_overlaps_period(
    month_end: date,
    start_date: date,
    end_date: date,
    month_start: date | None = None,
) -> bool:
    """Return True when a calendar-month row overlaps ``[start_date, end_date]``.

    Handles MTD windows (e.g. ``2026-12-01..2026-12-10``) where monthly Gold
    marts store ``MONTH_END_DATE = 2026-12-31`` > ``end_date``.
    """
    m_start = month_start if month_start is not None else month_end.replace(day=1)
    return month_end >= start_date and m_start <= end_date


def is_partial_month_selection(
    start_date: date,
    end_date: date,
    month_ends: Sequence[date],
) -> bool:
    """Return True when `[start_date, end_date]` intersects any monthly bucket only partially."""
    if start_date.day != 1:
        return True
    return any(m_end > end_date for m_end in month_ends)


def slice_filters(filters: FilterSet, allowed_map: dict[FilterField, str]) -> FilterSet:
    """Extract subset of `FilterSet` applicable to a specific Gold table cleanly."""
    matched = tuple(spec for spec in filters.filters if spec.field in allowed_map)
    return FilterSet(filters=matched)
