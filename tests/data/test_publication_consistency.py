"""Regression tests for authoritative DuckDB-to-Control-Plane publication consistency."""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

import duckdb
import pytest

from pfetl_analytics_studio.analytics.overview import OverviewService
from pfetl_analytics_studio.context import AppSessionManager
from pfetl_analytics_studio.data import (
    CompatibilityStatus,
    ControlPlaneReader,
    DuckDBReader,
    PFETLCatalog,
    PublicationConsistencyError,
    PublicationConsistencyReport,
    PublicationStatus,
    verify_publication_consistency,
)
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.reports.models import (
    ReportDefinition,
    TableBlock,
)
from pfetl_analytics_studio.reports.service import ReportService
from pfetl_analytics_studio.semantic import PeriodPreset, PeriodRequest, PeriodResolver
from tests.fixtures.build_fixture_databases import (
    create_full_atlas_databases,
    seed_calendar_and_gold_months,
)


def _create_isolated_profile(tmp_path: Path) -> PFETLProfile:
    """Create a disposable full-atlas profile with seeded calendar and monthly rows."""
    base_dir = tmp_path / "pub_outputs"
    duck_path, cp_path = create_full_atlas_databases(base_dir)
    seed_calendar_and_gold_months(duck_path)

    settings_path = tmp_path / "settings.toml"
    rules_path = tmp_path / "rules.toml"
    settings_path.write_text(
        f'[database]\ntarget_db_base_path = "{base_dir.as_posix()}"\n'
        f'target_db_name = "{duck_path.name}"\n'
        f'raw_document_store_name = "{cp_path.name}"\n',
        encoding="utf-8",
    )
    rules_path.write_text('DEFAULT_CURRENCY_ID = "INR_INR"\n', encoding="utf-8")
    loaded = PFETLProfile.load(settings_path, rules_path, label="Publication Test")
    assert loaded.profile is not None
    return loaded.profile


def _insert_interrupted_run_b(profile: PFETLProfile) -> None:
    """Simulate Core terminating after DuckDB commit of Run B before SQLite finalization."""
    dcon = duckdb.connect(str(profile.duckdb_path))
    try:
        dcon.execute(
            """
            INSERT INTO meta.m_Publication_State (run_id, published_at, schema_version, status)
            VALUES ('run-interrupted-b', TIMESTAMP '2026-12-21 12:00:00', 'v3', 'COMMITTED');
            """
        )
        dcon.execute('UPDATE gold.core_monthly_fact SET "Total_Income" = 123456.0;')
    finally:
        dcon.close()

    scon = sqlite3.connect(profile.control_plane_path)
    try:
        scon.execute(
            """
            INSERT INTO cp_runs (
                run_id, started_at, finished_at, status, commit_state,
                application_version, schema_version, settings_snapshot_id,
                rules_snapshot_id, execution_log
            ) VALUES (
                'run-interrupted-b', '2026-12-21T11:59:00', NULL,
                'STARTED', 'IN_PROGRESS', 'v13.0.3', 'v3',
                'snap_set_latest', 'snap_rule_latest', NULL
            );
            """
        )
        scon.commit()
    finally:
        scon.close()


