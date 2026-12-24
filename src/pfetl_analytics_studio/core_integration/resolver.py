"""Deterministic PFETL Core executable discovery and capability probing.

Owns
----
- Candidate discovery across automatic, global CLI, explicit file, Python environment,
  bundled/portable, and sibling development checkout modes.
- Filesystem identity fingerprinting to detect in-place upgrades or replacements.
- Bounded CLI validation probing (`--version`, `run --help`, `gui --help`) under the
  centralized hidden-console process policy.

Does not own
------------
- Preference persistence (owned by `preferences.py`).
- Pipeline execution or lifecycle coordination (owned by `service.py`).
"""

from __future__ import annotations

import os
import shutil
import sys
import sysconfig
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from pfetl_analytics_studio.core_integration.models import (
    CapabilityStatus,
    CoreCapability,
    CoreCommand,
    ExecutableFingerprint,
    ResolutionMode,
    SemanticVersion,
    format_supported_range,
    parse_semantic_version,
)
from pfetl_analytics_studio.core_integration.ownership import ParentCoreHost
from pfetl_analytics_studio.core_integration.process import run_bounded_probe

CORE_EXE_ENV_OVERRIDE = "PFETL_CORE_EXE"

_CLI_BASENAME = "pfetl.exe" if sys.platform == "win32" else "pfetl"
_UNIFIED_EXE_BASENAME = "PFETL.exe" if sys.platform == "win32" else "PFETL"
_DESKTOP_EXE_BASENAME = "PFETL Desktop.exe" if sys.platform == "win32" else "PFETL Desktop"
_CORE_REG_KEY = r"Software\PFETL\Core"
_CORE_REG_INSTALL_DIR = "InstallDir"
_DISALLOWED_WRAPPER_SUFFIXES: frozenset[str] = frozenset({".bat", ".cmd", ".ps1", ".sh"})
_VERSION_IDENTITY_PREFIX = "pfetl "

_SOURCE_LABELS: dict[str, str] = {
    "bundled-portable": "Bundled",
    "env-override": "Env Override",
    "installed-registry": "Installed",
    "installed-default": "Installed",
    "global-cli": "PATH",
    "installed-env": "Python Env",
    "installed-module": "Python Module",
    "dev-dist": "Dev Build",
    "dev-venv": "Dev Venv",
    "user-selected": "Recent",
}


class CoreBundleError(RuntimeError):
    """Raised when a recognized dual-launcher Core bundle is missing its console endpoint."""


@dataclass(frozen=True)
class DiscoveredCore:
    """Discovered Core executable candidate surfaced in the setup selector."""

    executable_path: str
    source: str
    label: str
    as_module: bool = False


def _is_dual_bundle_dir(directory: Path) -> bool:
    """Return True when `directory` contains a shared OneDir `_internal` payload."""
    return (directory / "_internal").is_dir()


def compute_executable_fingerprint(path: Path) -> ExecutableFingerprint | None:
    """Capture canonical filesystem identity `(path, size, mtime_ns)` if accessible."""
    try:
        resolved = path.resolve()
        stat = resolved.stat()
    except OSError:
        return None
    if not resolved.is_file():
        return None
    return ExecutableFingerprint(
        canonical_path=str(resolved),
        size_bytes=int(stat.st_size),
        mtime_ns=int(stat.st_mtime_ns),
    )


def _is_disallowed_wrapper(path: Path) -> bool:
    """Return True for shell wrapper scripts that should never be executed directly."""
    return path.suffix.lower() in _DISALLOWED_WRAPPER_SUFFIXES


def _is_python_interpreter(path: Path) -> bool:
    """Return True when `path` appears to be a CPython interpreter executable."""
    stem = path.stem.lower()
    return stem in {"python", "python3", "pythonw"} or stem.startswith("python3.")


