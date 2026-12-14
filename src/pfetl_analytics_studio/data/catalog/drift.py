"""Profile configuration vs archived run-snapshot drift evaluation."""

from __future__ import annotations

import tomllib
from collections.abc import Mapping, Sequence
from typing import TypeGuard

from pfetl_analytics_studio.contracts.narrowing import narrow_json_object
from pfetl_analytics_studio.data.catalog.models import DriftCheckResult, RunProvenance
from pfetl_analytics_studio.profile import PFETLProfile, ProfileDriftStatus


def _is_str_mapping(value: object) -> TypeGuard[Mapping[str, object]]:
    """Narrow ``object`` to ``Mapping[str, object]`` for strict type checking."""
    return isinstance(value, Mapping)


def _is_object_list(value: object) -> TypeGuard[Sequence[object]]:
    """Narrow ``object`` to ``Sequence[object]`` (excluding strings/bytes)."""
    return isinstance(value, list)


def _flatten_leaves(data: Mapping[str, object], prefix: str = "") -> dict[str, object]:
    """Flatten nested mappings into dotted leaf key paths."""
    leaves: dict[str, object] = {}
    for key, val in data.items():
        path = f"{prefix}.{key}" if prefix else str(key)
        if _is_str_mapping(val) and val:
            leaves.update(_flatten_leaves(val, path))
        else:
            leaves[path] = val
    return leaves


def _values_equivalent(toml_val: object, snapshot_val: object) -> bool:
    """Compare a raw TOML leaf value against a serialized snapshot leaf value."""
    if toml_val == snapshot_val:
        return True
    if (
        isinstance(toml_val, (int, float))
        and not isinstance(toml_val, bool)
        and isinstance(snapshot_val, (int, float))
        and not isinstance(snapshot_val, bool)
    ):
        return float(toml_val) == float(snapshot_val)
    if isinstance(toml_val, str) and isinstance(snapshot_val, str):
        norm_toml = toml_val.strip().replace("\\", "/").rstrip("/")
        norm_snap = snapshot_val.strip().replace("\\", "/").rstrip("/")
        if norm_toml.lower() == norm_snap.lower():
            return True
    if _is_object_list(toml_val) and _is_object_list(snapshot_val):
        return len(toml_val) == len(snapshot_val) and all(
            _values_equivalent(a, b) for a, b in zip(toml_val, snapshot_val, strict=True)
        )
    if not isinstance(toml_val, (str, int, float, bool, list, dict)) and isinstance(
        snapshot_val, str
    ):
        iso_fn = getattr(toml_val, "isoformat", None)
        if callable(iso_fn):
            return str(iso_fn()) == snapshot_val
    return False


def evaluate_profile_drift(
    profile: PFETLProfile,
    provenance: RunProvenance | None,
) -> DriftCheckResult:
    """Compare explicit leaves in selected Settings/Rules TOMLs against latest run snapshots.

    Parameters
    ----------
    profile : PFETLProfile
        Active resolved PFETL profile pointing to local Settings and Rules TOMLs.
    provenance : RunProvenance | None
        Latest committed run provenance carrying deserialized Settings and Rules snapshots.

    Returns
    -------
    DriftCheckResult
        Drift classification (`MATCH`, `DRIFTED`, or `UNVERIFIED_DEFAULTS`) and diff details.
    """
    if provenance is None:
        return DriftCheckResult(
            status=ProfileDriftStatus.UNVERIFIED_DEFAULTS,
            details=["No successful committed run found in Control Plane to verify drift."],
        )
    if provenance.settings_payload is None or provenance.rules_payload is None:
        return DriftCheckResult(
            status=ProfileDriftStatus.UNVERIFIED_DEFAULTS,
            details=[
                f"Snapshot payload incomplete for run '{provenance.run_id}'; drift unverified."
            ],
        )

    try:
        raw_settings = narrow_json_object(
            _normalize_toml_tree(tomllib.loads(profile.settings_path.read_text("utf-8")))
        )
        raw_rules = narrow_json_object(
            _normalize_toml_tree(tomllib.loads(profile.rules_path.read_text("utf-8")))
        )
    except (OSError, tomllib.TOMLDecodeError, TypeError) as exc:
        return DriftCheckResult(
            status=ProfileDriftStatus.UNVERIFIED_DEFAULTS,
            details=[f"Unable to parse selected TOMLs during drift comparison: {exc}"],
        )

    drifted: list[str] = []
    defaults_only: list[str] = []
    pairs: tuple[tuple[str, Mapping[str, object], Mapping[str, object]], ...] = (
        ("settings", raw_settings, provenance.settings_payload),
        ("rules", raw_rules, provenance.rules_payload),
    )

    for scope_name, toml_map, snap_map in pairs:
        toml_leaves = _flatten_leaves(toml_map)
        snap_leaves = _flatten_leaves(snap_map)

        for key_path, toml_val in sorted(toml_leaves.items()):
            if key_path not in snap_leaves:
                if isinstance(toml_val, dict) and any(
                    k.startswith(f"{key_path}.") for k in snap_leaves
                ):
                    continue
                drifted.append(f"{scope_name}.{key_path}: present in TOML, absent from snapshot")
            elif not _values_equivalent(toml_val, snap_leaves[key_path]):
                drifted.append(
                    f"{scope_name}.{key_path}: TOML={toml_val!r} != snapshot={snap_leaves[key_path]!r}"
                )

        for key_path in sorted(snap_leaves):
            if key_path not in toml_leaves:
                defaults_only.append(f"{scope_name}.{key_path}")

    if drifted:
        return DriftCheckResult(status=ProfileDriftStatus.DRIFTED, details=drifted)
    if defaults_only:
        summary = defaults_only[:10]
        if len(defaults_only) > 10:
            summary.append(f"... and {len(defaults_only) - 10} additional effective defaults")
        return DriftCheckResult(status=ProfileDriftStatus.UNVERIFIED_DEFAULTS, details=summary)
    return DriftCheckResult(status=ProfileDriftStatus.MATCH, details=[])


def _normalize_toml_tree(value: object) -> object:
    """Convert non-JSON TOML scalars (e.g. ``date``/``datetime``) to ISO strings."""
    if _is_str_mapping(value):
        return {str(k): _normalize_toml_tree(v) for k, v in value.items()}
    if _is_object_list(value):
        return [_normalize_toml_tree(item) for item in value]
    if not isinstance(value, (str, int, float, bool)) and value is not None:
        iso_fn = getattr(value, "isoformat", None)
        if callable(iso_fn):
            return str(iso_fn())
    return value


__all__ = ["evaluate_profile_drift"]
