"""Platform-specific subprocess launch policy, probing, and log sanitization.

Owns
----
- Windows process creation flags suppressing unwanted console windows while allowing
  controlled job breakaway for independent desktop launches only.
- Actual Windows Job Object membership and breakaway-permission probing.
- Child environment hygiene (stripping Studio ownership markers and restoring loader
  paths when running inside a frozen bundle).
- Bounded non-interactive probe execution with strict timeout and cleanup.
- ANSI/control-character sanitization and bounded thread-safe log buffering.

Does not own
------------
- Executable candidate discovery (owned by `resolver.py`).
- Pipeline preflight or publication verification (owned by `preflight.py` / `service.py`).
"""

from __future__ import annotations

import ctypes
import os
import re
import subprocess
import sys
import threading
import time
from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass

from pfetl_analytics_studio.core_integration.models import LaunchKind
from pfetl_analytics_studio.core_integration.ownership import (
    CORE_PARENT_EXE_ENV,
    CORE_PARENT_MODE_ENV,
    CORE_PARENT_PID_ENV,
    STUDIO_OWNER_ENV,
)

_ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

_MAX_LOG_LINE_LEN = 400
_DEFAULT_MAX_LOG_LINES = 200
_DEFAULT_PROBE_TIMEOUT_SECONDS = 45.0
_DEFAULT_MAX_PROBE_BYTES = 16384

_JOB_OBJECT_EXTENDED_LIMIT_INFO_CLASS = 9
_JOB_OBJECT_LIMIT_BREAKAWAY_OK = 0x00000800
_JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK = 0x00001000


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


@dataclass(frozen=True)
class ProbeResult:
    """Bounded result returned by a non-interactive Core CLI validation probe."""

    exit_code: int | None
    stdout: str
    stderr: str
    timed_out: bool = False
    error_message: str = ""

    @property
    def ok(self) -> bool:
        """Return True when the probe exited cleanly with status code zero."""
        return not self.timed_out and not self.error_message and self.exit_code == 0