def _build_command_for_file(
    candidate: Path,
    *,
    source: str,
    mode: ResolutionMode,
    as_module: bool = False,
) -> CoreCommand | None:
    """Build a canonical `CoreCommand` preserving invocation path for symlinked venvs.

    The invocation path keeps `os.path.abspath` (avoiding symlink dereferencing so
    virtual-environment interpreter bindings stay intact), while the filesystem
    fingerprint tracks canonical identity separately.
    """
    try:
        invocation_path = os.path.abspath(str(candidate.expanduser()))
        target = Path(invocation_path)
    except OSError:
        return None
    if not target.is_file() or _is_disallowed_wrapper(target):
        return None

    # Normalize a windowed desktop launcher inside a dual-launcher bundle to its console peer.
    if target.name.lower() == _DESKTOP_EXE_BASENAME.lower() and _is_dual_bundle_dir(target.parent):
        console_peer = target.parent / _UNIFIED_EXE_BASENAME
        if not console_peer.is_file():
            raise CoreBundleError(
                f"PFETL Core bundle at '{target.parent}' is incomplete: missing console "
                f"executable '{_UNIFIED_EXE_BASENAME}'. Reinstall or repair PFETL Core."
            )
        invocation_path = os.path.abspath(str(console_peer))
        target = Path(invocation_path)

    fingerprint = compute_executable_fingerprint(target)
    if fingerprint is None:
        return None

    prefix: tuple[str, ...]
    if as_module:
        prefix = (invocation_path, "-m", "personal_finance_etl")
        label = "python-module"
    elif "pfetl.exe" == target.name.lower() or target.name.lower() == "pfetl":
        prefix = (invocation_path,)
        label = "console-cli"
    else:
        prefix = (invocation_path,)
        label = "unified-executable"

    return CoreCommand(
        source=source,
        mode=mode,
        executable_path=invocation_path,
        argv_prefix=prefix,
        launch_kind_label=label,
        fingerprint=fingerprint,
    )


def _resolve_env_override() -> CoreCommand | None:
    """Resolve candidate from `PFETL_CORE_EXE` environment variable if configured."""
    raw = os.environ.get(CORE_EXE_ENV_OVERRIDE, "").strip()
    if not raw:
        return None
    candidate = Path(raw)
    if _is_python_interpreter(candidate):
        return _build_command_for_file(
            candidate,
            source="env-override",
            mode=ResolutionMode.AUTOMATIC,
            as_module=True,
        )
    return _build_command_for_file(
        candidate,
        source="env-override",
        mode=ResolutionMode.AUTOMATIC,
    )


def _resolve_global_cli(mode: ResolutionMode) -> CoreCommand | None:
    """Resolve globally installed `pfetl` console entrypoint on PATH."""
    found = shutil.which("pfetl")
    if not found:
        return None
    return _build_command_for_file(Path(found), source="global-cli", mode=mode)


def _resolve_installed_registry(mode: ResolutionMode) -> CoreCommand | None:
    """Locate an installed Core console executable via the per-user Windows registry."""
    if sys.platform != "win32":
        return None
    try:
        import winreg  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _CORE_REG_KEY) as key:
            install_dir_raw, _ = winreg.QueryValueEx(key, _CORE_REG_INSTALL_DIR)
    except OSError:
        return None
    if not isinstance(install_dir_raw, str) or not install_dir_raw.strip():
        return None
    install_dir = Path(install_dir_raw.strip())
    if not install_dir.is_absolute():
        return None
    bin_console = install_dir / "bin" / _UNIFIED_EXE_BASENAME
    return _build_command_for_file(bin_console, source="installed-registry", mode=mode)


def _resolve_default_installed(mode: ResolutionMode) -> CoreCommand | None:
    """Locate Core at the standard per-user Windows installation directory."""
    if sys.platform != "win32":
        return None
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        return None
    bin_console = (
        Path(local_app_data) / "Programs" / "PFETL" / "Core" / "bin" / _UNIFIED_EXE_BASENAME
    )
    return _build_command_for_file(bin_console, source="installed-default", mode=mode)


def _resolve_bundled_portable(mode: ResolutionMode) -> CoreCommand | None:
    """Search known Studio-adjacent portable directories for a bundled Core executable."""
    search_roots: list[Path] = [Path(sys.executable).resolve().parent]
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass is not None:
        meipass_path = Path(str(meipass)).resolve()
        if meipass_path not in search_roots:
            search_roots.append(meipass_path)

    for root in search_roots:
        for candidate in (
            root / "core" / _UNIFIED_EXE_BASENAME,
            root / "core" / _CLI_BASENAME,
            root / _UNIFIED_EXE_BASENAME,
        ):
            cmd = _build_command_for_file(candidate, source="bundled-portable", mode=mode)
            if cmd is not None:
                return cmd
    return None