def test_interrupted_commit_blocks_catalog_overview_and_reports(tmp_path: Path) -> None:
    """Run B committed in DuckDB with STARTED in SQLite must never report under Run A."""
    profile = _create_isolated_profile(tmp_path)
    _insert_interrupted_run_b(profile)

    pub = verify_publication_consistency(DuckDBReader(profile), ControlPlaneReader(profile))
    assert pub.status == PublicationStatus.INCONSISTENT
    assert pub.requires_recovery is True
    assert pub.duckdb_latest_run_id == "run-interrupted-b"
    assert pub.sqlite_latest_committed_run_id == "run-latest-002"
    assert "run-interrupted-b" in pub.reason
    assert "run-latest-002" in pub.reason

    catalog = PFETLCatalog(profile)
    _, compat = catalog.discover()
    assert compat.status == CompatibilityStatus.INCOMPATIBLE
    assert compat.is_compatible is False
    assert compat.publication is not None
    assert compat.publication.requires_recovery is True

    session = AppSessionManager(initial_profile=profile)
    ctx = session.ensure_hydrated()
    assert ctx.is_publication_inconsistent is True
    assert ctx.is_incompatible is True

    period = PeriodResolver(DuckDBReader(profile)).resolve(
        PeriodRequest(
            preset=PeriodPreset.CUSTOM,
            custom_start=date(2026, 10, 1),
            custom_end=date(2026, 10, 31),
        )
    )
    snap = OverviewService.get_snapshot(
        profile,
        period,
        run_id=ctx.analytical_run_id,
        compatibility=ctx.compatibility,
    )
    assert snap.state != "ready"
    assert snap.primary_kpis == ()

    report_def = ReportDefinition(
        id="test_pub_guard",
        name="Publication Guard Test",
        blocks=(
            TableBlock(
                block_id="tbl",
                source_id="table.core_monthly_fact",
                title="Core Monthly",
            ),
        ),
    )
    with pytest.raises(PublicationConsistencyError, match="run-interrupted-b"):
        ReportService().render(report_def, ctx)


def test_recovery_convergence_restores_verified_state(tmp_path: Path) -> None:
    """Completing Run B in SQLite automatically clears the recovery block on freshness check."""
    profile = _create_isolated_profile(tmp_path)
    _insert_interrupted_run_b(profile)

    session = AppSessionManager(initial_profile=profile)
    ctx_blocked = session.ensure_hydrated()
    assert ctx_blocked.is_publication_inconsistent is True

    scon = sqlite3.connect(profile.control_plane_path)
    try:
        scon.execute(
            """
            UPDATE cp_runs
            SET status = 'SUCCESS',
                commit_state = 'FULLY_COMMITTED',
                finished_at = '2026-12-21T12:01:00'
            WHERE run_id = 'run-interrupted-b';
            """
        )
        scon.commit()
    finally:
        scon.close()

    assert session.check_run_freshness() is True
    ctx_recovered = session.context
    assert ctx_recovered.is_publication_inconsistent is False
    assert ctx_recovered.publication_report is not None
    assert ctx_recovered.publication_report.status == PublicationStatus.VERIFIED
    assert ctx_recovered.publication_report.duckdb_latest_run_id == "run-interrupted-b"
    assert ctx_recovered.effective_run_id == "run-interrupted-b"


def test_empty_noncommitted_tie_and_missing_cp_fail_closed(tmp_path: Path) -> None:
    """Empty table, non-COMMITTED row, timestamp tie, and missing CP run all fail closed."""
    profile = _create_isolated_profile(tmp_path)
    duck_reader = DuckDBReader(profile)
    cp_reader = ControlPlaneReader(profile)

    # 1. Empty m_Publication_State table
    dcon = duckdb.connect(str(profile.duckdb_path))
    try:
        dcon.execute("DELETE FROM meta.m_Publication_State;")
    finally:
        dcon.close()
    assert verify_publication_consistency(duck_reader, cp_reader).requires_recovery is True

    # 2. Non-COMMITTED latest status
    dcon = duckdb.connect(str(profile.duckdb_path))
    try:
        dcon.execute(
            """
            INSERT INTO meta.m_Publication_State
            VALUES ('run-latest-002', TIMESTAMP '2026-11-24 14:00:10', 'v3', 'PENDING');
            """
        )
    finally:
        dcon.close()
    assert verify_publication_consistency(duck_reader, cp_reader).requires_recovery is True

    # 3. Ambiguous timestamp tie between two distinct run IDs
    dcon = duckdb.connect(str(profile.duckdb_path))
    try:
        dcon.execute("DELETE FROM meta.m_Publication_State;")
        dcon.execute(
            """
            INSERT INTO meta.m_Publication_State VALUES
                ('run-latest-002', TIMESTAMP '2026-11-24 14:00:10', 'v3', 'COMMITTED'),
                ('run-hist-001',   TIMESTAMP '2026-11-24 14:00:10', 'v3', 'COMMITTED');
            """
        )
    finally:
        dcon.close()
    tie_report = verify_publication_consistency(duck_reader, cp_reader)
    assert tie_report.requires_recovery is True
    assert "Ambiguous" in tie_report.reason

    # 4. DuckDB latest run missing from Control Plane
    dcon = duckdb.connect(str(profile.duckdb_path))
    try:
        dcon.execute("DELETE FROM meta.m_Publication_State;")
        dcon.execute(
            """
            INSERT INTO meta.m_Publication_State
            VALUES ('run-ghost-999', TIMESTAMP '2026-12-22 00:00:00', 'v3', 'COMMITTED');
            """
        )
    finally:
        dcon.close()
    ghost_report = verify_publication_consistency(duck_reader, cp_reader)
    assert ghost_report.requires_recovery is True
    assert "run-ghost-999" in ghost_report.reason


