"""Data package for PFETL Analytics Studio.

Owns
----
- All external I/O (DuckDB, SQLite Control Plane, archived logs), query cache, and catalog discovery.

Does not own
-------------
- UI/NiceGUI components, presentation layout, or Core financial methodologies.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.cache import (
    CacheKey,
    CacheKeyContributor,
    CacheStats,
    QueryCache,
    build_cache_key,
)
from pfetl_analytics_studio.data.catalog import (
    SURFACE_ATLAS,
    CatalogEntry,
    CatalogSnapshot,
    ColumnInfo,
    CompatibilityDiagnostic,
    CompatibilityReport,
    CompatibilityStatus,
    DriftCheckResult,
    PFETLCatalog,
    RunProvenance,
    SurfaceLayer,
    SurfaceSpec,
    SurfaceUsageCategory,
    evaluate_profile_drift,
    iter_classified_surfaces,
)
from pfetl_analytics_studio.data.control_plane import (
    ControlPlaneQueryPort,
    ControlPlaneReader,
    TypedControlPlaneQueryPort,
)
from pfetl_analytics_studio.data.duckdb import (
    DuckDBQueryPort,
    DuckDBReader,
    DuckDBSession,
    DuckDBSessionPort,
    InstrumentedQueryPort,
    QueryExecutionMetric,
    TypedDuckDBQueryPort,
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
from pfetl_analytics_studio.data.exports.csv import (
    cleanup_old_exports,
    create_temp_export_path,
    studio_export_dir,
    write_rows_csv_file,
)
from pfetl_analytics_studio.data.logs import ArchivedLogReader, LogReadResult, LogSource

__all__ = [
    "SURFACE_ATLAS",
    "ArchivedLogReader",
    "CacheKey",
    "CacheKeyContributor",
    "CacheStats",
    "CatalogEntry",
    "CatalogSnapshot",
    "ColumnInfo",
    "CompatibilityDiagnostic",
    "CompatibilityReport",
    "CompatibilityStatus",
    "ControlPlaneQueryPort",
    "ControlPlaneReader",
    "ControlPlaneState",
    "DatabaseCorruptedError",
    "DatabaseNotFoundError",
    "DriftCheckResult",
    "DuckDBQueryPort",
    "DuckDBReader",
    "DuckDBSession",
    "DuckDBSessionPort",
    "InstrumentedQueryPort",
    "LogReadResult",
    "LogSource",
    "PFETLCatalog",
    "PFETLDataAccessError",
    "PFETLLockedError",
    "QueryCache",
    "QueryExecutionMetric",
    "ReadOnlyViolationError",
    "RunProvenance",
    "SurfaceLayer",
    "SurfaceSpec",
    "SurfaceUsageCategory",
    "TypedControlPlaneQueryPort",
    "TypedDuckDBQueryPort",
    "WarehouseState",
    "build_cache_key",
    "cleanup_old_exports",
    "create_temp_export_path",
    "evaluate_profile_drift",
    "iter_classified_surfaces",
    "studio_export_dir",
    "validate_identifier",
    "write_rows_csv_file",
]
