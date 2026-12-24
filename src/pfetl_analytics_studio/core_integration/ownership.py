"""Managed server ownership detection and shared refresh interlock primitive.

Owns
----
- Canonical ownership environment variable and marker constants matching PFETL Core
  and the Studio system tray host.
- Detection of standalone, tray-managed, Core-managed, and unknown managed modes.
- Non-destructive `FileLock`-based refresh interlock shared across process boundaries.

Does not own
------------
- NiceGUI rendering or coordinator state transitions (owned by `service.py` / `ui/`).
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from filelock import FileLock, Timeout

from pfetl_analytics_studio.core_integration.models import CoreOwnershipMode

STUDIO_OWNER_ENV = "PFETL_STUDIO_OWNER"
OWNER_CORE = "core-v1"
OWNER_TRAY = "tray-v1"
CORE_PARENT_EXE_ENV = "PFETL_CORE_PARENT_EXE"
CORE_PARENT_MODE_ENV = "PFETL_CORE_PARENT_MODE"
CORE_PARENT_PID_ENV = "PFETL_CORE_PARENT_PID"

ParentLaunchMode = Literal["executable", "module"]


@dataclass(frozen=True)
class ParentCoreHost:
    """Identity hints describing the running PFETL Core host process.

    `executable_path` identifies the console command endpoint used for probes and
    pipeline runs, while `pid` identifies the window-owner process (which may be a
    separate windowed desktop launcher inside a dual-launcher bundle).
    """

    executable_path: Path
    mode: ParentLaunchMode
    pid: int | None = None


def read_parent_core_host(env: Mapping[str, str] | None = None) -> ParentCoreHost | None:
    """Parse parent Core host identity hints from process environment variables.

    Returns `None` when `PFETL_CORE_PARENT_EXE` is absent or blank, or when
    `PFETL_CORE_PARENT_MODE` carries an unrecognized value.
    """
    source = os.environ if env is None else env
    raw_exe = str(source.get(CORE_PARENT_EXE_ENV, "")).strip()
    if not raw_exe:
        return None

    raw_mode = str(source.get(CORE_PARENT_MODE_ENV, "")).strip().lower()
    if raw_mode == "executable":
        mode: ParentLaunchMode = "executable"
    elif raw_mode == "module":
        mode = "module"
    else:
        return None

    raw_pid = str(source.get(CORE_PARENT_PID_ENV, "")).strip()
    pid: int | None = None
    if raw_pid:
        try:
            parsed_pid = int(raw_pid)
            if parsed_pid > 0:
                pid = parsed_pid
        except ValueError:
            pid = None

    return ParentCoreHost(
        executable_path=Path(raw_exe),
        mode=mode,
        pid=pid,
    )


def detect_ownership_mode(
    *,
    runtime_file: Path | None,
    env: Mapping[str, str] | None = None,
) -> CoreOwnershipMode:
    """Classify how this Studio server process is owned for lifecycle coordination.

    Returns
    -------
    CoreOwnershipMode
        `STANDALONE` when no runtime file is configured; `CORE_MANAGED` or
        `TRAY_MANAGED` for recognized ownership markers; `UNKNOWN_MANAGED` when a
        runtime file exists without a recognized owner marker.
    """
    if runtime_file is None:
        return CoreOwnershipMode.STANDALONE
    source = os.environ if env is None else env
    marker = str(source.get(STUDIO_OWNER_ENV, "")).strip()
    if marker == OWNER_CORE:
        return CoreOwnershipMode.CORE_MANAGED
    if marker == OWNER_TRAY:
        return CoreOwnershipMode.TRAY_MANAGED
    return CoreOwnershipMode.UNKNOWN_MANAGED


def build_refresh_lock_path(runtime_file: Path) -> Path:
    """Return the canonical shared refresh-interlock lock path for `runtime_file`."""
    return Path(f"{runtime_file.resolve()}.refresh.lock")


class RefreshInterlock:
    """Non-destructive cross-process interlock coordinating refresh vs host shutdown."""

    def __init__(self, runtime_file: Path) -> None:
        """Bind an interlock instance to the canonical `runtime_file` lock marker."""
        self.runtime_file = runtime_file
        self.lock_path = build_refresh_lock_path(runtime_file)
        self._lock: FileLock | None = None
        self._held = False

    @property
    def is_held(self) -> bool:
        """Return True when this interlock instance currently holds the lock."""
        return self._held

    def try_acquire(self) -> tuple[bool, str]:
        """Attempt a non-blocking acquire of the shared refresh interlock.

        Returns
        -------
        tuple[bool, str]
            `(True, "")` on success, or `(False, reason)` when busy or unavailable.
        """
        if self._held:
            return True, ""
        try:
            self.lock_path.parent.mkdir(parents=True, exist_ok=True)
            lock = FileLock(str(self.lock_path), preserve_lock_file=True, thread_local=False)
            lock.acquire(timeout=0)
        except Timeout:
            return False, "Another lifecycle operation currently holds the refresh interlock."
        except OSError as exc:
            return False, f"Unable to acquire refresh interlock: {exc}"
        self._lock = lock
        self._held = True
        return True, ""

    def release(self) -> None:
        """Release the shared refresh interlock safely without removing the lock marker."""
        if not self._held or self._lock is None:
            return
        lock = self._lock
        self._lock = None
        self._held = False
        try:
            lock.release()
        except OSError:
            pass


def is_refresh_interlock_held(runtime_file: Path) -> bool:
    """Return True if another process currently holds the refresh interlock."""
    interlock = RefreshInterlock(runtime_file)
    acquired, _ = interlock.try_acquire()
    if acquired:
        interlock.release()
        return False
    return True