def _resolve_python_env(
    mode: ResolutionMode,
    *,
    selected_path: str | None = None,
) -> CoreCommand | None:
    """Resolve Core from the active or explicitly selected Python environment."""
    is_frozen = bool(getattr(sys, "frozen", False) or getattr(sys, "_MEIPASS", None))
    if selected_path:
        target = Path(selected_path).expanduser()
        if target.is_dir():
            scripts_dir = target / ("Scripts" if sys.platform == "win32" else "bin")
            cli_cmd = _build_command_for_file(
                scripts_dir / _CLI_BASENAME,
                source="python-env",
                mode=mode,
            )
            if cli_cmd is not None:
                return cli_cmd
            py_name = "python.exe" if sys.platform == "win32" else "python"
            return _build_command_for_file(
                scripts_dir / py_name,
                source="python-env",
                mode=mode,
                as_module=True,
            )
        if _is_python_interpreter(target):
            return _build_command_for_file(
                target,
                source="python-env",
                mode=mode,
                as_module=True,
            )
        return _build_command_for_file(target, source="python-env", mode=mode)

    # Never invoke a frozen Studio executable as a Python interpreter.
    if is_frozen:
        return None

    scripts_value = sysconfig.get_path("scripts")
    candidate_dirs: list[Path] = []
    if scripts_value:
        candidate_dirs.append(Path(scripts_value))
    exe_parent = Path(sys.executable).resolve().parent
    if exe_parent not in candidate_dirs:
        candidate_dirs.append(exe_parent)

    for scripts_dir in candidate_dirs:
        cli_cmd = _build_command_for_file(
            scripts_dir / _CLI_BASENAME,
            source="installed-env",
            mode=mode,
        )
        if cli_cmd is not None:
            return cli_cmd

    return _build_command_for_file(
        Path(sys.executable),
        source="installed-module",
        mode=mode,
        as_module=True,
    )


def _resolve_dev_checkout(mode: ResolutionMode) -> CoreCommand | None:
    """Resolve Core from a sibling `personal-finance-etl` development checkout."""
    repo_root = Path(__file__).resolve().parents[3]
    sibling_root = repo_root.parent / "personal-finance-etl"
    if not sibling_root.is_dir():
        return None

    venv_scripts = sibling_root / ".venv" / ("Scripts" if sys.platform == "win32" else "bin")
    candidates = (
        (sibling_root / "dist" / "windows" / "PFETL" / _UNIFIED_EXE_BASENAME, "dev-dist"),
        (sibling_root / "dist" / _UNIFIED_EXE_BASENAME, "dev-dist"),
        (venv_scripts / _CLI_BASENAME, "dev-venv"),
    )
    for path, source in candidates:
        cmd = _build_command_for_file(path, source=source, mode=mode)
        if cmd is not None:
            return cmd
    return None


def build_parent_core_command(host: ParentCoreHost) -> CoreCommand | None:
    """Build a canonical `CoreCommand` pinned to the launching Core host process."""
    return _build_command_for_file(
        host.executable_path,
        source="parent-host",
        mode=ResolutionMode.AUTOMATIC,
        as_module=(host.mode == "module"),
    )


def resolve_core_candidates(
    mode: ResolutionMode,
    *,
    explicit_path: str | None = None,
) -> list[CoreCommand]:
    """Discover trusted Core executable candidates according to `mode`.

    Explicit modes never silently fall back to unrelated installations.
    """
    candidates: list[CoreCommand] = []
    seen_prefixes: set[tuple[str, ...]] = set()

    def _add(cmd: CoreCommand | None) -> None:
        if cmd is not None and cmd.argv_prefix not in seen_prefixes:
            seen_prefixes.add(cmd.argv_prefix)
            candidates.append(cmd)

    if mode == ResolutionMode.AUTOMATIC:
        _add(_resolve_env_override())
        _add(_resolve_bundled_portable(mode))
        _add(_resolve_python_env(mode))
        _add(_resolve_global_cli(mode))
        _add(_resolve_installed_registry(mode))
        _add(_resolve_default_installed(mode))
        _add(_resolve_dev_checkout(mode))
        return candidates

    if mode == ResolutionMode.GLOBAL_CLI:
        _add(_resolve_global_cli(mode))
        return candidates

    if mode == ResolutionMode.EXPLICIT_FILE:
        if explicit_path:
            target = Path(explicit_path)
            _add(
                _build_command_for_file(
                    target,
                    source="user-selected",
                    mode=mode,
                    as_module=_is_python_interpreter(target),
                )
            )
        return candidates

    if mode == ResolutionMode.PYTHON_ENV:
        _add(_resolve_python_env(mode, selected_path=explicit_path))
        return candidates

    if mode == ResolutionMode.BUNDLED_PORTABLE:
        _add(_resolve_bundled_portable(mode))
        return candidates

    if mode == ResolutionMode.DEV_CHECKOUT:
        _add(_resolve_dev_checkout(mode))
        return candidates

    return candidates


