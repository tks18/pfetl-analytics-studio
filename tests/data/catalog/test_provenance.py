"""Tests for read-only run provenance and typed JSON snapshot loading."""

from __future__ import annotations

from pfetl_analytics_studio.data.catalog import PFETLCatalog
from pfetl_analytics_studio.profile import PFETLProfile


def test_provenance_resolves_latest_and_historical_typed_snapshots(
    profile_with_full_atlas: PFETLProfile,
) -> None:
    catalog = PFETLCatalog(profile_with_full_atlas)
    latest = catalog.get_latest_provenance()
    assert latest is not None
    assert latest.run_id == "run-latest-002"
    assert latest.is_complete is True
    assert isinstance(latest.settings_payload, dict)
    assert isinstance(latest.rules_payload, dict)

    historical = catalog.get_run_provenance("run-hist-001")
    assert historical is not None
    assert historical.run_id == "run-hist-001"
    assert catalog.get_run_provenance("non-existent-run") is None
