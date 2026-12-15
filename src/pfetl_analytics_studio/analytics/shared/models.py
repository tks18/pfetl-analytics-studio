"""Shared KPI and run-health DTOs reused across analytics domains."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.semantic import MetricFormat


class OverviewBreakupItem(BaseModel):
    """Structured inline sub-metric displayed cleanly inside a KPI card."""

    model_config = ConfigDict(frozen=True)

    label: str
    value: float | date | str | None = None
    format: MetricFormat = MetricFormat.CURRENCY
    unit_suffix: str = ""


class OverviewKPI(BaseModel):
    """Single KPI card payload carrying headline value, breakups, source table, and drill route."""

    model_config = ConfigDict(frozen=True)

    kpi_id: str
    label: str
    value: float | date | str | None = None
    format: MetricFormat
    unit_suffix: str = ""
    subtitle: str = ""
    source_table: str
    as_of_date: date | None = None
    drill_route: str
    delta_value: float | None = None
    delta_format: MetricFormat | None = None
    delta_label: str | None = None
    delta_positive_is_good: bool = True
    status_badge: str | None = None
    status_tone: str = "neutral"
    available: bool = True
    tooltip: str = ""
    breakups: tuple[OverviewBreakupItem, ...] = ()


class OverviewRunHealth(BaseModel):
    """Compact PFETL Control Plane run health and Meta warehouse row-count summary."""

    model_config = ConfigDict(frozen=True)

    latest_run_id: str | None = None
    status: str | None = None
    commit_state: str | None = None
    started_at: str | None = None
    application_version: str | None = None
    warehouse_rows_total: int = 0
    gold_tables_populated: int = 0
    compatibility_status: str = "UNKNOWN"
    surfaces_discovered: int = 0
    surfaces_expected: int = 82
