"""Optional process-level read admission gate and scoped bypass for refresh verification.

Allows the server-lifetime refresh coordinator to drain in-flight read-only database
sessions and temporarily block new reads during delegated pipeline execution, while
granting a strictly thread-local bypass for internal verification and hydration.
"""

from __future__ import annotations

import contextlib
import threading
from collections.abc import Generator
from typing import Protocol

from pfetl_analytics_studio.data.errors import PFETLLockedError


class DataAccessGateProtocol(Protocol):
    """Minimal admission lease protocol implemented by the refresh coordinator gate."""

    def acquire(self) -> bool:
        """Attempt to enter a read operation lease; return False when gated."""
        ...

    def release(self) -> None:
        """Release a previously acquired read operation lease."""
        ...


_GATE_LOCK = threading.Lock()
_gate_holder: dict[str, DataAccessGateProtocol | None] = {"gate": None}
_BYPASS_STATE = threading.local()


def set_data_access_gate(gate: DataAccessGateProtocol | None) -> None:
    """Register or clear the process-wide data access gate."""
    with _GATE_LOCK:
        _gate_holder["gate"] = gate


def clear_data_access_gate() -> None:
    """Remove any registered process-wide data access gate."""
    set_data_access_gate(None)


def _is_bypass_active() -> bool:
    """Return True when the current thread holds a scoped coordinator bypass."""
    return int(getattr(_BYPASS_STATE, "depth", 0)) > 0


@contextlib.contextmanager
def data_access_gate_bypass() -> Generator[None]:
    """Grant the current thread temporary read access while the gate is closed."""
    current = int(getattr(_BYPASS_STATE, "depth", 0))
    _BYPASS_STATE.depth = current + 1
    try:
        yield
    finally:
        _BYPASS_STATE.depth = current


@contextlib.contextmanager
def enter_data_access_gate(*, resource_label: str = "database") -> Generator[None]:
    """Acquire an operation lease on the registered gate for the duration of a read session."""
    if _is_bypass_active():
        yield
        return

    with _GATE_LOCK:
        gate = _gate_holder["gate"]

    if gate is None:
        yield
        return

    if not gate.acquire():
        raise PFETLLockedError(
            f"Access to {resource_label} is temporarily paused while a delegated "
            "PFETL Core pipeline refresh is in progress."
        )
    try:
        yield
    finally:
        gate.release()