def discover_core_executables(
    recent_paths: list[str] | tuple[str, ...] | None = None,
) -> list[DiscoveredCore]:
    """Enumerate unique available Core installations without spawning subprocesses."""
    candidates: list[CoreCommand] = []

    def _collect(fn: CoreCommand | None) -> None:
        if fn is not None:
            candidates.append(fn)

    for resolver_fn in (
        _resolve_env_override,
        lambda: _resolve_bundled_portable(ResolutionMode.AUTOMATIC),
        lambda: _resolve_installed_registry(ResolutionMode.AUTOMATIC),
        lambda: _resolve_default_installed(ResolutionMode.AUTOMATIC),
        lambda: _resolve_global_cli(ResolutionMode.AUTOMATIC),
        lambda: _resolve_python_env(ResolutionMode.AUTOMATIC),
        lambda: _resolve_dev_checkout(ResolutionMode.AUTOMATIC),
    ):
        try:
            _collect(resolver_fn())
        except CoreBundleError:
            pass

    for raw_path in recent_paths or ():
        try:
            target = Path(raw_path)
            _collect(
                _build_command_for_file(
                    target,
                    source="user-selected",
                    mode=ResolutionMode.EXPLICIT_FILE,
                    as_module=_is_python_interpreter(target),
                )
            )
        except CoreBundleError:
            pass

    seen: set[str] = set()
    discovered: list[DiscoveredCore] = []
    for cmd in candidates:
        norm_key = os.path.normcase(os.path.abspath(cmd.executable_path))
        if norm_key in seen:
            continue
        seen.add(norm_key)
        tag = _SOURCE_LABELS.get(cmd.source, cmd.source)
        discovered.append(
            DiscoveredCore(
                executable_path=cmd.executable_path,
                source=cmd.source,
                label=f"[{tag}] {os.path.basename(cmd.executable_path)} — {cmd.executable_path}",
                as_module=(cmd.launch_kind_label == "python-module"),
            )
        )
    return discovered


def _has_required_flags(help_text: str, required_flags: tuple[str, ...]) -> bool:
    """Return True when every required CLI option flag appears in `help_text`."""
    return all(flag in help_text for flag in required_flags)


def _extract_version_line(stdout: str, stderr: str) -> str:
    """Select the primary non-empty output line reported by `--version`."""
    for blob in (stdout, stderr):
        for line in blob.splitlines():
            clean = line.strip()
            if clean:
                return clean
    return ""


