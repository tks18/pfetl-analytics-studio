"""Unit tests for lazy CLI bootstrap, dual-launcher routing, packaging, and Core discovery."""

from __future__ import annotations

import struct
import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from pfetl_analytics_studio import __version__, cli
from pfetl_analytics_studio.core_integration import (
    CoreBundleError,
    CoreCommand,
    ResolutionMode,
    discover_core_executables,
    resolve_core_candidates,
)
from pfetl_analytics_studio.core_integration import resolver as core_resolver
from pfetl_analytics_studio.tray import StudioTrayController
from scripts.windows_packaging import (
    PE_SUBSYSTEM_WINDOWS_CUI,
    PE_SUBSYSTEM_WINDOWS_GUI,
    read_pe_subsystem,
    verify_version_info_matches,
)


def _write_minimal_pe(path: Path, subsystem: int) -> Path:
    """Create a minimal synthetic PE32+ file carrying the requested subsystem."""
    buf = bytearray(0x200)
    buf[0:2] = b"MZ"
    struct.pack_into("<I", buf, 0x3C, 0x80)
    buf[0x80:0x84] = b"PE\x00\x00"
    opt_off = 0x80 + 24
    struct.pack_into("<H", buf, opt_off, 0x20B)  # PE32+ magic
    struct.pack_into("<H", buf, opt_off + 68, subsystem)
    path.write_bytes(bytes(buf))
    return path


