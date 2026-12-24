"""Windows-friendly system tray host for PFETL Analytics Studio."""

from __future__ import annotations

import ctypes
import os
import signal
import subprocess
import sys
import threading
import time
import webbrowser
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import pystray  # type: ignore[import-untyped]
from PIL import Image, ImageDraw
from platformdirs import user_data_dir

from pfetl_analytics_studio import __version__
from pfetl_analytics_studio.core_integration.ownership import (
    OWNER_TRAY,
    STUDIO_OWNER_ENV,
    RefreshInterlock,
)
from pfetl_analytics_studio.resources import resolve_resource_path
from pfetl_analytics_studio.server import (
    StudioServerConfig,
    append_startup_log,
    is_runtime_metadata_live,
    probe_healthz,
    read_runtime_metadata,
    remove_runtime_metadata,
    studio_log_dir,
    validate_startup_preflight,
)

_MUTEX_NAME = "Local\\PFETLAnalyticsStudioTray"
_ERROR_ALREADY_EXISTS = 183
_JOB_OBJECT_EXTENDED_LIMIT_INFO_CLASS = 9
_JOB_OBJECT_LIMIT_BREAKAWAY_OK = 0x00000800
_JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x00002000
_REFRESH_BUSY_STOP_MESSAGE = (
    "Cannot stop Analytics Studio while a Core pipeline refresh is in progress. "
    "Wait for the refresh to finish and try again."
)


class _IoCounters(ctypes.Structure):
    _fields_ = [
        ("ReadOperationCount", ctypes.c_uint64),
        ("WriteOperationCount", ctypes.c_uint64),
        ("OtherOperationCount", ctypes.c_uint64),
        ("ReadTransferCount", ctypes.c_uint64),
        ("WriteTransferCount", ctypes.c_uint64),
        ("OtherTransferCount", ctypes.c_uint64),
    ]


class _JobObjectBasicLimitInfo(ctypes.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", ctypes.c_int64),
        ("PerJobUserTimeLimit", ctypes.c_int64),
        ("LimitFlags", ctypes.c_uint32),
        ("MinimumWorkingSetSize", ctypes.c_size_t),
        ("MaximumWorkingSetSize", ctypes.c_size_t),
        ("ActiveProcessLimit", ctypes.c_uint32),
        ("Affinity", ctypes.c_size_t),
        ("PriorityClass", ctypes.c_uint32),
        ("SchedulingClass", ctypes.c_uint32),
    ]


class _JobObjectExtendedLimitInfo(ctypes.Structure):
    _fields_ = [
        ("BasicLimitInformation", _JobObjectBasicLimitInfo),
        ("IoInfo", _IoCounters),
        ("ProcessMemoryLimit", ctypes.c_size_t),
        ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryUsed", ctypes.c_size_t),
        ("PeakJobMemoryUsed", ctypes.c_size_t),
    ]


def _create_kill_on_close_job() -> int | None:
    """Create a Windows Job Object configured to kill assigned processes when closed."""
    if sys.platform != "win32":
        return None
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
    kernel32.CreateJobObjectW.restype = ctypes.c_void_p
    kernel32.SetInformationJobObject.argtypes = [
        ctypes.c_void_p,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_uint32,
    ]
    kernel32.SetInformationJobObject.restype = ctypes.c_int
    kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
    kernel32.CloseHandle.restype = ctypes.c_int

    job = kernel32.CreateJobObjectW(None, None)
    if not job:
        append_startup_log(f"tray CreateJobObjectW failed err={ctypes.get_last_error()}")
        return None

    info = _JobObjectExtendedLimitInfo()
    info.BasicLimitInformation.LimitFlags = (
        _JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | _JOB_OBJECT_LIMIT_BREAKAWAY_OK
    )
    ok = kernel32.SetInformationJobObject(
        job,
        _JOB_OBJECT_EXTENDED_LIMIT_INFO_CLASS,
        ctypes.byref(info),
        ctypes.sizeof(info),
    )
    if not ok:
        err = ctypes.get_last_error()
        kernel32.CloseHandle(job)
        append_startup_log(f"tray SetInformationJobObject failed err={err}")
        return None
    return int(job)


