"""Runtime process, CLI, tray host, and bundled resource management package.

Owns
----
- CLI parsing and console entrypoints (``main``, ``main_server``, ``main_tray``).
- NiceGUI/Uvicorn server lifecycle, loopback binding, ``/healthz``, and runtime metadata.
- System tray host lifecycle and bundled static asset resolution.

Does not own
------------
- Analytical domain queries, semantic definitions, or page layouts.
"""

from __future__ import annotations

from pfetl_analytics_studio.runtime.cli import (
    ALLOWED_LOOPBACKS,
    main,
    main_server,
    main_tray,
    validate_loopback_host,
)
from pfetl_analytics_studio.runtime.resources import resolve_resource_path
from pfetl_analytics_studio.runtime.server import StudioServerConfig, run_server
from pfetl_analytics_studio.runtime.tray import run_tray

__all__ = [
    "ALLOWED_LOOPBACKS",
    "StudioServerConfig",
    "main",
    "main_server",
    "main_tray",
    "resolve_resource_path",
    "run_server",
    "run_tray",
    "validate_loopback_host",
]
