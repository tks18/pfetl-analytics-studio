"""Thin catalog facade orchestrating discovery, compatibility, and provenance."""

from __future__ import annotations

from pfetl_analytics_studio.data.catalog.compatibility import evaluate_compatibility
from pfetl_analytics_studio.data.catalog.discovery import discover_catalog_entries
from pfetl_analytics_studio.data.catalog.models import (
    CatalogEntry,
    CatalogSnapshot,
    CompatibilityReport,
    RunProvenance,
)
from pfetl_analytics_studio.data.catalog.provenance import (
    get_latest_provenance,
    get_run_provenance,
)
from pfetl_analytics_studio.data.control_plane import ControlPlaneReader
from pfetl_analytics_studio.data.duckdb import DuckDBReader
from pfetl_analytics_studio.profile import PFETLProfile


class PFETLCatalog:
    """Runtime surface catalog, compatibility validator, and provenance resolver."""

    def __init__(self, profile: PFETLProfile) -> None:
        """Initialize catalog service for an active PFETL profile.

        Parameters
        ----------
        profile : PFETLProfile
            Resolved PFETL profile context.
        """
        self.profile = profile
        self.duckdb_reader = DuckDBReader(profile)
        self.cp_reader = ControlPlaneReader(profile)

    def discover(self) -> tuple[dict[str, CatalogEntry], CompatibilityReport]:
        """Discover all DuckDB and Control Plane surfaces and validate compatibility."""
        entries, warehouse_state, cp_state, diagnostics = discover_catalog_entries(
            self.duckdb_reader,
            self.cp_reader,
            duckdb_path_hint=str(self.profile.duckdb_path),
            cp_path_hint=str(self.profile.control_plane_path),
        )
        report = evaluate_compatibility(
            entries=entries,
            warehouse_state=warehouse_state,
            cp_state=cp_state,
            diagnostics=diagnostics,
        )
        return entries, report

    def discover_snapshot(self) -> tuple[CatalogSnapshot, CompatibilityReport]:
        """Discover catalog entries and return an immutable ``CatalogSnapshot`` + report."""
        entries, report = self.discover()
        return CatalogSnapshot.from_entries(entries), report

    def get_latest_provenance(self) -> RunProvenance | None:
        """Load provenance for the latest successful committed PFETL run, or None."""
        return get_latest_provenance(self.cp_reader)

    def get_run_provenance(self, run_id: str) -> RunProvenance | None:
        """Load provenance and parsed Settings/Rules snapshots for a specific run ID."""
        return get_run_provenance(self.cp_reader, run_id)


__all__ = ["PFETLCatalog"]
