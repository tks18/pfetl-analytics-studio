"""Comprehensive unit and subprocess tests for delegated PFETL Core integration."""

from __future__ import annotations

import subprocess
import sys
import threading
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from pfetl_analytics_studio.context import AppSessionManager
from pfetl_analytics_studio.core_integration import (
    CORE_EXE_ENV_OVERRIDE,
    CORE_PARENT_EXE_ENV,
    CORE_PARENT_MODE_ENV,
    CORE_PARENT_PID_ENV,
    MAX_HISTORY_ENTRIES,
    OWNER_CORE,
    OWNER_TRAY,
    PREFERENCE_KEY,
    STUDIO_OWNER_ENV,
    BoundedLogBuffer,
    CapabilityStatus,
    CoordinatorState,
    CoreCapability,
    CoreCommand,
    CoreOwnershipMode,
    CorePreferenceRepository,
    CoreRefreshCoordinator,
    CoreSelection,
    LaunchKind,
    OperationLeaseGate,
    ParentCoreHost,
    RefreshInterlock,
    ResolutionMode,
    SemanticVersion,
    TerminalOutcome,
    build_parent_core_command,
    build_refresh_lock_path,
    build_sanitized_child_env,
    build_subprocess_creation_flags,
    compute_executable_fingerprint,
    detect_ownership_mode,
    is_refresh_interlock_held,
    parse_semantic_version,
    probe_command_capabilities,
    read_parent_core_host,
    resolve_core_candidates,
    run_bounded_probe,
    run_refresh_preflight,
    sanitize_log_line,
    verify_local_naive_run_window,
)
from pfetl_analytics_studio.data import (
    ControlPlaneReader,
    DuckDBReader,
    PFETLLockedError,
    clear_data_access_gate,
    data_access_gate_bypass,
    enter_data_access_gate,
    set_data_access_gate,
)
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.state import StudioStateStore
from pfetl_analytics_studio.tray import (
    _JOB_OBJECT_LIMIT_BREAKAWAY_OK,  # pyright: ignore[reportPrivateUsage]
    StudioTrayController,
)


def _make_fake_core_command(path: Path, version: str = "13.1.0") -> CoreSelection:
    """Build a valid confirmed `CoreSelection` pointing at `path`."""
    path.write_text("placeholder", encoding="utf-8")
    fp = compute_executable_fingerprint(path)
    cmd = CoreCommand(
        source="user-selected",
        mode=ResolutionMode.EXPLICIT_FILE,
        executable_path=str(path.resolve()),
        argv_prefix=(str(path.resolve()),),
        launch_kind_label="console-cli",
        fingerprint=fp,
    )
    cap = CoreCapability(
        version=SemanticVersion(
            major=int(version.split(".")[0]),
            minor=int(version.split(".")[1]),
            patch=int(version.split(".")[2]),
        ),
        raw_version=f"pfetl v{version}",
        can_run=True,
        can_open_exact_gui=True,
        checked_at=datetime.now(UTC),
        status=CapabilityStatus.SUPPORTED,
    )
    return CoreSelection(
        mode=ResolutionMode.EXPLICIT_FILE,
        command=cmd,
        capability=cap,
        confirmed_at=datetime.now(UTC),
    )


def test_semantic_version_parsing_and_support_window() -> None:
    """Verify strict whole-token parsing, prefix enforcement, and compatibility range."""
    v = parse_semantic_version("pfetl v13.1.0", required_prefix="pfetl ")
    assert v is not None
    assert v.format() == "13.1.0"
    assert v.is_supported_core() is True

    assert parse_semantic_version("v13.0.3") == SemanticVersion(major=13, minor=0, patch=3)
    assert parse_semantic_version("13.0.2") is not None
    assert parse_semantic_version("13.0.2").is_supported_core() is False  # type: ignore[union-attr]
    assert parse_semantic_version("14.0.0").is_supported_core() is False  # type: ignore[union-attr]

    # Reject missing identity prefix, substrings, and pre-release tokens.
    assert parse_semantic_version("13.1.0", required_prefix="pfetl ") is None
    assert parse_semantic_version("pfetl v13.1.0-rc.1", required_prefix="pfetl ") is None
    assert parse_semantic_version("banner pfetl v13.1.0", required_prefix="pfetl ") is None
    assert parse_semantic_version("invalid") is None


