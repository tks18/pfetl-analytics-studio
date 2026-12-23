"""Preflight validation, profile freezing, and run-window verification for refresh.

Owns
----
- Re-reading and fingerprinting active Settings and FinancialRules TOMLs before execution.
- Detecting mid-save temporary files, legacy-only relative database stores, and target drift.
- Validating readable verified baseline publication and inactive pipeline lock.
- Checking Core's local-naive second-precision Control Plane timestamps against spawn/exit bounds.

Does not own
------------
- Spawning Core subprocesses or coordinating UI gates (owned by `service.py`).
"""

from __future__ import annotations

import hashlib
import tomllib
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

from pfetl_analytics_studio.core_integration.models import SemanticVersion
from pfetl_analytics_studio.data import (
    ControlPlaneReader,
    DuckDBReader,
    PublicationStatus,
    probe_pipeline_lock,
    verify_publication_consistency,
)
from pfetl_analytics_studio.profile import PFETLProfile


@dataclass(frozen=True)
class PreflightBaseline:
    """Frozen immutable snapshot captured immediately before launching PFETL Core."""

    profile_id: str
    profile_label: str
    settings_path: Path
    rules_path: Path
    child_cwd: Path
    target_db_base_path: Path
    settings_sha256: str
    rules_sha256: str
    baseline_run_id: str
    baseline_published_at: str | None
    executable_version: SemanticVersion
    audit_started_at_utc: datetime
    monotonic_start: float


@dataclass(frozen=True)
class PreflightCheckResult:
    """Outcome of running refresh preflight checks against the active profile."""

    ok: bool
    baseline: PreflightBaseline | None = None
    reason: str = ""
    remediation: str = ""


def compute_file_sha256(path: Path) -> str:
    """Compute hex SHA-256 digest of a local file."""
    hasher = hashlib.sha256()
    hasher.update(path.read_bytes())
    return hasher.hexdigest()


def _detect_mid_save_tmp(paths: tuple[Path, ...]) -> str | None:
    """Return warning message if a sibling `.tmp` file suggests an interrupted TOML save."""
    for target in paths:
        candidates = (
            target.with_name(f"{target.name}.tmp"),
            target.with_suffix(".tmp"),
        )
        for candidate in candidates:
            if candidate.exists():
                return (
                    f"Detected temporary save artifact '{candidate.name}' alongside "
                    f"'{target.name}'. Wait for any editor save to finish before running."
                )
    return None


def _check_legacy_only_relative_store(
    settings_path: Path, settings_data: dict[str, Any]
) -> str | None:
    """Mirror Core's refusal when relative database files exist only at a legacy CWD path."""
    db_raw = settings_data.get("database")
    if not isinstance(db_raw, dict):
        return None
    db_section = cast("dict[str, Any]", db_raw)
    raw_base = db_section.get("target_db_base_path")
    if not isinstance(raw_base, str) or not raw_base.strip():
        return None
    base_path = Path(raw_base.strip())
    if base_path.is_absolute():
        return None

    db_name = str(db_section.get("target_db_name") or "Personal_Finance_DB.duckdb").strip()
    cp_name = str(
        db_section.get("raw_document_store_name") or "Personal_Finance_DB_Raw_Store.sqlite"
    ).strip()

    anchored = (settings_path.resolve().parent / base_path).resolve()
    legacy_cwd = (Path.cwd() / base_path).resolve()
    if anchored == legacy_cwd:
        return None

    has_anchored = (anchored / db_name).exists() or (anchored / cp_name).exists()
    has_legacy = (legacy_cwd / db_name).exists() or (legacy_cwd / cp_name).exists()
    if has_legacy and not has_anchored:
        return (
            "Existing PFETL database files were found only at the legacy working-directory-"
            f"relative path ('{legacy_cwd}'), while the settings-anchored directory "
            f"('{anchored}') has none. Pin an explicit absolute path in "
            "database.target_db_base_path before running."
        )
    return None


