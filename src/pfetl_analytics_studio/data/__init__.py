"""Data package for PFETL Analytics Studio.

Owns
----
- All external I/O (DuckDB, SQLite Control Plane, archived logs), query cache, and catalog discovery.

Does not own
-------------
- UI/NiceGUI components, presentation layout, or Core financial methodologies.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.cache import CacheKey, CacheStats, QueryCache, build_cache_key
from pfetl_analytics_studio.data.catalog import (
    SURFACE_ATLAS,
    CatalogEntry,
    CatalogSnapshot,
    ColumnInfo,
    CompatibilityReport,
    CompatibilityStatus,
    DriftCheckResult,
    PFETLCatalog,
    RunProvenance,
    SurfaceLayer,
    SurfaceSpec,
    SurfaceUsageCategory,
    evaluate_profile_drift,
)
from pfetl_analytics_studio.data.control_plane_reader import ControlPlaneReader
from pfetl_analytics_studio.data.duckdb_reader import (
    DuckDBQueryPort,
    DuckDBReader,
    DuckDBSession,
    validate_identifier,
)
from pfetl_analytics_studio.data.errors import (
    ControlPlaneState,
    DatabaseCorruptedError,
    DatabaseNotFoundError,
    PFETLDataAccessError,
    PFETLLockedError,
    ReadOnlyViolationError,
    WarehouseState,
)
from pfetl_analytics_studio.data.exports import (
    cleanup_old_exports,
    create_temp_export_path,
    studio_export_dir,
    write_rows_csv_file,
)
from pfetl_analytics_studio.data.log_reader import ArchivedLogReader, LogReadResult, LogSource

__all__ = [
    "SURFACE_ATLAS",
    "ArchivedLogReader",
    "CacheKey",
    "CacheStats",
    "CatalogEntry",
    "CatalogSnapshot",
    "ColumnInfo",
    "CompatibilityReport",
    "CompatibilityStatus",
    "ControlPlaneReader",
    "ControlPlaneState",
    "DatabaseCorruptedError",
    "DatabaseNotFoundError",
    "DriftCheckResult",
    "DuckDBQueryPort",
    "DuckDBReader",
    "DuckDBSession",
    "LogReadResult",
    "LogSource",
    "PFETLCatalog",
    "PFETLDataAccessError",
    "PFETLLockedError",
    "QueryCache",
    "ReadOnlyViolationError",
    "RunProvenance",
    "SurfaceLayer",
    "SurfaceSpec",
    "SurfaceUsageCategory",
    "WarehouseState",
    "build_cache_key",
    "cleanup_old_exports",
    "create_temp_export_path",
    "evaluate_profile_drift",
    "studio_export_dir",
    "validate_identifier",
    "write_rows_csv_file",
]