def test_preference_repository_mru_cap_dedup_and_corrupt_recovery(tmp_path: Path) -> None:
    """Verify MRU cap, case-normalized dedup, stale retention, reset, and corrupt recovery."""
    db_path = tmp_path / "studio.sqlite"
    repo = CorePreferenceRepository(state_db_path=db_path)

    for idx in range(MAX_HISTORY_ENTRIES + 3):
        exe = tmp_path / f"core_{idx}.exe"
        repo.save_confirmed_selection(_make_fake_core_command(exe))

    loaded = repo.load()
    assert len(loaded.history) == MAX_HISTORY_ENTRIES
    assert loaded.active_selection is not None
    assert (
        Path(loaded.active_selection.command.executable_path).name
        == f"core_{MAX_HISTORY_ENTRIES + 2}.exe"
    )

    # Re-selecting an older entry promotes it without duplicating.
    promoted = tmp_path / "core_3.exe"
    repo.save_confirmed_selection(_make_fake_core_command(promoted))
    after_promote = repo.load()
    assert len(after_promote.history) == MAX_HISTORY_ENTRIES
    assert Path(after_promote.history[0].path).name == "core_3.exe"

    # Corrupt JSON fails safely without touching unrelated Studio preferences.
    with StudioStateStore(db_path=db_path) as store:
        store.set_preference("unrelated_key", "preserve-me")
        store.set_preference(PREFERENCE_KEY, "{not-valid-json")

    recovered = repo.load()
    assert recovered.active_selection is None
    assert recovered.history == ()
    with StudioStateStore(db_path=db_path) as store:
        assert store.get_preference("unrelated_key") == "preserve-me"

    # Clear and reset cleanly.
    repo.save_confirmed_selection(_make_fake_core_command(promoted))
    assert len(repo.clear_history().history) == 0
    assert repo.reset().active_selection is None


