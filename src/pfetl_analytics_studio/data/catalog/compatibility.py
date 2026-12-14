"""Pure compatibility evaluation comparing discovered surfaces against the atlas."""

from __future__ import annotations

from collections.abc import Mapping

from pfetl_analytics_studio.data.catalog.atlas import SURFACE_ATLAS
from pfetl_analytics_studio.data.catalog.models import (
    CatalogEntry,
    CompatibilityDiagnostic,
    CompatibilityReport,
    CompatibilityStatus,
    SurfaceLayer,
    SurfaceSpec,
)
from pfetl_analytics_studio.data.errors import ControlPlaneState, WarehouseState


def evaluate_compatibility(
    entries: Mapping[str, CatalogEntry],
    warehouse_state: WarehouseState,
    cp_state: ControlPlaneState,
    diagnostics: list[str] | None = None,
    atlas: Mapping[str, SurfaceSpec] | None = None,
) -> CompatibilityReport:
    """Evaluate discovered catalog entries against ``SURFACE_ATLAS`` expectations."""
    expected_atlas = atlas if atlas is not None else SURFACE_ATLAS
    diag_messages = list(diagnostics) if diagnostics is not None else []
    structured: list[CompatibilityDiagnostic] = []

    layer_counts: dict[SurfaceLayer, int] = {layer: 0 for layer in SurfaceLayer}
    supported_surfaces: list[str] = []
    unexpected_new_surfaces: list[str] = []
    missing_required_columns: dict[str, list[str]] = {}
    extra_columns: dict[str, list[str]] = {}

    for phys, entry in sorted(entries.items()):
        layer_counts[entry.layer] += 1
        spec = expected_atlas.get(phys) if atlas is not None else entry.spec
        if spec is None:
            unexpected_new_surfaces.append(phys)
            msg = f"Unclassified new surface detected: '{phys}'."
            diag_messages.append(msg)
            structured.append(
                CompatibilityDiagnostic(
                    code="UNEXPECTED_SURFACE",
                    status=CompatibilityStatus.INCOMPATIBLE,
                    surface=phys,
                    message=msg,
                )
            )
            continue

        supported_surfaces.append(phys)
        actual_cols = {c.name for c in entry.columns}
        missing_cols = [c for c in spec.required_columns if c not in actual_cols]
        if missing_cols:
            missing_required_columns[phys] = missing_cols
            msg = f"Surface '{phys}' missing required columns: {', '.join(missing_cols)}"
            diag_messages.append(msg)
            for col_name in missing_cols:
                structured.append(
                    CompatibilityDiagnostic(
                        code="MISSING_REQUIRED_COLUMN",
                        status=CompatibilityStatus.INCOMPATIBLE,
                        surface=phys,
                        column=col_name,
                        message=msg,
                    )
                )

        if spec.required_columns:
            req_set = set(spec.required_columns)
            extras = [c.name for c in entry.columns if c.name not in req_set]
            if extras:
                extra_columns[phys] = extras

    missing_required_surfaces: list[str] = []
    duckdb_available = warehouse_state == WarehouseState.AVAILABLE
    cp_available = cp_state == ControlPlaneState.AVAILABLE

    for phys, spec in sorted(expected_atlas.items()):
        if not spec.required:
            continue
        if spec.layer == SurfaceLayer.CONTROL_PLANE and not cp_available:
            continue
        if spec.layer != SurfaceLayer.CONTROL_PLANE and not duckdb_available:
            continue
        if phys not in entries:
            missing_required_surfaces.append(phys)
            msg = f"Required upstream surface missing: '{phys}'."
            diag_messages.append(msg)
            structured.append(
                CompatibilityDiagnostic(
                    code="MISSING_REQUIRED_SURFACE",
                    status=CompatibilityStatus.INCOMPATIBLE,
                    surface=phys,
                    message=msg,
                )
            )

    has_structural_failure = bool(
        unexpected_new_surfaces or missing_required_surfaces or missing_required_columns
    )
    if has_structural_failure:
        status = CompatibilityStatus.INCOMPATIBLE
        is_compatible = False
    elif not duckdb_available or not cp_available:
        status = CompatibilityStatus.DEGRADED
        is_compatible = False
        if warehouse_state == WarehouseState.LOCKED:
            structured.append(
                CompatibilityDiagnostic(
                    code="WAREHOUSE_LOCKED",
                    status=CompatibilityStatus.DEGRADED,
                    surface="duckdb",
                    message="DuckDB warehouse is locked by PFETL pipeline.lock.",
                )
            )
    else:
        status = CompatibilityStatus.COMPATIBLE
        is_compatible = True

    return CompatibilityReport(
        status=status,
        is_compatible=is_compatible,
        warehouse_state=warehouse_state,
        control_plane_state=cp_state,
        total_expected=len(expected_atlas),
        total_discovered=len(entries),
        layer_counts=layer_counts,
        supported_surfaces=supported_surfaces,
        missing_required_surfaces=missing_required_surfaces,
        unexpected_new_surfaces=unexpected_new_surfaces,
        missing_required_columns=missing_required_columns,
        extra_columns=extra_columns,
        diagnostics=diag_messages,
        structured_diagnostics=structured,
    )


__all__ = ["evaluate_compatibility"]
