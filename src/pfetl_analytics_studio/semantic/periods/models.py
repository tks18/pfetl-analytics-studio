"""Canonical period and comparison models and read-only calendar port."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, ConfigDict, model_validator

from pfetl_analytics_studio.contracts.query import QueryParams
from pfetl_analytics_studio.contracts.tabular import TabularRow


class PeriodPreset(StrEnum):
    """Supported standardized analysis time horizons."""

    LATEST_COMPLETE_MONTH = "latest_complete_month"
    CURRENT_MONTH_MTD = "current_month_mtd"
    SELECTED_MONTH = "selected_month"
    CALENDAR_QUARTER = "calendar_quarter"
    FY_QUARTER = "fy_quarter"
    CALENDAR_YTD = "calendar_ytd"
    FYTD = "fytd"
    SELECTED_FY = "selected_fy"
    LAST_COMPLETED_FY = "last_completed_fy"
    ROLLING_3M = "rolling_3m"
    ROLLING_6M = "rolling_6m"
    ROLLING_12M = "rolling_12m"
    ROLLING_24M = "rolling_24m"
    ROLLING_36M = "rolling_36m"
    SINCE_INCEPTION = "since_inception"
    CUSTOM = "custom"


PRESET_LABELS: dict[PeriodPreset, str] = {
    PeriodPreset.LATEST_COMPLETE_MONTH: "Latest Complete Month",
    PeriodPreset.CURRENT_MONTH_MTD: "Current Month (MTD)",
    PeriodPreset.SELECTED_MONTH: "Selected Month",
    PeriodPreset.CALENDAR_QUARTER: "Calendar Quarter",
    PeriodPreset.FY_QUARTER: "FY Quarter",
    PeriodPreset.CALENDAR_YTD: "Calendar YTD",
    PeriodPreset.FYTD: "FYTD",
    PeriodPreset.SELECTED_FY: "Selected Financial Year",
    PeriodPreset.LAST_COMPLETED_FY: "Previous Financial Year",
    PeriodPreset.ROLLING_3M: "Rolling 3M",
    PeriodPreset.ROLLING_6M: "Rolling 6M",
    PeriodPreset.ROLLING_12M: "Rolling 12M",
    PeriodPreset.ROLLING_24M: "Rolling 24M",
    PeriodPreset.ROLLING_36M: "Rolling 36M",
    PeriodPreset.SINCE_INCEPTION: "Since Inception",
    PeriodPreset.CUSTOM: "Custom Range",
}


class ComparisonMode(StrEnum):
    """Comparison period strategies relative to the active period."""

    NONE = "none"
    PREVIOUS_PERIOD = "previous_period"
    SAME_PERIOD_PREVIOUS_YEAR = "same_period_previous_year"
    FY_START_MONTH = "fy_start_month"
    PRIOR_COMPLETED_FY = "prior_completed_fy"
    CUSTOM = "custom"


class CalendarQueryPort(Protocol):
    """Structural read-only query protocol satisfied by ``DuckDBReader``."""

    def fetch_one(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> TabularRow | None:
        """Execute a single-row parameterized SQL query."""
        ...

    def fetch_all(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> Sequence[TabularRow]:
        """Execute a multi-row parameterized SQL query."""
        ...

    def table_exists(self, schema: str, table: str) -> bool:
        """Check whether a table exists in the given schema."""
        ...


def parse_year_month(value: str) -> tuple[int, int]:
    """Parse ``YYYY-MM`` month specifier into ``(year, month)`` integers."""
    parts = value.strip().split("-")
    if len(parts) != 2:
        raise ValueError(f"selected_month must use YYYY-MM format, got {value!r}.")
    try:
        year = int(parts[0])
        month = int(parts[1])
    except ValueError as exc:
        raise ValueError(f"selected_month contains non-numeric components: {value!r}.") from exc
    if month < 1 or month > 12:
        raise ValueError(f"selected_month month must be between 1 and 12, got {month}.")
    return year, month


class PeriodRequest(BaseModel):
    """Immutable period selection specification passed from UI or report definitions."""

    model_config = ConfigDict(frozen=True)

    preset: PeriodPreset = PeriodPreset.LATEST_COMPLETE_MONTH
    selected_month: str | None = None
    quarter_year: str | None = None
    fy_quarter_year: str | None = None
    financial_year: str | None = None
    custom_start: date | None = None
    custom_end: date | None = None
    comparison_mode: ComparisonMode = ComparisonMode.NONE
    custom_comparison_start: date | None = None
    custom_comparison_end: date | None = None

    @model_validator(mode="after")
    def _validate_request(self) -> PeriodRequest:
        """Enforce cross-field period bounds invariants."""
        if self.preset == PeriodPreset.SELECTED_MONTH and self.selected_month is not None:
            parse_year_month(self.selected_month)
        if self.preset == PeriodPreset.CUSTOM:
            if self.custom_start is None or self.custom_end is None:
                raise ValueError("Custom period requires both custom_start and custom_end.")
            if self.custom_start > self.custom_end:
                raise ValueError("Custom period start_date cannot exceed end_date.")
        if self.comparison_mode == ComparisonMode.CUSTOM:
            if self.custom_comparison_start is None or self.custom_comparison_end is None:
                raise ValueError(
                    "Custom comparison requires both custom_comparison_start and "
                    "custom_comparison_end."
                )
            if self.custom_comparison_start > self.custom_comparison_end:
                raise ValueError("Custom comparison start_date cannot exceed end_date.")
        return self


class ComparisonPeriod(BaseModel):
    """Resolved comparison date window and display label."""

    model_config = ConfigDict(frozen=True)

    mode: ComparisonMode
    start_date: date | None
    end_date: date | None
    label: str
    financial_year: str | None = None
    is_empty: bool = False


class PeriodCatalogOptions(BaseModel):
    """Selectable calendar options discovered read-only from ``silver.dim_calendar``."""

    model_config = ConfigDict(frozen=True)

    months: tuple[tuple[str, str], ...] = ()
    financial_years: tuple[str, ...] = ()
    calendar_quarters: tuple[str, ...] = ()
    fy_quarters: tuple[str, ...] = ()
    min_date: date | None = None
    max_date: date | None = None
    default_selected_month: str | None = None
    default_financial_year: str | None = None
    default_calendar_quarter: str | None = None
    default_fy_quarter: str | None = None
    default_custom_start: date | None = None
    default_custom_end: date | None = None


class PeriodContext(BaseModel):
    """Resolved inclusive analytical date range anchored to ``silver.dim_calendar``."""

    model_config = ConfigDict(frozen=True)

    start_date: date | None
    end_date: date | None
    label: str
    preset: PeriodPreset
    financial_year: str | None = None
    as_of_date: date | None = None
    comparison: ComparisonPeriod | None = None
    is_empty: bool = False

    def cache_key(self) -> str:
        """Serialize resolved period and comparison boundaries for cache key stability."""
        s = self.start_date.isoformat() if self.start_date else "none"
        e = self.end_date.isoformat() if self.end_date else "none"
        a = self.as_of_date.isoformat() if self.as_of_date else "none"
        comp = "none"
        if self.comparison is not None:
            cs = self.comparison.start_date.isoformat() if self.comparison.start_date else "none"
            ce = self.comparison.end_date.isoformat() if self.comparison.end_date else "none"
            comp = f"{self.comparison.mode.value}:{cs}:{ce}:{self.comparison.is_empty}"
        return (
            f"{self.preset.value}|{s}|{e}|{self.financial_year or 'none'}|"
            f"{a}|{self.is_empty}|{comp}"
        )


__all__ = [
    "PRESET_LABELS",
    "CalendarQueryPort",
    "ComparisonMode",
    "ComparisonPeriod",
    "PeriodCatalogOptions",
    "PeriodContext",
    "PeriodPreset",
    "PeriodRequest",
    "parse_year_month",
]
