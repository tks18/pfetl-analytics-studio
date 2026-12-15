"""Typed Pydantic persistence record models and enums for ``studio.sqlite``."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts.json import JsonObject


class RecentProfileRecord(BaseModel):
    """Persisted recent or saved profile metadata record."""

    model_config = ConfigDict(frozen=True)

    profile_id: str
    label: str
    settings_path: Path
    rules_path: Path
    last_opened_at: datetime
    is_pinned: bool = False
    notes: str = ""


class SavedViewKind(StrEnum):
    """Supported persisted Explorer view kinds."""

    GUIDED = "guided"
    SQL = "sql"


class SqlDatasource(StrEnum):
    """Approved read-only datasources for Advanced SQL and SQL Saved Views."""

    DUCKDB = "duckdb"
    CONTROL_PLANE = "control_plane"


class SavedViewDefinition(BaseModel):
    """Persisted Guided or Expert SQL view definition (never stores result rows)."""

    model_config = ConfigDict(frozen=True)

    view_id: str
    profile_id: str
    name: str
    description: str = ""
    kind: SavedViewKind
    datasource: SqlDatasource = SqlDatasource.DUCKDB
    page: str = "explorer"
    query_spec: JsonObject | None = None
    sql_text: str = ""
    period_override: JsonObject | None = None
    filter_override: JsonObject | None = None
    is_starter: bool = False
    category: str = "Custom"
    created_at: datetime
    updated_at: datetime


class SavedReportRecord(BaseModel):
    """Persisted custom or cloned report definition record in ``studio.sqlite``."""

    model_config = ConfigDict(frozen=True)

    report_id: str
    profile_id: str
    name: str
    description: str = ""
    definition_json: str
    created_at: datetime
    updated_at: datetime


class ReportRunRecord(BaseModel):
    """Persisted report execution provenance and output metadata in ``studio.sqlite``."""

    model_config = ConfigDict(frozen=True)

    report_run_id: str
    report_id: str
    pfetl_run_id: str
    period_json: str
    output_format: str
    output_path: str = ""
    generated_at: datetime


__all__ = [
    "RecentProfileRecord",
    "ReportRunRecord",
    "SavedReportRecord",
    "SavedViewDefinition",
    "SavedViewKind",
    "SqlDatasource",
]
