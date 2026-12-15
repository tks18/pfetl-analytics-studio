"""Smoke and architectural boundary tests for the Overview reference page."""

from __future__ import annotations

import ast
import re
from datetime import date
from pathlib import Path

import pytest
from nicegui import Client
from nicegui.page import page

from pfetl_analytics_studio.analytics import OverviewService, OverviewSnapshot
from pfetl_analytics_studio.context import AppContext
from pfetl_analytics_studio.data import (
    CompatibilityReport,
    CompatibilityStatus,
    ControlPlaneState,
    WarehouseState,
)
from pfetl_analytics_studio.presentation.pages.overview import render_overview_page
from pfetl_analytics_studio.semantic import FilterSet, PeriodContext, PeriodPreset
from tests.conftest import clone_profile_from_template


def _dummy_period() -> PeriodContext:
    return PeriodContext(
        preset=PeriodPreset.LATEST_COMPLETE_MONTH,
        start_date=date(2026, 3, 1),
        end_date=date(2026, 3, 31),
        label="Mar 2026",
    )


def _make_compat(
    status: CompatibilityStatus,
    warehouse_state: WarehouseState,
    diagnostics: list[str] | None = None,
) -> CompatibilityReport:
    return CompatibilityReport(
        status=status,
        is_compatible=status != CompatibilityStatus.INCOMPATIBLE,
        warehouse_state=warehouse_state,
        control_plane_state=ControlPlaneState.AVAILABLE,
        total_expected=82,
        total_discovered=82 if status == CompatibilityStatus.COMPATIBLE else 0,
        layer_counts={},
        supported_surfaces=[],
        missing_required_surfaces=[],
        unexpected_new_surfaces=[],
        missing_required_columns={},
        extra_columns={},
        diagnostics=diagnostics or [],
    )


def test_overview_page_renders_no_profile_locked_incompatible() -> None:
    """Verify Overview page renders profile-missing, locked, and incompatible states."""
    client = Client(page("/test_overview_states"))
    try:
        with client:
            render_overview_page(AppContext(profile=None, filters=FilterSet()))

            locked_ctx = AppContext(
                profile=None,
                compatibility=_make_compat(
                    CompatibilityStatus.COMPATIBLE,
                    WarehouseState.LOCKED,
                ),
                filters=FilterSet(),
            )
            render_overview_page(locked_ctx)

            incompat_ctx = AppContext(
                profile=None,
                compatibility=_make_compat(
                    CompatibilityStatus.INCOMPATIBLE,
                    WarehouseState.AVAILABLE,
                    diagnostics=["Missing gold.core_monthly_fact"],
                ),
                filters=FilterSet(),
            )
            render_overview_page(incompat_ctx)
    finally:
        client.delete()


def test_overview_page_renders_ready_and_no_run_snapshots(
    tmp_path: Path,
    full_atlas_template_dbs: tuple[Path, Path],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify Overview reference page renders both ``no_run`` and ``ready`` snapshots headlessly."""
    profile = clone_profile_from_template(
        full_atlas_template_dbs,
        tmp_path,
        label="Overview Ref Page",
    )
    ctx = AppContext(
        profile=profile,
        period_context=_dummy_period(),
        filters=FilterSet(),
    )

    def _no_run(*_args: object, **_kwargs: object) -> OverviewSnapshot:
        return OverviewSnapshot(state="no_run", diagnostics=("No completed run found.",))

    def _ready(*_args: object, **_kwargs: object) -> OverviewSnapshot:
        return OverviewSnapshot(
            state="ready",
            period_label="Mar 2026",
            chart_window_label="Trailing 12M to Mar 2026",
        )

    client = Client(page("/test_overview_snapshots"))
    try:
        monkeypatch.setattr(OverviewService, "get_snapshot", staticmethod(_no_run))
        with client:
            render_overview_page(ctx)

        monkeypatch.setattr(OverviewService, "get_snapshot", staticmethod(_ready))
        with client:
            render_overview_page(ctx)
    finally:
        client.delete()


def test_presentation_package_has_no_db_readers_or_raw_sql_or_raw_plotly() -> None:
    """Verify ``presentation/`` has no concrete DB readers, raw SQL, or raw Plotly dicts."""
    pres_root = (
        Path(__file__).resolve().parents[2] / "src" / "pfetl_analytics_studio" / "presentation"
    )
    for py_file in sorted(pres_root.rglob("*.py")):
        src = py_file.read_text(encoding="utf-8")
        assert re.search(r"\bSELECT\b.+\bFROM\b", src, re.IGNORECASE) is None
        tree = ast.parse(src, filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(("sqlite3", "duckdb", "plotly"))
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith(("sqlite3", "duckdb", "plotly"))
                assert "DuckDBReader" not in [a.name for a in node.names]
                assert "ControlPlaneReader" not in [a.name for a in node.names]
