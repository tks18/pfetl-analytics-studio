"""Deprecated compatibility re-export for ``pfetl_analytics_studio.data.control_plane``.

Import ``ControlPlaneQueryPort``, ``TypedControlPlaneQueryPort``, and
``ControlPlaneReader`` from ``pfetl_analytics_studio.data.control_plane``
in all new and migrated modules.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.control_plane import ControlPlaneQueryPort, ControlPlaneReader

__all__ = [
    "ControlPlaneQueryPort",
    "ControlPlaneReader",
]
