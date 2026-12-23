"""Data package for PFETL Analytics Studio.

Ownership: All external I/O (DuckDB, SQLite Control Plane, archived logs).
Only this package opens DuckDB, Control Plane SQLite or archived/filesystem logs.
Forbidden: Does not import UI/NiceGUI or execute financial methodologies.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.access_gate import (
    DataAccessGateProtocol,
    clear_data_access_gate,
    data_access_gate_bypass,
    enter_data_access_gate,
    set_data_access_gate,
)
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
    PublicationConsistencyError,
    ReadOnlyViolationError,
    WarehouseState,
)
from pfetl_analytics_studio.data.exports import (
    cleanup_old_exports,
    create_temp_export_path,
    studio_export_dir,
    write_rows_csv_file,
)
from pfetl_analytics_studio.data.lock_probe import is_duckdb_busy_error, probe_pipeline_lock
from pfetl_analytics_studio.data.log_reader import ArchivedLogReader, LogReadResult, LogSource
from pfetl_analytics_studio.data.publication import (
    PublicationConsistencyReport,
    PublicationStatus,
    verify_publication_consistency,
)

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
    "DataAccessGateProtocol",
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
    "PublicationConsistencyError",
    "PublicationConsistencyReport",
    "PublicationStatus",
    "QueryCache",
    "ReadOnlyViolationError",
    "RunProvenance",
    "SurfaceLayer",
    "SurfaceSpec",
    "SurfaceUsageCategory",
    "WarehouseState",
    "build_cache_key",
    "cleanup_old_exports",
    "clear_data_access_gate",
    "create_temp_export_path",
    "data_access_gate_bypass",
    "enter_data_access_gate",
    "evaluate_profile_drift",
    "is_duckdb_busy_error",
    "probe_pipeline_lock",
    "set_data_access_gate",
    "studio_export_dir",
    "validate_identifier",
    "verify_publication_consistency",
    "write_rows_csv_file",
]
