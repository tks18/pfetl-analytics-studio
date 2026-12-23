"""Unit tests for multi-phase progress tracking and read-only Core diagnostics helpers."""

from __future__ import annotations

import sys
from pathlib import Path

from pfetl_analytics_studio.core_integration import (
    CoreCommand,
    LogSeverity,
    PhaseProgressTracker,
    ResolutionMode,
    classify_log_severity,
    format_byte_size,
    inspect_local_readiness,
    open_local_folder,
    parse_doctor_summary,
    parse_rich_tables,
    resolve_profile_folders,
    run_core_diagnostic,
)
from pfetl_analytics_studio.profile import PFETLProfile


def test_classify_log_severity_markers() -> None:
    """Verify canonical Core narrative markers map to expected semantic severities."""
    assert classify_log_severity("[12:00:01] >> Syncing sources") == LogSeverity.STEP
    assert classify_log_severity("[12:00:02] ✓ Sync complete (12 items)") == LogSeverity.SUCCESS
    assert classify_log_severity("[12:00:03] • Downloading tickers") == LogSeverity.PROGRESS
    assert classify_log_severity("[12:00:04] ↷ Skipped unchanged file") == LogSeverity.SKIP
    assert classify_log_severity("[12:00:05] ! Retry scheduled") == LogSeverity.WARNING
    assert classify_log_severity("[12:00:06] ✗ FAILURE: Timeout") == LogSeverity.FAILURE
    assert classify_log_severity("[12:00:07] ♻ RECOVERY: Converged") == LogSeverity.RECOVERY
    assert classify_log_severity("Plain informational note") == LogSeverity.INFO


def test_phase_progress_tracker_handles_intermediate_resets() -> None:
    """Verify real Core Phase milestones advance smoothly without resetting on sub-steps."""
    tracker = PhaseProgressTracker(max_logs=10)

    # Major Core phase starts advance progress monotonically.
    assert tracker.ingest_raw("[12:00:01] >> Phase 1/5: Discovery & Sync") is not None
    snap = tracker.snapshot()
    assert snap.current_phase == "Phase 1: Discovery & Sync"
    assert snap.current_pct == 5.0

    # Minor `>>` sub-steps never overwrite the major phase or reset progress to 0%.
    assert tracker.ingest_raw("[12:00:02] >> Loading DataFrame memory structures...") is not None
    snap_sub = tracker.snapshot()
    assert snap_sub.current_phase == "Phase 1: Discovery & Sync"
    assert snap_sub.current_pct == 5.0

    # Phase completion and next phase advance cleanly.
    assert tracker.ingest_raw("[12:00:03] ✓ Phase 1 Complete - Streams loaded") is not None
    assert tracker.snapshot().current_pct == 20.0

    assert tracker.ingest_raw("[12:00:04] >> Phase 4/5: Executing Advanced Analytics") is not None
    assert tracker.ingest_raw("[12:00:05] ! Cache miss on benchmark") is not None
    assert tracker.ingest_raw("[12:00:06] ✗ FAILURE: Sample error") is not None

    final_snap = tracker.snapshot()
    assert final_snap.current_phase == "Phase 4: Executing Advanced Analytics"
    assert final_snap.current_pct == 60.0
    assert final_snap.warning_count == 1
    assert final_snap.error_count == 1
    assert len(final_snap.structured_logs) == 6


def test_parse_doctor_summary_and_byte_formatting() -> None:
    """Verify doctor summary parsing and human-readable byte size labels."""
    raw = "\x1b[32mOverall Diagnostic Result: WARN\x1b[0m (9 passed, 2 warnings, 0 failures)\n"
    summary = parse_doctor_summary(raw)
    assert summary is not None
    assert summary.overall_status == "WARN"
    assert summary.passed_count == 9
    assert summary.warn_count == 2
    assert summary.failed_count == 0
    assert parse_doctor_summary("unrelated text") is None

    assert format_byte_size(None) == "N/A"
    assert format_byte_size(512) == "512 B"
    assert format_byte_size(2048) == "2.0 KB"
    assert format_byte_size(2 * 1024 * 1024) == "2.00 MB"


def test_profile_folders_readiness_and_missing_folder_guard(tmp_path: Path) -> None:
    """Verify folder fallback resolution, readiness inspection, and safe missing-folder handling."""
    db_dir = tmp_path / "warehouse"
    logs_runs = db_dir / "logs" / "runs"
    logs_runs.mkdir(parents=True)
    settings = tmp_path / "settings.toml"
    rules = tmp_path / "rules.toml"
    settings.write_text(
        f'[database]\ntarget_db_base_path = "{db_dir.as_posix()}"\n', encoding="utf-8"
    )
    rules.write_text("[rules]\n", encoding="utf-8")
    (db_dir / "Personal_Finance_DB.duckdb").write_bytes(b"duck")
    (db_dir / "Personal_Finance_DB_Raw_Store.sqlite").write_bytes(b"sqlite")

    profile = PFETLProfile.load(settings, rules).profile
    assert profile is not None

    folders = resolve_profile_folders(profile)
    assert folders.database_dir == db_dir.resolve()
    assert folders.logs_dir == logs_runs.resolve()
    assert folders.config_dir == tmp_path.resolve()

    readiness = inspect_local_readiness(profile)
    assert readiness.is_locked is False
    assert readiness.duckdb_exists is True
    assert readiness.duckdb_size_bytes == 4
    assert readiness.sqlite_exists is True
    assert readiness.sqlite_size_bytes == 6

    ok, msg = open_local_folder(tmp_path / "does-not-exist")
    assert ok is False
    assert "does not exist" in msg.lower()


