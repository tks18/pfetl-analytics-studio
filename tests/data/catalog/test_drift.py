"""Tests for profile TOML vs archived snapshot drift evaluation."""

from __future__ import annotations

import json

from pfetl_analytics_studio.data.catalog import PFETLCatalog, RunProvenance, evaluate_profile_drift
from pfetl_analytics_studio.profile import PFETLProfile, ProfileDriftStatus


def test_drift_evaluates_match_drifted_and_missing_provenance(
    profile_with_full_atlas: PFETLProfile,
) -> None:
    unverified = evaluate_profile_drift(profile_with_full_atlas, None)
    assert unverified.status == ProfileDriftStatus.UNVERIFIED_DEFAULTS

    prov = PFETLCatalog(profile_with_full_atlas).get_latest_provenance()
    assert prov is not None

    drifted_prov = RunProvenance(
        run_id="run-drift-test",
        started_at=prov.started_at,
        finished_at=prov.finished_at,
        status=prov.status,
        commit_state=prov.commit_state,
        application_version=prov.application_version,
        schema_version=prov.schema_version,
        settings_snapshot_id=prov.settings_snapshot_id,
        rules_snapshot_id=prov.rules_snapshot_id,
        settings_payload={"general": {"base_currency": "USD"}},
        rules_payload=prov.rules_payload,
        has_settings_snapshot=True,
        has_rules_snapshot=True,
        has_execution_log=False,
        is_complete=True,
    )
    drifted_res = evaluate_profile_drift(profile_with_full_atlas, drifted_prov)
    assert drifted_res.status == ProfileDriftStatus.DRIFTED

    # Empty snapshot leaves on matching profile should not crash
    empty_snap_prov = RunProvenance(
        run_id="run-empty-snap",
        started_at=None,
        finished_at=None,
        status=None,
        commit_state=None,
        application_version=None,
        schema_version=None,
        settings_snapshot_id=None,
        rules_snapshot_id=None,
        settings_payload=None,
        rules_payload=None,
        has_settings_snapshot=False,
        has_rules_snapshot=False,
        has_execution_log=False,
        is_complete=False,
    )
    assert (
        evaluate_profile_drift(profile_with_full_atlas, empty_snap_prov).status
        == ProfileDriftStatus.UNVERIFIED_DEFAULTS
    )
    assert json.dumps(prov.settings_payload)