def test_legacy_untracked_warehouse_remains_compatible(tmp_path: Path) -> None:
    """Warehouses predating meta.m_Publication_State remain COMPATIBLE as LEGACY_UNTRACKED."""
    profile = _create_isolated_profile(tmp_path)
    dcon = duckdb.connect(str(profile.duckdb_path))
    try:
        dcon.execute("DROP TABLE IF EXISTS meta.m_Publication_State;")
    finally:
        dcon.close()

    pub = verify_publication_consistency(DuckDBReader(profile), ControlPlaneReader(profile))
    assert pub.status == PublicationStatus.LEGACY_UNTRACKED
    assert pub.is_consistent is True
    assert pub.requires_recovery is False

    _, compat = PFETLCatalog(profile).discover()
    assert compat.status == CompatibilityStatus.COMPATIBLE
    assert compat.is_compatible is True


def test_report_render_discards_mid_render_publication_change(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """If publication run changes between pre-render and post-render, ReportService aborts."""
    import pfetl_analytics_studio.reports.service as report_service_mod

    profile = _create_isolated_profile(tmp_path)
    session = AppSessionManager(initial_profile=profile)
    ctx = session.ensure_hydrated()
    assert ctx.is_publication_inconsistent is False

    real_verify = verify_publication_consistency
    calls = {"count": 0}

    def _flip_on_post(
        duck_reader: DuckDBReader,
        cp_reader: ControlPlaneReader,
    ) -> PublicationConsistencyReport:
        calls["count"] += 1
        result = real_verify(duck_reader, cp_reader)
        if calls["count"] >= 2:
            return result.model_copy(update={"duckdb_latest_run_id": "run-swapped-mid-render"})
        return result

    monkeypatch.setattr(report_service_mod, "verify_publication_consistency", _flip_on_post)

    report_def = ReportDefinition(
        id="test_mid_render_swap",
        name="Mid-Render Swap Test",
        blocks=(
            TableBlock(
                block_id="tbl",
                source_id="table.core_monthly_fact",
                title="Core Monthly",
            ),
        ),
    )
    with pytest.raises(PublicationConsistencyError, match="changed during report rendering"):
        ReportService().render(report_def, ctx)


def test_older_published_core_version_requires_refresh(tmp_path: Path) -> None:
    """Published runs older than the supported minimum Core version fail closed."""
    profile = _create_isolated_profile(tmp_path)
    scon = sqlite3.connect(profile.control_plane_path)
    try:
        scon.execute(
            "UPDATE cp_runs SET application_version = 'v13.0.2' WHERE run_id = 'run-latest-002';"
        )
        scon.commit()
    finally:
        scon.close()

    report = verify_publication_consistency(DuckDBReader(profile), ControlPlaneReader(profile))
    assert report.status == PublicationStatus.INCONSISTENT
    assert report.requires_recovery is True
    assert "13.0.3" in report.reason
    assert "v13.0.2" in report.reason