def test_cli_version_and_help_avoid_heavy_imports() -> None:
    """Verify `--version` and `--help` do not eagerly import UI, DB, or tray packages."""
    script = (
        "import sys; "
        "from pfetl_analytics_studio import cli; "
        "assert cli._parse_namespace(['--cli', '--no-browser']).cli is True; "
        "heavy = {'nicegui', 'duckdb', 'polars', 'plotly', 'reportlab', 'pystray'}; "
        "loaded = sorted(heavy.intersection(sys.modules)); "
        "assert not loaded, f'Unexpected eager imports: {loaded}'"
    )
    proc = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, proc.stderr

    ver_proc = subprocess.run(
        [sys.executable, "-m", "pfetl_analytics_studio.cli", "--version"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert ver_proc.returncode == 0
    assert ver_proc.stdout.strip() == f"pfetl-analytics-studio {__version__}"


def test_cli_lazy_public_reexports() -> None:
    """Verify legacy public loopback exports remain accessible via `cli`."""
    assert "127.0.0.1" in cli.ALLOWED_LOOPBACKS
    cli.validate_loopback_host("127.0.0.1")
    with pytest.raises(ValueError):
        cli.validate_loopback_host("0.0.0.0")


def test_tray_server_command_routing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify tray routes OneDir bundles to sibling console CLI and rejects incomplete bundles."""
    bundle = tmp_path / "bundle"
    internal = bundle / "_internal"
    internal.mkdir(parents=True)
    desktop_exe = bundle / "PFETL Analytics Studio.exe"
    console_exe = bundle / "pfetl-studio.exe"
    desktop_exe.write_bytes(b"gui")
    console_exe.write_bytes(b"cli")

    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(desktop_exe))

    controller = StudioTrayController(runtime_file=tmp_path / "runtime.json")
    cmd = controller._build_server_command()  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
    assert cmd[0] == str(console_exe.resolve())
    assert "--cli" in cmd

    # Incomplete OneDir bundle fails clearly instead of falling back silently.
    console_exe.unlink()
    with pytest.raises(RuntimeError, match="missing console executable"):
        _ = controller._build_server_command()  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access


def test_pe_subsystem_reader_and_version_info_check(tmp_path: Path) -> None:
    """Verify synthetic PE subsystem detection and version_info.txt alignment check."""
    gui_exe = _write_minimal_pe(tmp_path / "desktop.exe", PE_SUBSYSTEM_WINDOWS_GUI)
    cui_exe = _write_minimal_pe(tmp_path / "cli.exe", PE_SUBSYSTEM_WINDOWS_CUI)
    assert read_pe_subsystem(gui_exe) == PE_SUBSYSTEM_WINDOWS_GUI
    assert read_pe_subsystem(cui_exe) == PE_SUBSYSTEM_WINDOWS_CUI

    repo_version_info = Path(__file__).resolve().parents[1] / "version_info.txt"
    verify_version_info_matches(__version__, version_info_path=repo_version_info)


def test_core_dual_launcher_normalization_and_missing_peer(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify `PFETL Desktop.exe` normalizes to sibling `PFETL.exe` and errors when missing."""
    monkeypatch.setattr(core_resolver, "_DESKTOP_EXE_BASENAME", "PFETL Desktop.exe")
    monkeypatch.setattr(core_resolver, "_UNIFIED_EXE_BASENAME", "PFETL.exe")
    bundle = tmp_path / "PFETL"
    (bundle / "_internal").mkdir(parents=True)
    desktop_exe = bundle / "PFETL Desktop.exe"
    console_exe = bundle / "PFETL.exe"
    desktop_exe.write_bytes(b"gui")
    console_exe.write_bytes(b"cli")

    candidates = resolve_core_candidates(
        ResolutionMode.EXPLICIT_FILE,
        explicit_path=str(desktop_exe),
    )
    assert len(candidates) == 1
    assert Path(candidates[0].executable_path).name == "PFETL.exe"

    console_exe.unlink()
    with pytest.raises(CoreBundleError, match="missing console executable"):
        _ = resolve_core_candidates(
            ResolutionMode.EXPLICIT_FILE,
            explicit_path=str(desktop_exe),
        )


def test_discover_core_executables_deduplicates_and_labels(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify multi-candidate discovery deduplicates targets and assigns readable labels."""
    install_exe = tmp_path / "PFETL" / "bin" / "PFETL.exe"
    install_exe.parent.mkdir(parents=True)
    install_exe.write_bytes(b"exe")
    recent_exe = tmp_path / "custom" / "PFETL.exe"
    recent_exe.parent.mkdir(parents=True)
    recent_exe.write_bytes(b"exe")

    def _fake_default(_mode: ResolutionMode) -> CoreCommand | None:
        return core_resolver._build_command_for_file(  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
            install_exe,
            source="installed-default",
            mode=ResolutionMode.AUTOMATIC,
        )

    def _none_resolver(_mode: ResolutionMode) -> CoreCommand | None:
        return None

    monkeypatch.setattr(core_resolver, "_resolve_env_override", lambda: None)
    monkeypatch.setattr(core_resolver, "_resolve_bundled_portable", _none_resolver)
    monkeypatch.setattr(core_resolver, "_resolve_installed_registry", _none_resolver)
    monkeypatch.setattr(core_resolver, "_resolve_default_installed", _fake_default)
    monkeypatch.setattr(core_resolver, "_resolve_global_cli", _none_resolver)
    monkeypatch.setattr(core_resolver, "_resolve_python_env", _none_resolver)
    monkeypatch.setattr(core_resolver, "_resolve_dev_checkout", _none_resolver)

    found = discover_core_executables([str(install_exe), str(recent_exe)])
    assert len(found) == 2
    assert found[0].label.startswith("[Installed]")
    assert found[1].label.startswith("[Recent]")


def test_job_handle_released_when_process_exited_in_is_running(tmp_path: Path) -> None:
    """Verify `is_running()` releases the tracked Job Object handle once the child exits."""
    controller = StudioTrayController(runtime_file=tmp_path / "runtime.json")
    dead_proc = MagicMock()
    dead_proc.poll.return_value = 3
    controller._process = dead_proc  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
    controller._job_handle = 12345  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access

    with patch("pfetl_analytics_studio.tray._close_job_handle") as mock_close:
        running = controller.is_running()

    assert running is False
    assert controller._job_handle is None  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
    mock_close.assert_called_once_with(12345)


def test_installer_script_enforces_safe_path_and_upgrade_guards() -> None:
    """Verify `studio.iss` enforces lossless PATH updates and safe upgrade/uninstall checks."""
    iss_path = Path(__file__).resolve().parents[1] / "packaging" / "windows" / "studio.iss"
    text = iss_path.read_text(encoding="utf-8")
    assert "CloseApplications=no" in text
    assert "[InstallDelete]" not in text
    assert "RegQueryValueExW" in text
    assert "ExpandEnvironmentStringsW" in text
    assert "CreateToolhelp32Snapshot" in text
    assert "RemoveOwnedTokenOnce" in text
    assert "RegDeleteKeyIfEmpty" in text


def test_tray_start_server_handles_incomplete_bundle_and_prevents_overlap(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify `start_server()` catches missing console errors and prevents overlapping launches."""
    controller = StudioTrayController(runtime_file=tmp_path / "runtime.json")
    mock_icon = MagicMock()
    controller.attach_icon(mock_icon)

    bundle = tmp_path / "bundle"
    (bundle / "_internal").mkdir(parents=True)
    desktop_exe = bundle / "PFETL Analytics Studio.exe"
    desktop_exe.write_bytes(b"gui")
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(desktop_exe))

    assert controller.start_server(open_browser=False, timeout_seconds=1.0) is False
    assert controller._process is None  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
    assert controller._job_handle is None  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
    mock_icon.notify.assert_called_once()

    live_proc = MagicMock()
    live_proc.poll.return_value = None
    controller._process = live_proc  # pyright: ignore[reportPrivateUsage]  # pylint: disable=protected-access
    assert controller.start_server(open_browser=False, timeout_seconds=1.0) is False
    assert mock_icon.notify.call_count == 2
