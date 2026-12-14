"""Tests for the 82-surface PFETL catalog atlas invariants."""

from __future__ import annotations

from collections import Counter

from pfetl_analytics_studio.data.catalog import (
    SURFACE_ATLAS,
    SurfaceLayer,
    iter_classified_surfaces,
)


def test_atlas_has_exact_82_surfaces_and_layer_counts() -> None:
    specs = list(iter_classified_surfaces())
    assert len(specs) == 82
    assert len(SURFACE_ATLAS) == 82

    counts = Counter(spec.layer for spec in specs)
    assert counts[SurfaceLayer.BRONZE] == 20
    assert counts[SurfaceLayer.SILVER] == 24
    assert counts[SurfaceLayer.GOLD] == 22
    assert counts[SurfaceLayer.META] == 6
    assert counts[SurfaceLayer.CONTROL_PLANE] == 10


def test_atlas_surface_names_and_required_columns_are_valid() -> None:
    for spec in SURFACE_ATLAS.values():
        assert spec.physical_name.strip() != ""
        if spec.layer != SurfaceLayer.BRONZE:
            assert len(spec.required_columns) > 0
