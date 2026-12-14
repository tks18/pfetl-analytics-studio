"""Unit tests for ``semantic.periods`` models, formatting, and date helpers."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from pfetl_analytics_studio.semantic.periods import (
    ComparisonMode,
    ComparisonPeriod,
    PeriodContext,
    PeriodPreset,
    PeriodRequest,
    format_comparison_label,
    format_period_label,
    preset_display_name,
)
from pfetl_analytics_studio.semantic.periods.comparisons import shift_year_safe


def test_period_request_validation_and_cache_key() -> None:
    """Validate custom range invariants and deterministic cache key output."""
    with pytest.raises(ValidationError, match="YYYY-MM"):
        PeriodRequest(preset=PeriodPreset.SELECTED_MONTH, selected_month="2025/01")
    with pytest.raises(ValidationError, match="start_date cannot exceed end_date"):
        PeriodRequest(
            preset=PeriodPreset.CUSTOM,
            custom_start=date(2025, 5, 10),
            custom_end=date(2025, 5, 1),
        )

    ctx = PeriodContext(
        start_date=date(2025, 1, 1),
        end_date=date(2025, 1, 31),
        label="Jan 2025",
        preset=PeriodPreset.LATEST_COMPLETE_MONTH,
        financial_year="FY24-25",
        as_of_date=date(2025, 2, 15),
    )
    assert "latest_complete_month|2025-01-01|2025-01-31|FY24-25" in ctx.cache_key()
    assert format_period_label(ctx) == "Jan 2025 (2025-01-01 to 2025-01-31)"


def test_period_formatting_and_leap_year_shift() -> None:
    """Verify formatting badges and Feb 29 leap-year clamping."""
    assert preset_display_name(PeriodPreset.FYTD) == "FYTD"
    assert format_comparison_label(None) is None

    comp = ComparisonPeriod(
        mode=ComparisonMode.PREVIOUS_PERIOD,
        start_date=None,
        end_date=None,
        label="Previous Equivalent Period",
        is_empty=True,
    )
    assert format_comparison_label(comp) == "Previous Equivalent Period (Unavailable)"
    assert shift_year_safe(date(2024, 2, 29), -1) == date(2023, 2, 28)
