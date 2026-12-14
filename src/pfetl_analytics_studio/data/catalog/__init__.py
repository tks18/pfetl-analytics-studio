"""Upstream PFETL surface catalog, compatibility, provenance, and drift package.

Owns
----
- Authoritative 82-surface classification atlas (``SURFACE_ATLAS``).
- Runtime schema discovery across DuckDB and Control Plane SQLite stores.
- Structural compatibility evaluation (``CompatibilityReport`` and diagnostics).
- Read-only run provenance resolution and TOML-vs-snapshot drift checks.

Does not own
-------------
- Database connection lifecycle internals (owned by ``data.duckdb`` and ``data.control_plane``).
- Execution log decompression (owned by ``data.logs``) or presentation widgets.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.catalog.atlas import (
    SURFACE_ATLAS,
    iter_classified_surfaces,
)
from pfetl_analytics_studio.data.catalog.compatibility import evaluate_compatibility
from pfetl_analytics_studio.data.catalog.discovery import (
    discover_catalog_entries,
    discover_catalog_snapshot,
)
from pfetl_analytics_studio.data.catalog.drift import evaluate_profile_drift
from pfetl_analytics_studio.data.catalog.facade import PFETLCatalog
from pfetl_analytics_studio.data.catalog.models import (
    CatalogEntry,
    CatalogSnapshot,
    ColumnInfo,
    CompatibilityDiagnostic,
    CompatibilityReport,
    CompatibilityStatus,
    DriftCheckResult,
    RunProvenance,
    SurfaceLayer,
    SurfaceSpec,
    SurfaceUsageCategory,
)
from pfetl_analytics_studio.data.catalog.provenance import (
    get_latest_provenance,
    get_run_provenance,
)

__all__ = [
    "SURFACE_ATLAS",
    "CatalogEntry",
    "CatalogSnapshot",
    "ColumnInfo",
    "CompatibilityDiagnostic",
    "CompatibilityReport",
    "CompatibilityStatus",
    "DriftCheckResult",
    "PFETLCatalog",
    "RunProvenance",
    "SurfaceLayer",
    "SurfaceSpec",
    "SurfaceUsageCategory",
    "discover_catalog_entries",
    "discover_catalog_snapshot",
    "evaluate_compatibility",
    "evaluate_profile_drift",
    "get_latest_provenance",
    "get_run_provenance",
    "iter_classified_surfaces",
]
