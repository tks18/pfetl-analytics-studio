"""Tests for runtime catalog discovery against DuckDB and Control Plane."""

from __future__ import annotations

from pfetl_analytics_studio.data.catalog import (
    PFETLCatalog,
    SurfaceLayer,
    discover_catalog_snapshot,
)
from pfetl_analytics_studio.data.control_plane import ControlPlaneReader
from pfetl_analytics_studio.data.duckdb import DuckDBReader
from pfetl_analytics_studio.profile import PFETLProfile


def test_discovery_hydrates_duckdb_control_plane_and_row_counts(
    profile_with_full_atlas: PFETLProfile,
) -> None:
    entries, report = PFETLCatalog(profile_with_full_atlas).discover()
    assert report.total_discovered == 82
    assert "gold.core_monthly_fact" in entries
    assert "cp_runs" in entries
    assert entries["gold.core_monthly_fact"].layer == SurfaceLayer.GOLD
    assert entries["cp_runs"].layer == SurfaceLayer.CONTROL_PLANE

    snapshot = discover_catalog_snapshot(
        DuckDBReader(profile_with_full_atlas),
        ControlPlaneReader(profile_with_full_atlas),
    )
    assert snapshot.has_surface("gold.core_monthly_fact")
    assert snapshot.has_column("gold.core_monthly_fact", "Total_Net_Worth")