def run_refresh_preflight(
    active_profile: PFETLProfile,
    *,
    executable_version: SemanticVersion,
    monotonic_start: float,
) -> PreflightCheckResult:
    """Validate profile readability, target stability, lock state, and baseline publication."""
    settings_path = active_profile.settings_path.resolve()
    rules_path = active_profile.rules_path.resolve()

    if not settings_path.is_file() or not rules_path.is_file():
        return PreflightCheckResult(
            ok=False,
            reason="Active Settings or FinancialRules TOML file is missing or unreadable.",
            remediation="Verify both profile files exist and reload the profile.",
        )

    tmp_warning = _detect_mid_save_tmp((settings_path, rules_path))
    if tmp_warning is not None:
        return PreflightCheckResult(
            ok=False,
            reason=tmp_warning,
            remediation="Complete or remove the temporary save file and retry.",
        )

    try:
        settings_bytes = settings_path.read_bytes()
        settings_data: dict[str, Any] = tomllib.loads(settings_bytes.decode("utf-8"))
        rules_bytes = rules_path.read_bytes()
        _ = tomllib.loads(rules_bytes.decode("utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        return PreflightCheckResult(
            ok=False,
            reason=f"Unable to read or parse active profile TOML files: {exc}",
            remediation="Fix the configuration file in PFETL Core before running.",
        )

    legacy_err = _check_legacy_only_relative_store(settings_path, settings_data)
    if legacy_err is not None:
        return PreflightCheckResult(
            ok=False,
            reason=legacy_err,
            remediation="Update database.target_db_base_path to an absolute path in PFETL Core.",
        )

    reloaded = PFETLProfile.load(settings_path, rules_path, label=active_profile.label)
    if not reloaded.is_ok or reloaded.profile is None:
        msg = reloaded.error.message if reloaded.error else "Profile resolution failed."
        return PreflightCheckResult(
            ok=False,
            reason=msg,
            remediation="Open Core or reload the profile to resolve the error.",
        )

    fresh = reloaded.profile
    if (
        fresh.duckdb_path != active_profile.duckdb_path
        or fresh.control_plane_path != active_profile.control_plane_path
        or fresh.target_db_base_path != active_profile.target_db_base_path
    ):
        return PreflightCheckResult(
            ok=False,
            reason=(
                "The saved Settings TOML now points to a different database target than the "
                "currently loaded Studio workspace."
            ),
            remediation="Reload the profile explicitly before running the pipeline.",
        )

    if not fresh.duckdb_path.is_file() or not fresh.control_plane_path.is_file():
        return PreflightCheckResult(
            ok=False,
            reason=(
                "Warehouse or Control Plane database does not exist yet. "
                "First-run workspace creation is owned by PFETL Core."
            ),
            remediation="Open PFETL Core to perform the initial run and create the stores.",
        )

    if probe_pipeline_lock(fresh.lock_path):
        return PreflightCheckResult(
            ok=False,
            reason="PFETL Core pipeline lock is currently held by another process.",
            remediation="Wait for the running Core operation to finish and try again.",
        )

    pub_report = verify_publication_consistency(DuckDBReader(fresh), ControlPlaneReader(fresh))
    if pub_report.status != PublicationStatus.VERIFIED or not pub_report.duckdb_latest_run_id:
        return PreflightCheckResult(
            ok=False,
            reason=(
                pub_report.reason
                or f"Baseline publication is not verified (status: {pub_report.status.value})."
            ),
            remediation=(
                pub_report.remediation
                or "Recover or republish the warehouse directly in PFETL Core before refreshing."
            ),
        )

    baseline = PreflightBaseline(
        profile_id=fresh.profile_id,
        profile_label=fresh.label,
        settings_path=fresh.settings_path,
        rules_path=fresh.rules_path,
        child_cwd=fresh.settings_path.parent,
        target_db_base_path=fresh.target_db_base_path,
        settings_sha256=hashlib.sha256(settings_bytes).hexdigest(),
        rules_sha256=hashlib.sha256(rules_bytes).hexdigest(),
        baseline_run_id=pub_report.duckdb_latest_run_id,
        baseline_published_at=pub_report.duckdb_latest_published_at,
        executable_version=executable_version,
        audit_started_at_utc=datetime.now(UTC),
        monotonic_start=monotonic_start,
    )
    return PreflightCheckResult(ok=True, baseline=baseline)


def verify_local_naive_run_window(
    *,
    started_at: datetime | None,
    finished_at: datetime | None,
    spawn_local_naive: datetime,
    exit_local_naive: datetime,
) -> tuple[bool, str]:
    """Validate local-naive second-precision Control Plane timestamps against spawn/exit bounds.

    Core writes `cp_runs` timestamps using host local wall clock truncated to seconds with
    no timezone offset. Rejects timezone-aware values, missing timestamps, inverted ranges,
    and timestamps outside `[spawn_sec, exit_sec]`.
    """
    if started_at is None or finished_at is None:
        return False, "Control Plane run record is missing started_at or finished_at timestamp."
    if started_at.tzinfo is not None or finished_at.tzinfo is not None:
        return False, "Control Plane timestamps unexpectedly contain timezone offset metadata."
    if spawn_local_naive.tzinfo is not None or exit_local_naive.tzinfo is not None:
        return False, "Internal spawn/exit boundary timestamps must be local-naive."

    spawn_sec = spawn_local_naive.replace(microsecond=0)
    exit_sec = exit_local_naive.replace(microsecond=0)
    start_sec = started_at.replace(microsecond=0)
    finish_sec = finished_at.replace(microsecond=0)

    if finish_sec < start_sec:
        return False, "Control Plane finished_at precedes started_at."
    if start_sec < spawn_sec:
        return (
            False,
            f"Run started_at ({start_sec.isoformat()}) precedes pipeline spawn boundary "
            f"({spawn_sec.isoformat()}).",
        )
    if finish_sec > exit_sec:
        return (
            False,
            f"Run finished_at ({finish_sec.isoformat()}) exceeds pipeline exit boundary "
            f"({exit_sec.isoformat()}).",
        )
    return True, ""