def can_break_away_from_current_job() -> bool:
    """Return True when launching an independent desktop child can escape the current job.

    On POSIX systems returns True. On Windows, inspects whether the current process
    belongs to a Job Object and, if so, verifies that explicit breakaway is permitted.
    """
    if sys.platform != "win32":
        return True
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.GetCurrentProcess.restype = ctypes.c_void_p
        kernel32.IsProcessInJob.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_int),
        ]
        kernel32.IsProcessInJob.restype = ctypes.c_int
        in_job = ctypes.c_int(0)
        current_proc = kernel32.GetCurrentProcess()
        if not kernel32.IsProcessInJob(current_proc, None, ctypes.byref(in_job)):
            return False
        if not in_job.value:
            return True

        kernel32.QueryInformationJobObject.argtypes = [
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.c_void_p,
            ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        kernel32.QueryInformationJobObject.restype = ctypes.c_int
        info = _JobObjectExtendedLimitInfo()
        ret_len = ctypes.c_uint32(0)
        if not kernel32.QueryInformationJobObject(
            None,
            _JOB_OBJECT_EXTENDED_LIMIT_INFO_CLASS,
            ctypes.byref(info),
            ctypes.sizeof(info),
            ctypes.byref(ret_len),
        ):
            return False
        flags = int(info.BasicLimitInformation.LimitFlags)
        return bool(
            flags & (_JOB_OBJECT_LIMIT_BREAKAWAY_OK | _JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK)
        )
    except OSError:
        return False


def build_subprocess_creation_flags(
    launch_kind: LaunchKind,
    *,
    allow_gui_breakaway: bool = False,
) -> int:
    """Compute platform-appropriate process creation flags for a Core invocation.

    On Windows, always applies `CREATE_NO_WINDOW` to prevent spurious console windows.
    Applies `CREATE_BREAKAWAY_FROM_JOB` exclusively for desktop GUI launches when
    breakaway is permitted. Returns `0` on non-Windows platforms.
    """
    if sys.platform != "win32":
        return 0
    flags = int(getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if launch_kind is LaunchKind.GUI and allow_gui_breakaway:
        flags |= int(getattr(subprocess, "CREATE_BREAKAWAY_FROM_JOB", 0))
    return flags


def build_sanitized_child_env(
    base_env: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Build a child process environment stripped of Studio-specific ownership hints.

    Preserves user configuration/credential variables needed by Core while removing
    `PFETL_STUDIO_OWNER` and restoring original library-path variables when running
    from a frozen executable bundle.
    """
    env = dict(os.environ if base_env is None else base_env)
    env.pop(STUDIO_OWNER_ENV, None)
    env.pop(CORE_PARENT_EXE_ENV, None)
    env.pop(CORE_PARENT_MODE_ENV, None)
    env.pop(CORE_PARENT_PID_ENV, None)
    env["PYTHONUNBUFFERED"] = "1"
    env.setdefault("PYTHONIOENCODING", "utf-8")

    is_frozen = bool(getattr(sys, "frozen", False) or getattr(sys, "_MEIPASS", None))
    if is_frozen:
        for var_name in ("LD_LIBRARY_PATH", "LIBPATH", "DYLD_LIBRARY_PATH"):
            orig_key = f"{var_name}_ORIG"
            if orig_key in env:
                env[var_name] = env.pop(orig_key)
            else:
                env.pop(var_name, None)
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass and "PATH" in env:
            meipass_norm = os.path.normcase(os.path.abspath(str(meipass)))
            parts = [
                p
                for p in env["PATH"].split(os.pathsep)
                if os.path.normcase(os.path.abspath(p)) != meipass_norm
            ]
            env["PATH"] = os.pathsep.join(parts)
    return env


def run_bounded_probe(
    argv: list[str] | tuple[str, ...],
    *,
    timeout_seconds: float = _DEFAULT_PROBE_TIMEOUT_SECONDS,
    max_output_bytes: int = _DEFAULT_MAX_PROBE_BYTES,
    extra_env: Mapping[str, str] | None = None,
) -> ProbeResult:
    """Execute a short-lived non-interactive validation probe safely.

    Always runs with `shell=False`, `stdin=DEVNULL`, hidden console policy on Windows,
    strict timeout, and bounded output decoding.
    """
    cmd = list(argv)
    if not cmd:
        return ProbeResult(exit_code=None, stdout="", stderr="", error_message="Empty command.")

    child_env = build_sanitized_child_env()
    if extra_env:
        child_env.update(extra_env)

    popen_kwargs: dict[str, object] = {
        "stdin": subprocess.DEVNULL,
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
        "shell": False,
        "env": child_env,
    }
    if sys.platform == "win32":
        popen_kwargs["creationflags"] = build_subprocess_creation_flags(LaunchKind.PROBE)

    try:
        proc = subprocess.Popen(cmd, **popen_kwargs)  # type: ignore[call-overload]  # pylint: disable=consider-using-with
    except OSError as exc:
        return ProbeResult(
            exit_code=None,
            stdout="",
            stderr="",
            error_message=f"Failed to start process: {exc}",
        )

    out_chunks: list[bytes] = []
    err_chunks: list[bytes] = []

    def _drain(pipe: object, target: list[bytes]) -> None:
        if pipe is None:
            return
        read_fn = getattr(pipe, "read", None)
        if not callable(read_fn):
            return
        remaining = max_output_bytes
        try:
            while remaining > 0:
                chunk = read_fn(min(4096, remaining))
                if not isinstance(chunk, bytes) or not chunk:
                    break
                target.append(chunk)
                remaining -= len(chunk)
            # Drain any trailing bytes without retaining them to avoid deadlocks.
            while True:
                extra = read_fn(4096)
                if not isinstance(extra, bytes) or not extra:
                    break
        except OSError:
            pass

    t_out = threading.Thread(target=_drain, args=(proc.stdout, out_chunks), daemon=True)
    t_err = threading.Thread(target=_drain, args=(proc.stderr, err_chunks), daemon=True)
    t_out.start()
    t_err.start()

    timed_out = False
    deadline = time.monotonic() + max(0.5, timeout_seconds)
    while proc.poll() is None:
        if time.monotonic() >= deadline:
            timed_out = True
            try:
                proc.kill()
            except OSError:
                pass
            break
        time.sleep(0.05)

    try:
        proc.wait(timeout=2.0)
    except subprocess.TimeoutExpired:
        pass
    t_out.join(timeout=1.0)
    t_err.join(timeout=1.0)
    for pipe in (proc.stdout, proc.stderr):
        if pipe is not None:
            try:
                pipe.close()
            except OSError:
                pass

    stdout_text = b"".join(out_chunks).decode("utf-8", errors="replace")
    stderr_text = b"".join(err_chunks).decode("utf-8", errors="replace")
    return ProbeResult(
        exit_code=None if timed_out else proc.returncode,
        stdout=stdout_text,
        stderr=stderr_text,
        timed_out=timed_out,
        error_message="Probe timed out." if timed_out else "",
    )


def focus_process_main_window(pid: int) -> tuple[bool, str]:
    """Bring the visible top-level window owned by `pid` to the foreground on Windows.

    Returns `(True, message)` on success or `(False, reason)` when unsupported or no
    matching window is found.
    """
    if pid <= 0:
        return False, "Parent Core process identifier is invalid."
    if sys.platform != "win32":
        return False, "Window focusing is only supported on Windows."

    try:
        from ctypes import wintypes  # noqa: PLC0415  # pylint: disable=import-outside-toplevel

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        matched_hwnds: list[int] = []
        sw_restore = 9

        enum_proc_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def _enum_callback(hwnd: int, _lparam: int) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            win_pid = wintypes.DWORD(0)
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(win_pid))
            if int(win_pid.value) != pid:
                return True
            title_len = int(user32.GetWindowTextLengthW(hwnd))
            owner = user32.GetWindow(hwnd, 4)  # GW_OWNER
            if title_len > 0 and not owner:
                matched_hwnds.append(int(hwnd))
                return False
            return True

        callback = enum_proc_type(_enum_callback)
        user32.EnumWindows(callback, 0)
        if not matched_hwnds:
            return False, "Parent PFETL Core window could not be located."

        hwnd = matched_hwnds[0]
        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, sw_restore)
        user32.SetForegroundWindow(hwnd)
        return True, "Switched to the running PFETL Core window."
    except (OSError, AttributeError) as exc:
        return False, f"Unable to focus PFETL Core window: {exc}"


def sanitize_log_line(raw: str, *, max_length: int = _MAX_LOG_LINE_LEN) -> str:
    """Strip ANSI sequences and control characters, applying carriage-return overwrite."""
    if "\r" in raw:
        segments = [seg for seg in raw.split("\r") if seg]
        text = segments[-1] if segments else ""
    else:
        text = raw
    text = _ANSI_ESCAPE_RE.sub("", text)
    text = _CONTROL_CHAR_RE.sub("", text)
    text = text.strip()
    if len(text) > max_length:
        text = text[: max_length - 1] + "…"
    return text


class BoundedLogBuffer:
    """Thread-safe bounded ring buffer retaining recent sanitized CLI output lines."""

    def __init__(self, max_lines: int = _DEFAULT_MAX_LOG_LINES) -> None:
        """Initialize an empty bounded log buffer."""
        self._lock = threading.Lock()
        self._lines: deque[str] = deque(maxlen=max(1, max_lines))
        self._cursor = 0

    def append_raw(self, raw_line: str) -> None:
        """Sanitize and append a single output line if non-empty after cleaning."""
        cleaned = sanitize_log_line(raw_line)
        if not cleaned:
            return
        with self._lock:
            self._lines.append(cleaned)
            self._cursor += 1

    def clear(self) -> None:
        """Remove all buffered log lines without resetting the monotonic cursor."""
        with self._lock:
            self._lines.clear()

    def snapshot(self) -> tuple[tuple[str, ...], int]:
        """Return `(lines_tuple, monotonic_cursor)` atomically."""
        with self._lock:
            return tuple(self._lines), self._cursor
