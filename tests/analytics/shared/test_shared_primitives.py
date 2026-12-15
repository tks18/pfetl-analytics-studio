"""Tests for analytics.shared primitives and domain package contracts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from pathlib import Path

from pfetl_analytics_studio import analytics
from pfetl_analytics_studio.analytics.shared import (
    OverviewKPI,
    OverviewRunHealth,
    as_date,
    as_float,
    chart_window_start,
    month_overlaps_period,
    shift_months_start,
    slice_filters,
)
from pfetl_analytics_studio.semantic import (
    FilterField,
    FilterOperator,
    FilterSet,
    FilterSpec,
    MetricFormat,
)


def test_shared_coercion_helpers() -> None:
    """Verify shared numeric, date, window, and filter slicing helpers."""
    assert as_float(Decimal("123.45")) == 123.45
    assert as_float(float("nan")) is None
    assert as_float(None) is None
    assert as_date("2026-04-01T10:00:00") == date(2026, 4, 1)
    assert as_date(date(2026, 4, 1)) == date(2026, 4, 1)
    assert as_date("not-a-date") is None
    assert shift_months_start(date(2026, 3, 15), 2) == date(2026, 1, 1)
    start, label = chart_window_start(date(2026, 3, 1), date(2026, 3, 31))
    assert start == date(2025, 4, 1)
    assert "Trailing 12M" in label
    assert month_overlaps_period(date(2026, 12, 31), date(2026, 12, 1), date(2026, 12, 10)) is True

    fset = FilterSet(
        filters=(
            FilterSpec(field=FilterField.INCOME_GROUP, operator=FilterOperator.EQ, value="Salary"),
            FilterSpec(
                field=FilterField.INSTRUMENT_CLASS, operator=FilterOperator.EQ, value="Equity"
            ),
        )
    )
    sliced = slice_filters(fset, {FilterField.INCOME_GROUP: "CATEGORY_GROUPS"})
    assert len(sliced.filters) == 1
    assert sliced.filters[0].field == FilterField.INCOME_GROUP


def test_shared_dtos_and_package_surface() -> None:
    """Verify shared DTOs and zero legacy flat modules in analytics/."""
    kpi = OverviewKPI(
        kpi_id="test",
        label="Test",
        value=10.0,
        format=MetricFormat.CURRENCY,
        source_table="gold.test",
        drill_route="/",
    )
    health = OverviewRunHealth()
    assert kpi.kpi_id == "test"
    assert health.compatibility_status == "UNKNOWN"

    analytics_dir = Path(analytics.__file__).resolve().parent
    top_py_files = {p.name for p in analytics_dir.glob("*.py")}
    assert top_py_files == {"__init__.py"}