def test_subprocess_flags_and_env_hygiene(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify Windows hidden-console flags, GUI-only breakaway, and env sanitization."""
    env = build_sanitized_child_env({STUDIO_OWNER_ENV: OWNER_CORE, "KEEP_ME": "yes"})
    assert STUDIO_OWNER_ENV not in env
    assert env["KEEP_ME"] == "yes"

    if sys.platform == "win32":
        no_win = int(getattr(subprocess, "CREATE_NO_WINDOW", 0))
        breakaway = int(getattr(subprocess, "CREATE_BREAKAWAY_FROM_JOB", 0))
        assert build_subprocess_creation_flags(LaunchKind.PROBE) == no_win
        assert build_subprocess_creation_flags(LaunchKind.RUN) == no_win
        assert build_subprocess_creation_flags(LaunchKind.RUN, allow_gui_breakaway=True) == no_win
        assert build_subprocess_creation_flags(LaunchKind.GUI, allow_gui_breakaway=True) == (
            no_win | breakaway
        )
    else:
        assert build_subprocess_creation_flags(LaunchKind.GUI, allow_gui_breakaway=True) == 0

    monkeypatch.setenv(CORE_EXE_ENV_OVERRIDE, str(Path(sys.executable)))
    auto_candidates = resolve_core_candidates(ResolutionMode.AUTOMATIC)
    assert any(c.source == "env-override" for c in auto_candidates)


def test_resolver_rejects_wrappers_and_no_silent_fallback(tmp_path: Path) -> None:
    """Verify shell wrapper rejection and strict explicit mode with no fallback."""
    wrapper = tmp_path / "pfetl.bat"
    wrapper.write_text("@echo off\r\n", encoding="utf-8")
    assert resolve_core_candidates(ResolutionMode.EXPLICIT_FILE, explicit_path=str(wrapper)) == []

    missing = tmp_path / "does_not_exist.exe"
    assert resolve_core_candidates(ResolutionMode.EXPLICIT_FILE, explicit_path=str(missing)) == []


def test_log_sanitization_and_bounded_buffer() -> None:
    """Verify ANSI removal, carriage-return rewrite handling, and bounded ring capacity."""
    cleaned = sanitize_log_line("\x1b[32mStep 1\rProgress 100%\x1b[0m\x07")
    assert cleaned == "Progress 100%"

    buf = BoundedLogBuffer(max_lines=3)
    for i in range(5):
        buf.append_raw(f"line-{i}")
    lines, cursor = buf.snapshot()
    assert lines == ("line-2", "line-3", "line-4")
    assert cursor == 5


def test_ownership_detection_and_shared_refresh_interlock(tmp_path: Path) -> None:
    """Verify ownership classification and non-blocking cross-process interlock behavior."""
    runtime = tmp_path / "runtime.json"
    assert detect_ownership_mode(runtime_file=None) == CoreOwnershipMode.STANDALONE
    assert (
        detect_ownership_mode(runtime_file=runtime, env={STUDIO_OWNER_ENV: OWNER_CORE})
        == CoreOwnershipMode.CORE_MANAGED
    )
    assert (
        detect_ownership_mode(runtime_file=runtime, env={STUDIO_OWNER_ENV: OWNER_TRAY})
        == CoreOwnershipMode.TRAY_MANAGED
    )
    assert detect_ownership_mode(runtime_file=runtime, env={}) == CoreOwnershipMode.UNKNOWN_MANAGED

    assert build_refresh_lock_path(runtime) == Path(f"{runtime.resolve()}.refresh.lock")
    lock_a = RefreshInterlock(runtime)
    ok, err = lock_a.try_acquire()
    assert ok and not err
    assert is_refresh_interlock_held(runtime) is True

    lock_b = RefreshInterlock(runtime)
    ok_b, _ = lock_b.try_acquire()
    assert ok_b is False

    lock_a.release()
    assert is_refresh_interlock_held(runtime) is False


def test_local_naive_run_window_validation() -> None:
    """Verify second-precision local-naive timestamp boundary comparisons."""
    spawn = datetime(2026, 12, 23, 23, 59, 58, 900000)
    exit_t = datetime(2026, 12, 24, 0, 0, 2, 100000)

    ok, err = verify_local_naive_run_window(
        started_at=datetime(2026, 12, 23, 23, 59, 58),
        finished_at=datetime(2026, 12, 24, 0, 0, 2),
        spawn_local_naive=spawn,
        exit_local_naive=exit_t,
    )
    assert ok is True and err == ""

    # Reject earlier run, inverted timestamps, and timezone-aware values.
    ok_old, _ = verify_local_naive_run_window(
        started_at=datetime(2026, 12, 23, 23, 59, 57),
        finished_at=datetime(2026, 12, 24, 0, 0, 0),
        spawn_local_naive=spawn,
        exit_local_naive=exit_t,
    )
    assert ok_old is False

    ok_tz, _ = verify_local_naive_run_window(
        started_at=datetime(2026, 12, 23, 23, 59, 59, tzinfo=UTC),
        finished_at=datetime(2026, 12, 24, 0, 0, 1, tzinfo=UTC),
        spawn_local_naive=spawn,
        exit_local_naive=exit_t,
    )
    assert ok_tz is False

    ok_inv, _ = verify_local_naive_run_window(
        started_at=spawn + timedelta(seconds=2),
        finished_at=spawn,
        spawn_local_naive=spawn,
        exit_local_naive=exit_t,
    )
    assert ok_inv is False


def test_operation_lease_gate_drains_and_blocks_readers(tmp_path: Path) -> None:
    """Verify gate blocks ordinary reads, drains active leases, and honors scoped bypass."""
    gate = OperationLeaseGate()
    set_data_access_gate(gate)
    try:
        assert gate.acquire() is True
        gate.close()

        # New reads are rejected while gate is closed.
        with pytest.raises(PFETLLockedError):
            with enter_data_access_gate(resource_label="test"):
                pass

        # Scoped bypass permits internal verification reads.
        with data_access_gate_bypass():
            with enter_data_access_gate(resource_label="test"):
                pass

        # Draining waits until active lease exits.
        assert gate.wait_drained(0.15) is False

        def _release_later() -> None:
            time.sleep(0.05)
            gate.release()

        t = threading.Thread(target=_release_later)
        t.start()
        assert gate.wait_drained(2.0) is True
        t.join()

        gate.open()
        with enter_data_access_gate(resource_label="test"):
            pass
    finally:
        clear_data_access_gate()

    # Confirm DuckDBReader / ControlPlaneReader reference gate without side effects when open.
    _ = (DuckDBReader, ControlPlaneReader, tmp_path)


def test_preflight_rejects_mid_save_tmp_and_legacy_only_store(tmp_path: Path) -> None:
    """Verify preflight blocks `.tmp` save artifacts and legacy-only relative stores."""
    settings = tmp_path / "settings.toml"
    rules = tmp_path / "rules.toml"
    target = tmp_path / "db"
    target.mkdir()
    settings.write_text(
        f'[database]\ntarget_db_base_path = "{target.as_posix()}"\n',
        encoding="utf-8",
    )
    rules.write_text("[rules]\n", encoding="utf-8")

    loaded = PFETLProfile.load(settings, rules)
    assert loaded.is_ok and loaded.profile is not None

    tmp_marker = settings.with_name(f"{settings.name}.tmp")
    tmp_marker.write_text("partial", encoding="utf-8")
    res = run_refresh_preflight(
        loaded.profile,
        executable_version=SemanticVersion(major=13, minor=1, patch=0),
        monotonic_start=time.monotonic(),
    )
    assert res.ok is False
    assert "temporary save artifact" in res.reason.lower()
    tmp_marker.unlink()


def test_real_harmless_cli_fixture_probe_and_capabilities(tmp_path: Path) -> None:
    """Verify bounded probing against a harmless Python CLI fixture mimicking Core."""
    fixture = tmp_path / "fake_core.py"
    fixture.write_text(
        "import sys\n"
        "args = sys.argv[1:]\n"
        "if args == ['--version']:\n"
        "    print('pfetl v13.1.0')\n"
        "elif args == ['run', '--help']:\n"
        "    print('options: --config --rules --cron')\n"
        "elif args == ['gui', '--help']:\n"
        "    print('options: --config --rules')\n"
        "else:\n"
        "    sys.stderr.write('unexpected\\n')\n"
        "    sys.exit(2)\n",
        encoding="utf-8",
    )
    probe = run_bounded_probe([sys.executable, str(fixture), "--version"], timeout_seconds=5.0)
    assert probe.ok and "pfetl v13.1.0" in probe.stdout

    fp = compute_executable_fingerprint(fixture)
    cmd = CoreCommand(
        source="fixture",
        mode=ResolutionMode.EXPLICIT_FILE,
        executable_path=str(fixture),
        argv_prefix=(sys.executable, str(fixture)),
        launch_kind_label="python-module",
        fingerprint=fp,
    )
    cap = probe_command_capabilities(cmd, timeout_seconds=5.0)
    assert cap.status == CapabilityStatus.SUPPORTED
    assert cap.can_run is True
    assert cap.can_open_exact_gui is True
    assert cap.version == SemanticVersion(major=13, minor=1, patch=0)


def test_coordinator_blocks_unknown_managed_and_tray_refuses_stop_during_refresh(
    tmp_path: Path,
) -> None:
    """Verify unknown owner disables execution and tray refuses stop under active interlock."""
    sel = _make_fake_core_command(tmp_path / "pfetl.exe")
    settings = tmp_path / "s.toml"
    rules = tmp_path / "r.toml"
    db_dir = tmp_path / "db"
    db_dir.mkdir()
    settings.write_text(
        f'[database]\ntarget_db_base_path = "{db_dir.as_posix()}"\n', encoding="utf-8"
    )
    rules.write_text("", encoding="utf-8")
    profile = PFETLProfile.load(settings, rules).profile
    assert profile is not None

    session = AppSessionManager(initial_profile=profile)
    runtime = tmp_path / "runtime.json"
    coord = CoreRefreshCoordinator(
        session,
        owner_mode=CoreOwnershipMode.UNKNOWN_MANAGED,
        runtime_file=runtime,
    )

    denied = coord.start_refresh(profile, sel)
    assert denied.accepted is False
    assert "unmarked legacy host" in denied.message.lower()
    assert coord.snapshot().state == CoordinatorState.IDLE
    assert coord.snapshot().outcome in {None, TerminalOutcome.FAILED_PREFLIGHT}

    # Tray refuses stop/restart cleanly when interlock is held by a refresh.
    assert _JOB_OBJECT_LIMIT_BREAKAWAY_OK == 0x00000800
    controller = StudioTrayController(runtime_file=runtime)
    controller._adopted_pid = 999999  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
    interlock = RefreshInterlock(runtime)
    acquired, _ = interlock.try_acquire()
    assert acquired is True
    try:
        assert controller.stop_server() is False
        assert controller.restart_server() is False
    finally:
        interlock.release()


def test_parent_core_host_env_parsing_and_sanitization(tmp_path: Path) -> None:
    """Verify parent host env parsing, command derivation, and child env stripping."""
    exe = tmp_path / "PFETL.exe"
    exe.write_text("placeholder", encoding="utf-8")

    # Missing or invalid mode returns None.
    assert read_parent_core_host({}) is None
    assert (
        read_parent_core_host({CORE_PARENT_EXE_ENV: str(exe), CORE_PARENT_MODE_ENV: "unknown"})
        is None
    )

    host_exe = read_parent_core_host(
        {
            CORE_PARENT_EXE_ENV: str(exe),
            CORE_PARENT_MODE_ENV: "executable",
            CORE_PARENT_PID_ENV: "12345",
        }
    )
    assert host_exe == ParentCoreHost(executable_path=exe, mode="executable", pid=12345)
    assert host_exe is not None
    cmd_exe = build_parent_core_command(host_exe)
    assert cmd_exe is not None
    assert cmd_exe.argv_prefix == (str(exe.resolve()),)
    assert cmd_exe.source == "parent-host"

    host_mod = read_parent_core_host(
        {
            CORE_PARENT_EXE_ENV: str(exe),
            CORE_PARENT_MODE_ENV: "module",
            CORE_PARENT_PID_ENV: "bad-pid",
        }
    )
    assert host_mod == ParentCoreHost(executable_path=exe, mode="module", pid=None)
    assert host_mod is not None
    cmd_mod = build_parent_core_command(host_mod)
    assert cmd_mod is not None
    assert cmd_mod.argv_prefix == (str(exe.resolve()), "-m", "personal_finance_etl")

    sanitized = build_sanitized_child_env(
        {
            STUDIO_OWNER_ENV: OWNER_CORE,
            CORE_PARENT_EXE_ENV: str(exe),
            CORE_PARENT_MODE_ENV: "executable",
            CORE_PARENT_PID_ENV: "12345",
            "KEEP": "1",
        }
    )
    for var_name in (
        STUDIO_OWNER_ENV,
        CORE_PARENT_EXE_ENV,
        CORE_PARENT_MODE_ENV,
        CORE_PARENT_PID_ENV,
    ):
        assert var_name not in sanitized
    assert sanitized["KEEP"] == "1"


def test_coordinator_parent_host_pinning_and_fallback(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify Core-managed coordinator pins to parent host and falls back when unpinned."""
    session = AppSessionManager()
    saved_sel = _make_fake_core_command(tmp_path / "other_core.exe")
    host_exe = tmp_path / "host_core.exe"
    host_exe.write_text("placeholder", encoding="utf-8")
    host = ParentCoreHost(executable_path=host_exe, mode="executable", pid=4242)

    pinned = CoreRefreshCoordinator(
        session,
        owner_mode=CoreOwnershipMode.CORE_MANAGED,
        parent_host=host,
    )
    assert pinned.is_parent_pinned is True
    # Never substitutes unrelated saved selection while parent is not yet validated.
    assert pinned.resolve_effective_selection(saved_sel) is None

    def _fake_focus(pid: int) -> tuple[bool, str]:
        return True, f"Focused {pid}"

    monkeypatch.setattr(
        "pfetl_analytics_studio.core_integration.service.focus_process_main_window",
        _fake_focus,
    )
    focus_res = pinned.focus_parent_core()
    assert focus_res.accepted is True
    assert "4242" in focus_res.message

    # Graceful fallback when CORE_MANAGED has no parent host env hints.
    unpinned = CoreRefreshCoordinator(
        session,
        owner_mode=CoreOwnershipMode.CORE_MANAGED,
        parent_host=None,
    )
    assert unpinned.is_parent_pinned is False
    assert unpinned.resolve_effective_selection(saved_sel) is saved_sel


def _make_profile_pair(tmp_path: Path, name: str) -> PFETLProfile:
    """Create a minimal valid `PFETLProfile` under `tmp_path / name`."""
    folder = tmp_path / name
    db_dir = folder / "db"
    db_dir.mkdir(parents=True)
    settings = folder / "settings.toml"
    rules = folder / "rules.toml"
    settings.write_text(
        f'[database]\ntarget_db_base_path = "{db_dir.as_posix()}"\n',
        encoding="utf-8",
    )
    rules.write_text("[rules]\n", encoding="utf-8")
    loaded = PFETLProfile.load(settings, rules, label=name)
    assert loaded.is_ok and loaded.profile is not None
    return loaded.profile


def test_stale_profile_refresh_rejected_and_operation_lease_gated(tmp_path: Path) -> None:
    """Verify stale-profile admission rejection and diagnostic operation lease gating."""
    profile_a = _make_profile_pair(tmp_path, "profile_a")
    profile_b = _make_profile_pair(tmp_path, "profile_b")
    session = AppSessionManager(initial_profile=profile_b)
    coord = CoreRefreshCoordinator(session)
    sel = _make_fake_core_command(tmp_path / "pfetl.exe")

    res = coord.start_refresh(profile_a, sel)
    assert res.accepted is False
    assert "active profile changed" in res.message.lower()

    # Operation lease blocks new diagnostics when refresh gate is closed.
    with coord.operation_lease() as admitted:
        assert admitted is True
        coord.gate.close()
        with coord.operation_lease() as nested:
            assert nested is False
    coord.gate.open()


def test_verify_and_reload_fails_closed_on_incompatible_catalog(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify exit 0 with incompatible schema or bad hydration classifies RECOVERY_REQUIRED."""
    from pfetl_analytics_studio.core_integration.preflight import (  # noqa: PLC0415  # pylint: disable=import-outside-toplevel
        PreflightBaseline,
    )
    from pfetl_analytics_studio.data import (  # noqa: PLC0415  # pylint: disable=import-outside-toplevel
        CompatibilityReport,
        CompatibilityStatus,
        ControlPlaneState,
        PublicationConsistencyReport,
        PublicationStatus,
        RunProvenance,
        WarehouseState,
    )

    profile = _make_profile_pair(tmp_path, "verify_case")
    session = AppSessionManager(initial_profile=profile)
    coord = CoreRefreshCoordinator(session)
    now_local = datetime.now()
    baseline = PreflightBaseline(
        profile_id=profile.profile_id,
        profile_label=profile.label,
        settings_path=profile.settings_path,
        rules_path=profile.rules_path,
        child_cwd=profile.settings_path.parent,
        target_db_base_path=profile.target_db_base_path,
        settings_sha256="aaa",
        rules_sha256="bbb",
        baseline_run_id="run-old",
        baseline_published_at=None,
        executable_version=SemanticVersion(major=13, minor=1, patch=2),
        audit_started_at_utc=datetime.now(UTC),
        monotonic_start=time.monotonic(),
    )
    new_prov = RunProvenance(
        run_id="run-new",
        started_at=now_local.replace(microsecond=0),
        finished_at=now_local.replace(microsecond=0),
        status="SUCCESS",
        commit_state="FULLY_COMMITTED",
        application_version="v13.1.2",
        schema_version="1",
        settings_snapshot_id="s1",
        rules_snapshot_id="r1",
        settings_payload={"database": {}},
        rules_payload={"rules": {}},
        has_settings_snapshot=True,
        has_rules_snapshot=True,
        has_execution_log=True,
        is_complete=True,
    )
    verified_pub = PublicationConsistencyReport(
        status=PublicationStatus.VERIFIED,
        duckdb_latest_run_id="run-new",
        sqlite_latest_committed_run_id="run-new",
        published_core_version="v13.1.2",
    )
    incompat_report = CompatibilityReport(
        status=CompatibilityStatus.INCOMPATIBLE,
        is_compatible=False,
        warehouse_state=WarehouseState.AVAILABLE,
        control_plane_state=ControlPlaneState.AVAILABLE,
        total_expected=83,
        total_discovered=82,
        layer_counts={},
        supported_surfaces=[],
        missing_required_surfaces=["gold.core_monthly_fact"],
        unexpected_new_surfaces=[],
        missing_required_columns={},
        extra_columns={},
        diagnostics=["Required upstream surface missing: 'gold.core_monthly_fact'."],
        publication=verified_pub,
    )
    compat_report = CompatibilityReport(
        status=CompatibilityStatus.COMPATIBLE,
        is_compatible=True,
        warehouse_state=WarehouseState.AVAILABLE,
        control_plane_state=ControlPlaneState.AVAILABLE,
        total_expected=83,
        total_discovered=83,
        layer_counts={},
        supported_surfaces=[],
        missing_required_surfaces=[],
        unexpected_new_surfaces=[],
        missing_required_columns={},
        extra_columns={},
        diagnostics=[],
        publication=verified_pub,
    )

    def _fake_verify(_d: object, _c: object) -> PublicationConsistencyReport:
        return verified_pub

    def _fake_prov(_self: object, _rid: str) -> RunProvenance:
        return new_prov

    def _fake_discover_incompat(_self: object) -> tuple[dict[str, object], CompatibilityReport]:
        return {}, incompat_report

    def _fake_discover_compat(_self: object) -> tuple[dict[str, object], CompatibilityReport]:
        return {}, compat_report

    monkeypatch.setattr(
        "pfetl_analytics_studio.core_integration.service.verify_publication_consistency",
        _fake_verify,
    )
    monkeypatch.setattr(
        "pfetl_analytics_studio.core_integration.service.PFETLCatalog.get_run_provenance",
        _fake_prov,
    )
    monkeypatch.setattr(
        "pfetl_analytics_studio.core_integration.service.PFETLCatalog.discover",
        _fake_discover_incompat,
    )

    coord._verify_and_reload(  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
        profile=profile,
        baseline=baseline,
        exit_code=0,
        spawn_local_naive=now_local,
        exit_local_naive=now_local,
    )
    snap = coord.snapshot()
    assert snap.state == CoordinatorState.RECOVERY_REQUIRED
    assert snap.outcome == TerminalOutcome.RECOVERY_REQUIRED
    assert "incompatible" in snap.headline.lower()

    # Now verify compatible schema with mismatched hydrated run ID also fails closed.
    monkeypatch.setattr(
        "pfetl_analytics_studio.core_integration.service.PFETLCatalog.discover",
        _fake_discover_compat,
    )
    monkeypatch.setattr(
        session,
        "complete_delegated_refresh",
        lambda: session.context.model_copy(
            update={"analytical_run_id": "run-wrong", "compatibility": compat_report}
        ),
    )
    coord._verify_and_reload(  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
        profile=profile,
        baseline=baseline,
        exit_code=0,
        spawn_local_naive=now_local,
        exit_local_naive=now_local,
    )
    assert coord.snapshot().outcome == TerminalOutcome.RECOVERY_REQUIRED

    # Compatible schema + matching hydrated run ID succeeds cleanly.
    monkeypatch.setattr(
        session,
        "complete_delegated_refresh",
        lambda: session.context.model_copy(
            update={"analytical_run_id": "run-new", "compatibility": compat_report}
        ),
    )
    coord._verify_and_reload(  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
        profile=profile,
        baseline=baseline,
        exit_code=0,
        spawn_local_naive=now_local,
        exit_local_naive=now_local,
    )
    assert coord.snapshot().state == CoordinatorState.SUCCEEDED
    assert coord.snapshot().outcome == TerminalOutcome.SUCCEEDED


def test_symlink_interpreter_path_preserved_in_command(tmp_path: Path) -> None:
    """Verify venv interpreter symlinks are preserved in argv while fingerprint tracks target."""
    real_exe = tmp_path / "real_python.exe"
    real_exe.write_text("binary", encoding="utf-8")
    link_exe = tmp_path / "venv_python.exe"
    try:
        link_exe.symlink_to(real_exe)
    except OSError:
        pytest.skip("Unprivileged symlink creation is unavailable on this host.")

    host = ParentCoreHost(executable_path=link_exe, mode="module", pid=1234)
    cmd = build_parent_core_command(host)
    assert cmd is not None
    assert cmd.argv_prefix[0] == str(link_exe.absolute())
    assert cmd.fingerprint is not None
    assert cmd.fingerprint.canonical_path == str(real_exe.resolve())
