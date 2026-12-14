"""Read-only run provenance and typed JSON snapshot resolution."""

from __future__ import annotations

import json
from collections.abc import Mapping
from datetime import datetime
from typing import TypeGuard

from pfetl_analytics_studio.contracts.json import JsonObject
from pfetl_analytics_studio.contracts.narrowing import narrow_json_object
from pfetl_analytics_studio.data.catalog.models import RunProvenance
from pfetl_analytics_studio.data.control_plane.contracts import TypedControlPlaneQueryPort
from pfetl_analytics_studio.data.duckdb.contracts import validate_identifier
from pfetl_analytics_studio.data.errors import ControlPlaneState, PFETLDataAccessError


def _parse_iso_datetime(value: object) -> datetime | None:
    """Parse an ISO-8601 timestamp string or datetime instance safely."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            return datetime.fromisoformat(text)
        except ValueError:
            return None
    return None


def _is_object_mapping(value: object) -> TypeGuard[Mapping[object, object]]:
    """Narrow ``object`` to ``Mapping[object, object]`` for strict type checking."""
    return isinstance(value, Mapping)


def _parse_json_mapping(
    raw_payload: object,
    label: str,
    diagnostics: list[str],
) -> JsonObject | None:
    """Deserialize a canonical JSON payload string into a typed ``JsonObject``."""
    if raw_payload is None:
        diagnostics.append(f"{label} payload is NULL.")
        return None
    if _is_object_mapping(raw_payload):
        try:
            return narrow_json_object(dict(raw_payload))
        except TypeError as exc:
            diagnostics.append(f"{label} mapping is not valid JSON: {exc}")
            return None
    if not isinstance(raw_payload, str):
        diagnostics.append(f"{label} payload has unexpected type {type(raw_payload).__name__}.")
        return None
    try:
        parsed: object = json.loads(raw_payload)
    except json.JSONDecodeError as exc:
        diagnostics.append(f"Malformed {label} JSON payload: {exc}")
        return None
    try:
        return narrow_json_object(parsed)
    except TypeError as exc:
        diagnostics.append(f"{label} JSON root must be a valid JSON object: {exc}")
        return None


def load_snapshot_payload(
    cp_port: TypedControlPlaneQueryPort,
    table_name: str,
    snapshot_id: str | None,
    label: str,
    diagnostics: list[str],
) -> tuple[JsonObject | None, bool]:
    """Fetch and deserialize a single Control Plane snapshot payload."""
    if not snapshot_id:
        diagnostics.append(f"{label} ID missing on run record.")
        return None, False
    if not cp_port.table_exists(table_name):
        diagnostics.append(f"Snapshot table '{table_name}' does not exist.")
        return None, False

    try:
        safe_table = validate_identifier(table_name)
        row = cp_port.fetch_one_row(
            f'SELECT canonical_payload FROM "{safe_table}" WHERE snapshot_id = ?;',
            (snapshot_id,),
        )
    except (ValueError, PFETLDataAccessError) as exc:
        diagnostics.append(f"Error querying {label} '{snapshot_id}': {exc}")
        return None, False

    if row is None:
        diagnostics.append(f"{label} '{snapshot_id}' row missing from '{table_name}'.")
        return None, False

    parsed = _parse_json_mapping(row.get("canonical_payload"), label, diagnostics)
    return parsed, True


def get_run_provenance(
    cp_port: TypedControlPlaneQueryPort,
    run_id: str,
) -> RunProvenance | None:
    """Load provenance and parsed Settings/Rules snapshots for a specific run ID."""
    if cp_port.get_state() != ControlPlaneState.AVAILABLE:
        return None
    if not cp_port.table_exists("cp_runs"):
        return None

    try:
        run_row = cp_port.fetch_one_row(
            """
            SELECT run_id, started_at, finished_at, status, commit_state,
                   application_version, schema_version, settings_snapshot_id,
                   rules_snapshot_id, (execution_log IS NOT NULL) AS has_execution_log
            FROM cp_runs
            WHERE run_id = ?;
            """,
            (run_id,),
        )
    except PFETLDataAccessError:
        return None

    if run_row is None:
        return None

    diagnostics: list[str] = []
    set_snap_id = (
        str(run_row["settings_snapshot_id"]) if run_row.get("settings_snapshot_id") else None
    )
    rules_snap_id = str(run_row["rules_snapshot_id"]) if run_row.get("rules_snapshot_id") else None

    settings_payload, has_settings = load_snapshot_payload(
        cp_port, "cp_settings_snapshots", set_snap_id, "Settings snapshot", diagnostics
    )
    rules_payload, has_rules = load_snapshot_payload(
        cp_port, "cp_rules_snapshots", rules_snap_id, "Rules snapshot", diagnostics
    )

    is_complete = bool(
        has_settings and has_rules and settings_payload is not None and rules_payload is not None
    )

    return RunProvenance(
        run_id=str(run_row["run_id"]),
        started_at=_parse_iso_datetime(run_row.get("started_at")),
        finished_at=_parse_iso_datetime(run_row.get("finished_at")),
        status=str(run_row["status"]) if run_row.get("status") is not None else None,
        commit_state=(
            str(run_row["commit_state"]) if run_row.get("commit_state") is not None else None
        ),
        application_version=(
            str(run_row["application_version"])
            if run_row.get("application_version") is not None
            else None
        ),
        schema_version=(
            str(run_row["schema_version"]) if run_row.get("schema_version") is not None else None
        ),
        settings_snapshot_id=set_snap_id,
        rules_snapshot_id=rules_snap_id,
        settings_payload=settings_payload,
        rules_payload=rules_payload,
        has_settings_snapshot=has_settings,
        has_rules_snapshot=has_rules,
        has_execution_log=bool(run_row.get("has_execution_log")),
        is_complete=is_complete,
        diagnostics=diagnostics,
    )


def get_latest_provenance(cp_port: TypedControlPlaneQueryPort) -> RunProvenance | None:
    """Load provenance for the latest successful committed PFETL run, or None."""
    if cp_port.get_state() != ControlPlaneState.AVAILABLE:
        return None
    if not cp_port.table_exists("cp_runs"):
        return None

    try:
        row = cp_port.fetch_one_row(
            """
            SELECT run_id
            FROM cp_runs
            WHERE UPPER(status) = 'SUCCESS'
              AND UPPER(commit_state) IN ('FULLY_COMMITTED', 'CONVERGED', 'COMMITTED')
            ORDER BY finished_at DESC, started_at DESC
            LIMIT 1;
            """
        )
    except PFETLDataAccessError:
        return None

    if row is None or not row.get("run_id"):
        return None
    return get_run_provenance(cp_port, str(row["run_id"]))


__all__ = [
    "get_latest_provenance",
    "get_run_provenance",
    "load_snapshot_payload",
]
