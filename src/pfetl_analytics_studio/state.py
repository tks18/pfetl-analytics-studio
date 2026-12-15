"""Compatibility shim re-exporting ``persistence`` models and ``StudioStateStore``."""

from __future__ import annotations

from pfetl_analytics_studio.persistence import (
    CURRENT_SCHEMA_VERSION,
    RecentProfileRecord,
    ReportRunRecord,
    SavedReportRecord,
    SavedViewDefinition,
    SavedViewKind,
    SqlDatasource,
    StudioStateStore,
    get_studio_state_path,
)

__all__ = [
    "CURRENT_SCHEMA_VERSION",
    "RecentProfileRecord",
    "ReportRunRecord",
    "SavedReportRecord",
    "SavedViewDefinition",
    "SavedViewKind",
    "SqlDatasource",
    "StudioStateStore",
    "get_studio_state_path",
]