def probe_command_capabilities(
    command: CoreCommand,
    *,
    timeout_seconds: float = 45.0,
) -> CoreCapability:
    """Probe a candidate command for identity, supported version, run, and GUI flags."""
    checked_at = datetime.now(UTC)
    current_fp = compute_executable_fingerprint(Path(command.executable_path))
    if current_fp is None:
        return CoreCapability(
            checked_at=checked_at,
            status=CapabilityStatus.UNAVAILABLE,
            reason=f"Executable not found or unreadable: '{command.executable_path}'.",
        )
    if command.fingerprint is not None and current_fp != command.fingerprint:
        return CoreCapability(
            checked_at=checked_at,
            status=CapabilityStatus.ERROR,
            reason="Executable changed on disk during validation; re-select and confirm.",
        )

    ver_res = run_bounded_probe(
        [*command.argv_prefix, "--version"],
        timeout_seconds=timeout_seconds,
    )
    if ver_res.timed_out:
        return CoreCapability(
            checked_at=checked_at,
            status=CapabilityStatus.ERROR,
            reason="Timed out waiting for Core version probe.",
        )
    if not ver_res.ok:
        detail = ver_res.error_message or ver_res.stderr.strip() or ver_res.stdout.strip()
        return CoreCapability(
            checked_at=checked_at,
            status=CapabilityStatus.ERROR,
            reason=f"Version probe failed (exit {ver_res.exit_code}): {detail or 'unknown error'}.",
        )

    raw_ver = _extract_version_line(ver_res.stdout, ver_res.stderr)
    parsed_ver = parse_semantic_version(raw_ver, required_prefix=_VERSION_IDENTITY_PREFIX)
    if parsed_ver is None:
        return CoreCapability(
            raw_version=raw_ver,
            checked_at=checked_at,
            status=CapabilityStatus.UNSUPPORTED,
            reason=(
                f"Unrecognized Core version identity '{raw_ver or 'EMPTY'}'. "
                "Expected literal prefix 'pfetl ' followed by a strict semantic version."
            ),
        )

    if not parsed_ver.is_supported_core():
        return CoreCapability(
            version=parsed_ver,
            raw_version=raw_ver,
            checked_at=checked_at,
            status=CapabilityStatus.UNSUPPORTED,
            reason=(
                f"Core {parsed_ver.format()} is outside the supported compatibility window "
                f"({format_supported_range()})."
            ),
        )

    run_res = run_bounded_probe(
        [*command.argv_prefix, "run", "--help"],
        timeout_seconds=timeout_seconds,
    )
    run_help = f"{run_res.stdout}\n{run_res.stderr}"
    can_run = run_res.ok and _has_required_flags(run_help, ("--config", "--rules", "--cron"))

    gui_res = run_bounded_probe(
        [*command.argv_prefix, "gui", "--help"],
        timeout_seconds=timeout_seconds,
    )
    gui_help = f"{gui_res.stdout}\n{gui_res.stderr}"
    can_open_exact_gui = gui_res.ok and _has_required_flags(gui_help, ("--config", "--rules"))

    if not can_run:
        return CoreCapability(
            version=parsed_ver,
            raw_version=raw_ver,
            can_run=False,
            can_open_exact_gui=can_open_exact_gui,
            checked_at=checked_at,
            status=CapabilityStatus.UNSUPPORTED,
            reason=(
                "Selected executable does not advertise required unattended flags "
                "(--config, --rules, --cron)."
            ),
        )

    note = ""
    if not can_open_exact_gui:
        note = "Run Pipeline supported; exact-profile desktop GUI launch is unavailable."
    return CoreCapability(
        version=parsed_ver,
        raw_version=raw_ver,
        can_run=True,
        can_open_exact_gui=can_open_exact_gui,
        checked_at=checked_at,
        status=CapabilityStatus.SUPPORTED,
        reason=note,
    )


def probe_command_version(
    command: CoreCommand,
    *,
    timeout_seconds: float = 45.0,
) -> tuple[SemanticVersion | None, str, str]:
    """Run a single bounded `--version` probe returning `(version, raw_line, error_reason)`."""
    ver_res = run_bounded_probe(
        [*command.argv_prefix, "--version"],
        timeout_seconds=timeout_seconds,
    )
    if ver_res.timed_out:
        return None, "", "Timed out waiting for Core version probe."
    if not ver_res.ok:
        detail = ver_res.error_message or ver_res.stderr.strip() or ver_res.stdout.strip()
        return (
            None,
            "",
            f"Version probe failed (exit {ver_res.exit_code}): {detail or 'unknown error'}.",
        )
    raw_ver = _extract_version_line(ver_res.stdout, ver_res.stderr)
    parsed_ver = parse_semantic_version(raw_ver, required_prefix=_VERSION_IDENTITY_PREFIX)
    if parsed_ver is None:
        return (
            None,
            raw_ver,
            (
                f"Unrecognized Core version identity '{raw_ver or 'EMPTY'}'. "
                "Expected literal prefix 'pfetl ' followed by a strict semantic version."
            ),
        )
    if not parsed_ver.is_supported_core():
        return (
            parsed_ver,
            raw_ver,
            (
                f"Core {parsed_ver.format()} is outside the supported compatibility window "
                f"({format_supported_range()})."
            ),
        )
    return parsed_ver, raw_ver, ""


def verify_command_identity_unchanged(command: CoreCommand) -> tuple[bool, str]:
    """Verify the saved executable still exists at its canonical path with matching identity."""
    current_fp = compute_executable_fingerprint(Path(command.executable_path))
    if current_fp is None:
        return False, f"Selected Core executable is missing: '{command.executable_path}'."
    if command.fingerprint is not None and current_fp != command.fingerprint:
        return (
            False,
            "Selected Core executable has changed or been upgraded on disk. "
            "Open Core Setup to revalidate and confirm.",
        )
    return True, ""
