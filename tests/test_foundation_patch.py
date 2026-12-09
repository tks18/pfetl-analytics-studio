"""Regression tests for Pre-Phase-9 foundation fixes (session, catalog, runs, and MetricOrigin)."""

from __future__ import annotations

import sqlite3
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import duckdb
import pytest

from pfetl_analytics_studio.analytics import HouseholdAnalytics, OverviewService
from pfetl_analytics_studio.app import render_navigation_drawer
from pfetl_analytics_studio.context import AppSessionManager, RunSelectionMode
from pfetl_analytics_studio.data import CatalogSnapshot, DuckDBReader, DuckDBSession, PFETLCatalog
from pfetl_analytics_studio.pages.household import render_household_page
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.semantic import (
    DEFAULT_DATASETS,
    FilterField,
    FilterSet,
    FilterSpec,
    MetricAggregation,
    MetricFormat,
    MetricOrigin,
    MetricSpec,
    PeriodPreset,
    PeriodRequest,
    PeriodResolver,
)
from tests.fixtures.build_fixture_databases import (
    create_full_atlas_databases,
    seed_overview_gold_tables,
)


def _isolated_profile(tmp_path: Path) -> PFETLProfile:
    base_dir = tmp_path / "outputs"
    duck_path, cp_path = create_full_atlas_databases(base_dir)
    seed_overview_gold_tables(duck_path)
    settings_path = tmp_path / "settings.toml"
    settings_path.write_text(
        f"""
[database]
target_db_base_path = "{base_dir.as_posix()}"
target_db_name = "{duck_path.name}"
raw_document_store_name = "{cp_path.name}"
disable_file_discoverer = false
""",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.toml"
    rules_path.write_text('DEFAULT_CURRENCY_ID = "INR_INR"\n', encoding="utf-8")
    loaded = PFETLProfile.load(settings_path, rules_path, label="Foundation Test")
    assert loaded.profile is not None
    return loaded.profile


def test_duckdb_session_reuses_single_connection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify `DuckDBReader.session()` opens DuckDB once across multiple snapshot queries."""
    prof = _isolated_profile(tmp_path)
    reader = DuckDBReader(prof)
    open_calls = 0
    orig_connect = duckdb.connect

    def _counted_connect(*args: Any, **kwargs: Any) -> duckdb.DuckDBPyConnection:
        nonlocal open_calls
        open_calls += 1
        return orig_connect(*args, **kwargs)

    monkeypatch.setattr(duckdb, "connect", _counted_connect)
    with reader.session() as db:
        assert db.table_exists("gold", "core_monthly_fact") is True
        assert db.fetch_one("SELECT COUNT(*) AS n FROM gold.core_monthly_fact;") is not None
        assert db.fetch_all('SELECT "MONTH_END_DATE" FROM gold.core_monthly_fact LIMIT 2;')
    assert open_calls == 1


def test_catalog_snapshot_avoids_information_schema_probes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify `CatalogSnapshot` answers capability checks without querying `information_schema`."""
    prof = _isolated_profile(tmp_path)
    entries, _ = PFETLCatalog(prof).discover()
    snap = CatalogSnapshot.from_entries(entries)
    assert snap.has_surface("gold.core_monthly_fact") is True
    assert snap.has_column("gold.core_monthly_fact", "Total_Net_Worth_Market") is True
    assert snap.has_column("gold.core_monthly_fact", "NonExistentCol") is False

    period = PeriodResolver(DuckDBReader(prof)).resolve(
        PeriodRequest(preset=PeriodPreset.LATEST_COMPLETE_MONTH)
    )

    orig_fetch = DuckDBSession.fetch_one

    def _guarded_fetch(
        self: DuckDBSession,
        sql: str,
        params: Sequence[Any] | dict[str, Any] = (),
    ) -> dict[str, Any] | None:
        assert "information_schema" not in sql.lower()
        return orig_fetch(self, sql, params)

    monkeypatch.setattr(DuckDBSession, "fetch_one", _guarded_fetch)
    ov = OverviewService.get_snapshot(prof, period, catalog_snapshot=snap)
    assert ov.state == "ready"


def test_historical_run_separation_and_freshness_invalidation(tmp_path: Path) -> None:
    """Verify historical inspection never alters analytical_run_id and new runs invalidate cache."""
    prof = _isolated_profile(tmp_path)
    session = AppSessionManager(initial_profile=prof)
    ctx = session.ensure_hydrated()
    assert ctx.analytical_run_id == "run-latest-002"
    assert ctx.catalog_snapshot is not None

    # Selecting an older run for Operations inspection leaves analytical_run_id untouched
    ctx_hist = session.select_run("run-001")
    assert ctx_hist.run_mode == RunSelectionMode.HISTORICAL_RUN
    assert ctx_hist.historical_inspection_run_id == "run-001"
    assert ctx_hist.analytical_run_id == "run-latest-002"
    assert ctx_hist.effective_run_id == "run-latest-002"

    # Insert a newer SUCCESS run in SQLite Control Plane -> check_run_freshness invalidates cache
    scon = sqlite3.connect(prof.control_plane_path)
    try:
        scon.execute(
            """
            INSERT INTO cp_runs (
                run_id, started_at, finished_at, status, commit_state, application_version
            ) VALUES (
                'run-latest-003', '2026-11-25T20:00:00Z', '2026-11-25T20:05:00Z',
                'SUCCESS', 'COMMITTED', 'v12.0.0'
            );
            """
        )
        scon.commit()
    finally:
        scon.close()

    assert session.check_run_freshness() is True
    assert session.context.analytical_run_id == "run-latest-003"


def test_metric_origin_distinguishes_core_and_derived() -> None:
    """Verify `MetricSpec` carries explicit `MetricOrigin` (`CORE` vs `STUDIO_DERIVED`)."""
    ds = DEFAULT_DATASETS.get("core_monthly_fact")
    assert ds.id == "core_monthly_fact"
    derived = MetricSpec(
        id="derived_share",
        label="Derived Share",
        dataset="core_monthly_fact",
        expression='"Total_Income"',
        aggregation=MetricAggregation.LATEST,
        format=MetricFormat.PERCENT,
        unit="percent",
        allowed_dimensions=("MONTH_START_DATE", "MONTH_END_DATE"),
        additive=False,
        description="Presentation-only derived share.",
        origin=MetricOrigin.STUDIO_DERIVED,
    )
    assert derived.origin == MetricOrigin.STUDIO_DERIVED


def test_household_lazy_tab_skips_expense_on_initial_load(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify opening Household executes Income only and zero Expense queries until tab click."""
    from nicegui import Client
    from nicegui.page import page

    prof = _isolated_profile(tmp_path)
    session = AppSessionManager(initial_profile=prof)
    ctx = session.ensure_hydrated()
    expense_calls = 0

    def _spy_expense(*args: Any, **kwargs: Any) -> Any:
        nonlocal expense_calls
        expense_calls += 1
        return None

    monkeypatch.setattr(HouseholdAnalytics, "expense_summary", _spy_expense)
    client = Client(page("/test_lazy_household"))
    try:
        with client:
            render_household_page(ctx, cache=session.cache)
    finally:
        client.delete()
    assert expense_calls == 0


def test_household_preserves_active_tab_across_period_and_filter_changes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Verify `active_tabs` persists across period/filter updates and skips unopened Income."""
    from nicegui import Client
    from nicegui.page import page

    prof = _isolated_profile(tmp_path)
    session = AppSessionManager(initial_profile=prof)
    session.ensure_hydrated()
    session.set_active_tab("household", "expense")
    ctx_after = session.set_period(PeriodRequest(preset=PeriodPreset.LATEST_COMPLETE_MONTH))
    assert ctx_after.active_tabs["household"] == "expense"

    income_calls = 0

    def _spy_income(*args: Any, **kwargs: Any) -> Any:
        nonlocal income_calls
        income_calls += 1
        return None

    monkeypatch.setattr(HouseholdAnalytics, "income_summary", _spy_income)
    client = Client(page("/test_preserve_tab_household"))
    try:
        with client:
            render_household_page(
                ctx_after,
                cache=session.cache,
                initial_tab=ctx_after.active_tabs.get("household", "income"),
            )
    finally:
        client.delete()
    assert income_calls == 0


def test_sidebar_collapsed_persists_across_period_filter_and_drawer_render(tmp_path: Path) -> None:
    """Verify collapsed icon-rail state survives period/filter/profile updates and renders mini."""
    from nicegui import Client, ui
    from nicegui.page import page

    prof = _isolated_profile(tmp_path)
    session = AppSessionManager(initial_profile=prof)
    session.ensure_hydrated()
    assert session.context.sidebar_collapsed is False

    session.set_sidebar_collapsed(True)
    ctx_after_period = session.set_period(PeriodRequest(preset=PeriodPreset.LATEST_COMPLETE_MONTH))
    ctx_after_filter = session.set_filters(
        FilterSet(filters=(FilterSpec(field=FilterField.ASSET_GROUP, value="Equity"),))
    )
    ctx_after_switch = session.switch_profile(prof, hydrate=False)

    assert ctx_after_period.sidebar_collapsed is True
    assert ctx_after_filter.sidebar_collapsed is True
    assert ctx_after_switch.sidebar_collapsed is True

    client = Client(page("/test_sidebar_mini_rail"))
    try:
        with client:
            with ui.header():
                pass
            drawer = render_navigation_drawer("household", ctx_after_filter)
            props: dict[str, Any] = dict(drawer.props)
            assert props.get("mini") is True
            assert props.get(":mini-width") == "64"
            assert props.get("model-value") is True
    finally:
        client.delete()


def test_warehouse_scope_precedence_and_stale_read_guards(tmp_path: Path) -> None:
    """Verify 8-step access precedence, success-with-uncommitted-status, late generation, and old-selected/no-current."""
    from pfetl_analytics_studio.context import (
        WarehouseAccess,
        WarehouseScopeReason,
    )
    from pfetl_analytics_studio.data import build_cache_key

    # 1. No profile
    empty_session = AppSessionManager(initial_profile=None)
    assert empty_session.context.warehouse_scope.access == WarehouseAccess.BLOCKED
    assert empty_session.context.warehouse_scope.reason == WarehouseScopeReason.NO_PROFILE
    assert empty_session.context.effective_run_id is None

    # 2. Current committed warehouse
    prof = _isolated_profile(tmp_path)
    # Ensure isolated profile has all required atlas columns and no pre-seeded failed attempt
    dcon = duckdb.connect(str(prof.duckdb_path))
    try:
        dcon.execute(
            'ALTER TABLE gold.cashflow_income_breakdown ADD COLUMN IF NOT EXISTS "CATEGORY_ID" VARCHAR;'
        )
        dcon.execute(
            'ALTER TABLE gold.cashflow_expense_breakdown ADD COLUMN IF NOT EXISTS "CATEGORY_ID" VARCHAR;'
        )
        dcon.execute(
            "ALTER TABLE gold.tax_financial_year_summary "
            'ADD COLUMN IF NOT EXISTS "Total_Ledger_Income" DOUBLE;'
        )
        dcon.execute(
            "ALTER TABLE gold.tax_financial_year_summary "
            'ADD COLUMN IF NOT EXISTS "Total_Investment_Gain_Loss" DOUBLE;'
        )
    finally:
        dcon.close()
    scon = sqlite3.connect(prof.control_plane_path)
    try:
        scon.execute("DELETE FROM cp_runs WHERE run_id = 'run-failed-003';")
        scon.commit()
    finally:
        scon.close()

    session = AppSessionManager(initial_profile=prof)
    ctx = session.ensure_hydrated()
    assert ctx.warehouse_scope.access == WarehouseAccess.READY
    assert ctx.warehouse_scope.reason == WarehouseScopeReason.CURRENT
    gen_initial = ctx.warehouse_scope.generation

    # Explicit refresh increments generation even with unchanged heads
    refreshed = session.refresh()
    assert refreshed.warehouse_scope.generation == gen_initial + 1
    gen_before_read = refreshed.warehouse_scope.generation

    # 3. Late generation response: scoped cache refuses writes after generation changes
    scoped = session.scoped_cache(refreshed.warehouse_scope)
    key = build_cache_key(prof.profile_id, refreshed.effective_run_id or "none", "test_q")
    session.refresh()
    assert session.context.warehouse_scope.generation == gen_before_read + 1
    scoped.set(key, {"stale": True})
    assert session.cache.get(key) is None

    # 4. Failed precommit -> limited with prior committed run
    scon = sqlite3.connect(prof.control_plane_path)
    try:
        scon.execute(
            """
            INSERT INTO cp_runs (
                run_id, started_at, finished_at, status, commit_state, application_version
            ) VALUES (
                'run-failed-pre', '2026-11-26T10:00:00Z', '2026-11-26T10:01:00Z',
                'FAILED', 'ROLLED_BACK', 'v12.3.2'
            );
            """
        )
        scon.commit()
    finally:
        scon.close()
    assert session.check_run_freshness() is True
    assert session.context.warehouse_scope.access == WarehouseAccess.LIMITED
    assert session.context.warehouse_scope.reason == WarehouseScopeReason.FAILED_BEFORE_COMMIT
    assert session.context.effective_run_id == "run-latest-002"

    # 5. Success with uncommitted status -> ambiguous_commit (blocked)
    scon = sqlite3.connect(prof.control_plane_path)
    try:
        scon.execute(
            """
            INSERT INTO cp_runs (
                run_id, started_at, finished_at, status, commit_state, application_version
            ) VALUES (
                'run-success-uncommitted', '2026-11-27T10:00:00Z', '2026-11-27T10:01:00Z',
                'SUCCESS', 'STARTED', 'v12.3.2'
            );
            """
        )
        scon.commit()
    finally:
        scon.close()
    assert session.check_run_freshness() is True
    ctx_amb = session.context
    assert ctx_amb.warehouse_scope.access == WarehouseAccess.BLOCKED
    assert ctx_amb.warehouse_scope.reason == WarehouseScopeReason.AMBIGUOUS_COMMIT

    # 6. Lock takes precedence over everything else
    prof.lock_path.write_text("LOCK", encoding="utf-8")
    try:
        assert session.check_run_freshness() is True
        ctx_locked = session.context
        assert ctx_locked.warehouse_scope.access == WarehouseAccess.BLOCKED
        assert ctx_locked.warehouse_scope.reason == WarehouseScopeReason.WAREHOUSE_LOCKED
    finally:
        prof.lock_path.unlink()

    # 7. Old selected run with no committed current run -> effective_run_id remains None
    scon = sqlite3.connect(prof.control_plane_path)
    try:
        scon.execute("UPDATE cp_runs SET status = 'FAILED', commit_state = 'ROLLED_BACK';")
        scon.commit()
    finally:
        scon.close()
    session.refresh()
    ctx_missing = session.context
    assert ctx_missing.warehouse_scope.access == WarehouseAccess.BLOCKED
    assert ctx_missing.warehouse_scope.reason == WarehouseScopeReason.MISSING_COMMITTED_PROVENANCE
    ctx_hist = session.select_run("run-001")
    assert ctx_hist.historical_inspection_run_id == "run-001"
    assert ctx_hist.effective_run_id is None