def test_run_core_diagnostic_against_harmless_fixture(tmp_path: Path) -> None:
    """Verify `doctor`, `status`, and `info` invoke exact argv and strip ANSI sequences."""
    fixture = tmp_path / "fake_diag_core.py"
    fixture.write_text(
        "import sys\n"
        "cmd = sys.argv[1]\n"
        "if cmd == 'doctor':\n"
        "    assert '--config' in sys.argv and '--rules' in sys.argv\n"
        "    print('\\x1b[32mOverall Diagnostic Result: PASS (5 passed, 0 warnings, 0 failures)\\x1b[0m')\n"
        "elif cmd == 'status':\n"
        "    assert '--config' in sys.argv\n"
        "    print('State: IDLE (Free)')\n"
        "elif cmd == 'info':\n"
        "    assert '--config' in sys.argv\n"
        "    print('PFETL Version: 13.1.1')\n"
        "else:\n"
        "    sys.exit(2)\n",
        encoding="utf-8",
    )
    db_dir = tmp_path / "db"
    db_dir.mkdir()
    settings = tmp_path / "settings.toml"
    rules = tmp_path / "rules.toml"
    settings.write_text(
        f'[database]\ntarget_db_base_path = "{db_dir.as_posix()}"\n', encoding="utf-8"
    )
    rules.write_text("[rules]\n", encoding="utf-8")
    profile = PFETLProfile.load(settings, rules).profile
    assert profile is not None

    cmd = CoreCommand(
        source="fixture",
        mode=ResolutionMode.EXPLICIT_FILE,
        executable_path=str(fixture),
        argv_prefix=(sys.executable, str(fixture)),
        launch_kind_label="python-module",
    )

    doc_res = run_core_diagnostic(cmd, "doctor", profile, timeout_seconds=5.0)
    assert doc_res.ok is True
    assert "\x1b[" not in doc_res.output
    assert doc_res.doctor_summary is not None
    assert doc_res.doctor_summary.overall_status == "PASS"

    status_res = run_core_diagnostic(cmd, "status", profile, timeout_seconds=5.0)
    assert status_res.ok is True
    assert "IDLE" in status_res.output

    info_res = run_core_diagnostic(cmd, "info", profile, timeout_seconds=5.0)
    assert info_res.ok is True
    assert "13.1.1" in info_res.output


def test_parse_rich_tables_joins_wrapped_cells() -> None:
    """Verify Rich doctor tables (no row dividers) and panels parse cleanly."""
    sample = (
        "PFETL v13.1.1 · System Doctor Diagnostics\n"
        "┌────────────────────────┬────────┬────────────────────────┬──────────────────────┐\n"
        "│ Component              │ Status │ Details                │ Action / Remediation │\n"
        "├────────────────────────┼────────┼────────────────────────┼──────────────────────┤\n"
        "│ Analytics Studio       │  PASS  │ Analytics Studio ready │ —                    │\n"
        "│                        │        │ (user-selected)        │                      │\n"
        "│ Analytical Warehouse   │  PASS  │ DuckDB online.         │ —                    │\n"
        "│ (DuckDB)               │        │                        │                      │\n"
        "│ Market Data            │  WARN  │ Slow response          │ Retry later          │\n"
        "└────────────────────────┴────────┴────────────────────────┴──────────────────────┘\n"
        "\n"
        "┌─────────────────── Pipeline Lock ───────────────────┐\n"
        "│ State: IDLE (Free)                                  │\n"
        "│ Path:  D:\\outputs\\pipeline.lock                    │\n"
        "└─────────────────────────────────────────────────────┘\n"
    )
    tables = parse_rich_tables(sample)
    assert len(tables) == 2
    tbl = tables[0]
    assert tbl.headers == ("Component", "Status", "Details", "Action / Remediation")
    assert len(tbl.rows) == 3
    assert tbl.rows[0] == (
        "Analytics Studio",
        "PASS",
        "Analytics Studio ready (user-selected)",
        "—",
    )
    assert tbl.rows[1] == ("Analytical Warehouse (DuckDB)", "PASS", "DuckDB online.", "—")
    assert tbl.rows[2] == ("Market Data", "WARN", "Slow response", "Retry later")

    panel = tables[1]
    assert panel.title == "Pipeline Lock"
    assert panel.rows == (("State", "IDLE (Free)"), ("Path", r"D:\outputs\pipeline.lock"))