def _assign_process_to_job(job_handle: int | None, proc: subprocess.Popen[bytes]) -> bool:
    """Attach a spawned child server process to a kill-on-close Windows Job Object."""
    if sys.platform != "win32" or job_handle is None:
        return False
    proc_handle = getattr(proc, "_handle", None)
    if proc_handle is None:
        return False
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    kernel32.AssignProcessToJobObject.restype = ctypes.c_int
    ok = bool(
        kernel32.AssignProcessToJobObject(
            ctypes.c_void_p(job_handle), ctypes.c_void_p(int(proc_handle))
        )
    )
    if not ok:
        append_startup_log(f"tray AssignProcessToJobObject failed err={ctypes.get_last_error()}")
    return ok


def _close_job_handle(job_handle: int | None) -> None:
    """Close a previously created Windows Job Object handle."""
    if sys.platform != "win32" or job_handle is None:
        return
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
        kernel32.CloseHandle.restype = ctypes.c_int
        kernel32.CloseHandle(ctypes.c_void_p(job_handle))
    except OSError:
        pass


def studio_data_dir() -> Path:
    """Return the per-user Studio data directory."""
    path = Path(user_data_dir("pfetl-analytics-studio"))
    path.mkdir(parents=True, exist_ok=True)
    return path


def default_runtime_file() -> Path:
    """Return the default runtime metadata path used by the tray host."""
    return studio_data_dir() / "runtime.json"


def load_tray_icon_image() -> Image.Image:
    """Load the Studio logo icon for `pystray`, falling back to a generated badge."""
    for candidate_name in ("logo.ico", "logo.png"):
        path = resolve_resource_path(candidate_name)
        if path is not None:
            try:
                with Image.open(path) as img:
                    rgba = cast("Any", img.convert("RGBA"))
                    return cast("Image.Image", rgba.resize((64, 64), Image.Resampling.LANCZOS))
            except OSError:
                continue

    fallback = Image.new("RGBA", (64, 64), (15, 23, 42, 255))
    draw = ImageDraw.Draw(fallback)
    draw.rounded_rectangle((6, 6, 58, 58), radius=12, fill=(37, 99, 235, 255))
    draw.rectangle((18, 34, 26, 48), fill=(255, 255, 255, 255))
    draw.rectangle((29, 24, 37, 48), fill=(255, 255, 255, 255))
    draw.rectangle((40, 16, 48, 48), fill=(255, 255, 255, 255))
    return fallback


def _open_path_in_explorer(path: Path) -> None:
    """Open a local folder in the OS file explorer."""
    path.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32" and hasattr(os, "startfile"):
        os.startfile(str(path))  # noqa: S606
    else:
        webbrowser.open(path.resolve().as_uri())


def _acquire_single_instance_mutex() -> int | None:
    """Acquire a Windows named mutex; return handle or None if another tray owns it."""
    if sys.platform != "win32":
        return 1
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    handle = kernel32.CreateMutexW(None, False, _MUTEX_NAME)
    if not handle:
        return None
    if ctypes.get_last_error() == _ERROR_ALREADY_EXISTS:
        kernel32.CloseHandle(handle)
        return None
    return int(handle)


def _release_single_instance_mutex(handle: int | None) -> None:
    """Release a previously acquired Windows named mutex handle."""
    if sys.platform != "win32" or handle is None:
        return
    try:
        ctypes.WinDLL("kernel32", use_last_error=True).CloseHandle(handle)
    except OSError:
        pass


