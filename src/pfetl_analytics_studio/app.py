"""Root composition bootstrap and compatibility exports for PFETL Analytics Studio.

Owns
----
- ``create_app`` composition entrypoint delegating to ``presentation.shell.create_shell_app``.
- Stable re-exports of shell & application helpers for existing callers and entrypoints.

Does not own
------------
- Shell UI widget implementations (owned by ``presentation/shell``).
- Session/context state transitions (owned by ``application``).
"""

from __future__ import annotations

from pfetl_analytics_studio.application import (
    NAV_ROUTES,
    AppContext,
    AppSessionManager,
    open_and_persist_profile,
)
from pfetl_analytics_studio.presentation.shell import (
    create_shell_app as create_app,
)
from pfetl_analytics_studio.presentation.shell import (
    list_available_picker_roots,
    list_toml_picker_entries,
    pick_native_toml_file,
    render_navigation_drawer,
)

__all__ = [
    "NAV_ROUTES",
    "AppContext",
    "AppSessionManager",
    "create_app",
    "list_available_picker_roots",
    "list_toml_picker_entries",
    "open_and_persist_profile",
    "pick_native_toml_file",
    "render_navigation_drawer",
]
