"""Read-only SQLite Control Plane query port and adapter.

Owns
----
- ``ControlPlaneQueryPort`` and ``ControlPlaneReader``.

Does not own
-------------
- DuckDB warehouse connections or Studio persistence SQLite state.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.control_plane.contracts import (
    ControlPlaneQueryPort,
    TypedControlPlaneQueryPort,
)
from pfetl_analytics_studio.data.control_plane.reader import ControlPlaneReader

__all__ = [
    "ControlPlaneQueryPort",
    "ControlPlaneReader",
    "TypedControlPlaneQueryPort",
]