@dataclass
class StudioTrayController:
    """Manages the Studio backend server lifecycle for the tray application."""

    config: StudioServerConfig = field(default_factory=StudioServerConfig)
    runtime_file: Path = field(default_factory=default_runtime_file)
    _process: subprocess.Popen[bytes] | None = field(default=None, init=False, repr=False)
    _job_handle: int | None = field(default=None, init=False, repr=False)
    _adopted_pid: int | None = field(default=None, init=False, repr=False)
    _live_host: str = field(default="127.0.0.1", init=False)
    _live_port: int | None = field(default=None, init=False)
    _lock: threading.RLock = field(default_factory=threading.RLock, init=False, repr=False)
    _icon: Any = field(default=None, init=False, repr=False)

    def __post_init__(self) -> None:
        """Initialize live host from launch config."""
        self._live_host = self.config.host

    @property
    def studio_url(self) -> str | None:
        """Return the active loopback URL if the server port is known."""
        if self._live_port is None:
            return None
        formatted_host = (
            f"[{self._live_host}]"
            if ":" in self._live_host and not self._live_host.startswith("[")
            else self._live_host
        )
        return f"http://{formatted_host}:{self._live_port}"

    def _release_job_handle_locked(self) -> None:
        """Close and clear the tracked Windows Job Object handle while holding `self._lock`."""
        handle = self._job_handle
        self._job_handle = None
        _close_job_handle(handle)

    def is_running(self) -> bool:
        """Return True if either the managed child or adopted server is live."""
        with self._lock:
            if self._process is not None and self._process.poll() is not None:
                self._process = None
                self._live_port = None
                self._release_job_handle_locked()
            meta = read_runtime_metadata(self.runtime_file)
            if meta is not None and is_runtime_metadata_live(meta):
                self._live_host = str(meta.get("host") or self.config.host)
                self._live_port = int(meta["port"])
                self._adopted_pid = int(meta["pid"])
                return True
            if self._process is not None and self._process.poll() is None:
                return self._live_port is not None
            return False

    def adopt_existing_if_live(self) -> bool:
        """Adopt an already-running Studio instance recorded in `runtime_file`."""
        with self._lock:
            meta = read_runtime_metadata(self.runtime_file)
            if meta is None or not is_runtime_metadata_live(meta):
                return False
            self._live_host = str(meta.get("host") or self.config.host)
            self._live_port = int(meta["port"])
            self._adopted_pid = int(meta["pid"])
            append_startup_log(
                f"tray adopted live server pid={self._adopted_pid} url={self.studio_url}"
            )
            return True

    def resolve_launch_profile(self) -> tuple[Path, Path] | None:
        """Resolve explicit CLI profile only — no automatic fallback to recent profiles.

        Returns the (settings, rules) pair only when both paths were explicitly
        supplied via CLI flags and exist on disk.  When launched standalone
        (without ``--settings`` / ``--rules``), the Studio starts profile-free
        so the UI can prompt the user or wait for pfetl-core to inject them.
        """
        if self.config.settings_path is not None and self.config.rules_path is not None:
            if self.config.settings_path.exists() and self.config.rules_path.exists():
                return self.config.settings_path, self.config.rules_path
        return None

    def _build_server_command(self) -> list[str]:
        """Build child command preferring the sibling console launcher inside OneDir bundles."""
        if getattr(sys, "frozen", False):
            exe_dir = Path(sys.executable).resolve().parent
            console_cli = exe_dir / (
                "pfetl-studio.exe" if sys.platform == "win32" else "pfetl-studio"
            )
            if (exe_dir / "_internal").is_dir():
                if not console_cli.is_file():
                    raise RuntimeError(
                        f"Incomplete Studio bundle at '{exe_dir}': missing console executable "
                        f"'{console_cli.name}'. Reinstall or repair PFETL Analytics Studio."
                    )
                cmd = [str(console_cli), "--cli"]
            else:
                sibling_server = exe_dir / "pfetl-studio-server.exe"
                if sibling_server.exists():
                    cmd = [str(sibling_server)]
                else:
                    cmd = [sys.executable, "--cli"]
        else:
            cmd = [sys.executable, "-m", "pfetl_analytics_studio.cli", "--cli"]

        cmd.extend(["--host", self.config.host])
        if self.config.port is None or self.config.port == 0:
            cmd.extend(["--port", "0", "--auto-port"])
        else:
            cmd.extend(["--port", str(self.config.port), "--auto-port"])
        cmd.extend(["--no-browser", "--runtime-file", str(self.runtime_file)])

        profile_paths = self.resolve_launch_profile()
        if profile_paths is not None:
            cmd.extend(["--settings", str(profile_paths[0]), "--rules", str(profile_paths[1])])
        return cmd

    def start_server(
        self,
        *,
        open_browser: bool = True,
        timeout_seconds: float = 45.0,
    ) -> bool:
        """Start (or adopt) the Studio server, wait for `/healthz`, and optionally open browser."""
        with self._lock:
            if self._process is not None and self._process.poll() is None:
                msg = (
                    "Analytics Studio server startup is already running or waiting to finish. "
                    "Please wait or stop the server before trying again."
                )
                append_startup_log("tray start_server skipped: managed process is already live")
                self._notify_user(msg)
                self._refresh_menu()
                return False

            if self.adopt_existing_if_live():
                self._refresh_menu()
                if open_browser and self.studio_url:
                    webbrowser.open(self.studio_url)
                return True

            if self.runtime_file.exists():
                remove_runtime_metadata(self.runtime_file)

            try:
                cmd = self._build_server_command()
            except (RuntimeError, OSError) as exc:
                msg = f"Unable to start Analytics Studio: {exc}"
                append_startup_log(f"tray command construction failed: {exc}")
                self._process = None
                self._adopted_pid = None
                self._live_port = None
                self._release_job_handle_locked()
                self._notify_user(msg)
                self._refresh_menu()
                return False

            creationflags = (
                getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
            )
            child_env = os.environ.copy()
            child_env[STUDIO_OWNER_ENV] = OWNER_TRAY
            append_startup_log(f"tray launching server cmd={' '.join(cmd)}")
            try:
                self._process = subprocess.Popen(  # noqa: SIM117  # pylint: disable=consider-using-with
                    cmd,
                    env=child_env,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=creationflags,
                )
            except OSError as exc:
                msg = f"Failed to launch Analytics Studio server process: {exc}"
                append_startup_log(f"tray server launch failed: {exc}")
                self._process = None
                self._adopted_pid = None
                self._live_port = None
                self._release_job_handle_locked()
                self._notify_user(msg)
                self._refresh_menu()
                return False

            proc = self._process
            self._adopted_pid = proc.pid
            self._release_job_handle_locked()
            job_handle = _create_kill_on_close_job()
            if job_handle is not None and _assign_process_to_job(job_handle, proc):
                self._job_handle = job_handle
            else:
                _close_job_handle(job_handle)
                self._job_handle = None

        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            with self._lock:
                if proc.poll() is not None:
                    msg = f"Analytics Studio server exited early with code {proc.returncode}."
                    append_startup_log(f"tray child server exited early code={proc.returncode}")
                    self._process = None
                    self._adopted_pid = None
                    self._live_port = None
                    self._release_job_handle_locked()
                    self._notify_user(msg)
                    self._refresh_menu()
                    return False
                meta = read_runtime_metadata(self.runtime_file)
                if meta is not None:
                    raw_port = meta.get("port")
                    raw_pid = meta.get("pid")
                    if isinstance(raw_port, int) and isinstance(raw_pid, int):
                        payload = probe_healthz(
                            str(meta.get("host") or self.config.host),
                            raw_port,
                            timeout=2.0,
                        )
                        if (
                            payload is not None
                            and payload.get("app") == "pfetl-analytics-studio"
                            and payload.get("status") == "ready"
                        ):
                            self._live_host = str(meta.get("host") or self.config.host)
                            self._live_port = raw_port
                            self._adopted_pid = raw_pid
                            append_startup_log(
                                f"tray server ready pid={self._adopted_pid} url={self.studio_url}"
                            )
                            self._refresh_menu()
                            if open_browser and self.studio_url:
                                webbrowser.open(self.studio_url)
                            return True
            time.sleep(0.5)

        with self._lock:
            if proc.poll() is not None:
                self._process = None
                self._adopted_pid = None
                self._live_port = None
                self._release_job_handle_locked()
        msg = "Analytics Studio server startup timed out waiting for health check."
        append_startup_log("tray server startup timed out waiting for /healthz")
        self._notify_user(msg)
        self._refresh_menu()
        return False

    def _notify_user(self, message: str) -> None:
        if self._icon is not None:
            try:
                self._icon.notify(message, "PFETL Analytics Studio")
            except Exception:  # noqa: BLE001
                pass

    def _notify_busy_refusal(self, message: str = _REFRESH_BUSY_STOP_MESSAGE) -> None:
        append_startup_log(f"tray lifecycle refused: {message}")
        self._notify_user(message)

    def stop_server(self) -> bool:
        """Stop the managed or adopted Studio server cleanly unless a refresh is active."""
        with self._lock:
            has_live_target = (
                self._process is not None and self._process.poll() is None
            ) or self._adopted_pid is not None
        if not has_live_target:
            with self._lock:
                job_handle = self._job_handle
                self._process = None
                self._job_handle = None
                self._adopted_pid = None
                self._live_port = None
            _close_job_handle(job_handle)
            remove_runtime_metadata(self.runtime_file)
            self._refresh_menu()
            return True

        interlock = RefreshInterlock(self.runtime_file)
        acquired, reason = interlock.try_acquire()
        if not acquired:
            self._notify_busy_refusal(reason or _REFRESH_BUSY_STOP_MESSAGE)
            return False

        try:
            with self._lock:
                proc = self._process
                job_handle = self._job_handle
                pid = self._adopted_pid
                self._process = None
                self._job_handle = None
                self._adopted_pid = None
                self._live_port = None

            if proc is not None and proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5.0)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=2.0)
            elif pid is not None and pid > 0:
                try:
                    os.kill(pid, signal.SIGTERM)
                except OSError:
                    pass

            _close_job_handle(job_handle)
            remove_runtime_metadata(self.runtime_file)
            append_startup_log("tray stopped server")
            self._refresh_menu()
            return True
        finally:
            interlock.release()

    def restart_server(self) -> bool:
        """Restart the Studio server without stealing browser focus unless refresh is active."""
        if not self.stop_server():
            return False
        return self.start_server(open_browser=False)

    def open_studio(self) -> bool:
        """Ensure the server is running and open the Studio URL in the default browser."""
        if self.is_running() and self.studio_url:
            webbrowser.open(self.studio_url)
            return True
        return self.start_server(open_browser=True)

    def open_data_folder(self) -> None:
        """Open the Studio per-user data folder."""
        _open_path_in_explorer(studio_data_dir())

    def open_logs_folder(self) -> None:
        """Open the Studio logs folder."""
        _open_path_in_explorer(studio_log_dir())

    def diagnostics_summary(self) -> str:
        """Build a concise, secret-free runtime diagnostics summary string."""
        running = self.is_running()
        state = f"Running ({self.studio_url}, PID {self._adopted_pid})" if running else "Stopped"
        lines = [
            f"PFETL Analytics Studio v{__version__}",
            f"Server: {state}",
            f"Data Dir: {studio_data_dir()}",
            f"Logs Dir: {studio_log_dir()}",
        ]
        summary = " | ".join(lines)
        append_startup_log(f"tray diagnostics: {summary}")
        return summary

    def attach_icon(self, icon: Any) -> None:
        """Attach the active `pystray.Icon` instance to this controller."""
        self._icon = icon

    def _refresh_menu(self) -> None:
        if self._icon is not None:
            try:
                self._icon.update_menu()
            except Exception:  # noqa: BLE001
                pass

    def build_menu(self) -> Any:
        """Build the `pystray` context menu reflecting live server status."""
        tray_api = cast("Any", pystray)

        def _status_text(_item: Any) -> str:
            if self.is_running() and self._live_port:
                return f"Status: Running (:{self._live_port})"
            return "Status: Stopped"

        def _can_start(_item: Any) -> bool:
            return not self.is_running()

        def _can_stop(_item: Any) -> bool:
            return self.is_running()

        def _wrap(fn: Callable[[], Any]) -> Callable[[Any, Any], None]:
            def _handler(_icon: Any, _item: Any) -> None:
                fn()

            return _handler

        return tray_api.Menu(
            tray_api.MenuItem(
                f"PFETL Analytics Studio v{__version__}",
                None,
                enabled=False,
            ),
            tray_api.MenuItem(_status_text, None, enabled=False),
            tray_api.Menu.SEPARATOR,
            tray_api.MenuItem("Open Studio", _wrap(self.open_studio), default=True),
            tray_api.MenuItem(
                "Start Server",
                _wrap(lambda: self.start_server(open_browser=False)),
                enabled=_can_start,
            ),
            tray_api.MenuItem("Stop Server", _wrap(self.stop_server), enabled=_can_stop),
            tray_api.MenuItem("Restart Server", _wrap(self.restart_server)),
            tray_api.Menu.SEPARATOR,
            tray_api.MenuItem("Open Data Folder", _wrap(self.open_data_folder)),
            tray_api.MenuItem("Open Logs Folder", _wrap(self.open_logs_folder)),
            tray_api.MenuItem(
                "Show Diagnostics",
                lambda icon, _item: self._notify_diagnostics(icon),  # pyright: ignore[reportUnknownLambdaType]
            ),
            tray_api.Menu.SEPARATOR,
            tray_api.MenuItem(
                "Exit",
                lambda icon, _item: self._exit_tray(icon),  # pyright: ignore[reportUnknownLambdaType]
            ),
        )

    def _notify_diagnostics(self, icon: Any) -> None:
        msg = self.diagnostics_summary()
        try:
            icon.notify(msg, "PFETL Analytics Studio")
        except Exception:  # noqa: BLE001
            pass

    def _exit_tray(self, icon: Any) -> None:
        if not self.stop_server():
            return
        icon.stop()


