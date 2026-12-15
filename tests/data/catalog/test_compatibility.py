"""Tests for pure catalog compatibility evaluation and structured diagnostics."""

from __future__ import annotations

from pfetl_analytics_studio.data.catalog import (
    SURFACE_ATLAS,
    CatalogEntry,
    ColumnInfo,
    CompatibilityStatus,
    SurfaceLayer,
    SurfaceUsageCategory,
    evaluate_compatibility,
)
from pfetl_analytics_studio.data.errors import ControlPlaneState, WarehouseState


def _entry_for(phys: str, extra_cols: tuple[str, ...] = ()) -> CatalogEntry:
    spec = SURFACE_ATLAS[phys]
    cols = [ColumnInfo(name=c, data_type="VARCHAR") for c in (*spec.required_columns, *extra_cols)]
    schema, _, table = phys.partition(".")
    if not table:
        schema, table = "control_plane", phys
    return CatalogEntry(
        schema_name=schema,
        table_name=table,
        physical_name=phys,
        layer=spec.layer,
        domain=spec.domain,
        grain=spec.grain,
        producer=spec.producer,
        columns=cols,
        row_count=10,
        classification=spec.usage,
        spec=spec,
    )


def test_compatibility_exact_match_and_additive_column_tolerance() -> None:
    entries = {
        phys: _entry_for(
            phys, extra_cols=("additive_extra_col",) if phys == "gold.core_monthly_fact" else ()
        )
        for phys in SURFACE_ATLAS
    }
    report = evaluate_compatibility(
        entries=entries,
        warehouse_state=WarehouseState.AVAILABLE,
        cp_state=ControlPlaneState.AVAILABLE,
    )
    assert report.status == CompatibilityStatus.COMPATIBLE
    assert report.is_compatible is True
    assert "additive_extra_col" in report.extra_columns["gold.core_monthly_fact"]


def test_compatibility_detects_missing_surface_column_and_unexpected_gold() -> None:
    entries = {
        phys: _entry_for(phys) for phys in SURFACE_ATLAS if phys != "gold.wealth_fire_analytics"
    }
    entries["gold.unexpected_new_mart"] = CatalogEntry(
        schema_name="gold",
        table_name="unexpected_new_mart",
        physical_name="gold.unexpected_new_mart",
        layer=SurfaceLayer.GOLD,
        domain="Wealth",
        grain="Month",
        producer="Unknown",
        columns=[ColumnInfo(name="id", data_type="INT")],
        row_count=1,
        classification=SurfaceUsageCategory.ANALYTICAL,
        spec=None,
    )
    report = evaluate_compatibility(
        entries=entries,
        warehouse_state=WarehouseState.AVAILABLE,
        cp_state=ControlPlaneState.AVAILABLE,
    )
    assert report.status == CompatibilityStatus.INCOMPATIBLE
    assert "gold.wealth_fire_analytics" in report.missing_required_surfaces
    assert "gold.unexpected_new_mart" in report.unexpected_new_surfaces
    codes = {d.code for d in report.structured_diagnostics}
    assert {"MISSING_REQUIRED_SURFACE", "UNEXPECTED_SURFACE"} <= codes


def test_locked_warehouse_is_degraded_not_incompatible() -> None:
    cp_entries = {
        phys: _entry_for(phys)
        for phys, spec in SURFACE_ATLAS.items()
        if spec.layer == SurfaceLayer.CONTROL_PLANE
    }
    report = evaluate_compatibility(
        entries=cp_entries,
        warehouse_state=WarehouseState.LOCKED,
        cp_state=ControlPlaneState.AVAILABLE,
    )
    assert report.status == CompatibilityStatus.DEGRADED
    assert report.is_compatible is False
    assert any(d.code == "WAREHOUSE_LOCKED" for d in report.structured_diagnostics)
