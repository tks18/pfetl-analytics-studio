"""Non-mutating operating-system lock inspection and conflict classification helpers.

Observes whether the upstream pipeline lock file is actively held by another process
without creating, truncating, or deleting the lock marker on disk.
"""

from __future__ import annotations

from pathlib import Path

from filelock import FileLock, Timeout

_BUSY_ERROR_MARKERS: tuple[str, ...] = (
    "cannot open file",
    "being used by another process",
    "already open",
    "could not set lock",
    "lock on file",
    "conflicting lock",
    "resource temporarily unavailable",
)


def probe_pipeline_lock(lock_path: Path) -> bool:
    """Return True when `lock_path` is actively held or ownership cannot be confirmed.

    A leftover lock filename alone does not prove active ownership. When the marker
    does not exist, returns False without creating it. When a non-blocking lock probe
    times out or encounters an OS/permission error, returns True so callers treat the
    warehouse as temporarily unavailable rather than falsely unlocked.
    """
    if not lock_path.exists():
        return False

    probe = FileLock(str(lock_path), preserve_lock_file=True)
    try:
        probe.acquire(timeout=0)
    except (Timeout, OSError):
        return True

    try:
        probe.release()
    except OSError:
        pass
    return False


def is_duckdb_busy_error(exc: Exception) -> bool:
    """Return True when a DuckDB open error indicates an active concurrent writer lock."""
    lower = str(exc).lower()
    return any(marker in lower for marker in _BUSY_ERROR_MARKERS)