def run_tray(
    config: StudioServerConfig | None = None,
    *,
    open_browser_on_start: bool = True,
) -> int:
    """Launch the single-instance system tray host and manage the local Studio server."""
    cfg = config or StudioServerConfig()
    try:
        validate_startup_preflight(cfg)
    except Exception as exc:  # noqa: BLE001
        append_startup_log(f"tray preflight failed: {exc}")
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    mutex_handle = _acquire_single_instance_mutex()
    if mutex_handle is None:
        meta = read_runtime_metadata(default_runtime_file())
        if meta is not None and is_runtime_metadata_live(meta):
            host = str(meta.get("host") or cfg.host)
            port = int(meta["port"])
            if open_browser_on_start:
                webbrowser.open(f"http://{host}:{port}")
        append_startup_log("tray secondary launch detected; focused existing instance")
        return 0

    controller = StudioTrayController(config=cfg)
    tray_api = cast("Any", pystray)
    icon = tray_api.Icon(
        "pfetl_analytics_studio",
        load_tray_icon_image(),
        "PFETL Analytics Studio",
        menu=controller.build_menu(),
    )
    controller.attach_icon(icon)

    def _setup(tray_icon: Any) -> None:
        tray_icon.visible = True
        controller.start_server(open_browser=open_browser_on_start)

    try:
        icon.run(setup=_setup)
    finally:
        controller.stop_server()
        _release_single_instance_mutex(mutex_handle)
    return 0


if __name__ == "__main__":
    raise SystemExit(run_tray())
