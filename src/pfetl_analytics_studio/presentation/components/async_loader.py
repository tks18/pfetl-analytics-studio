"""Standardized async section loader implementing placeholder-to-content orchestration.

Owns
----
- `AsyncSectionStatus` lifecycle states.
- `run_async_section()` helper: renders loading placeholder, executes `loader` off the UI
  event loop via `nicegui.run.io_bound`, renders domain content or visible error barrier.

Does not own
------------
- Domain query logic or multi-section scheduling policy.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from enum import StrEnum

from nicegui import run, ui

from pfetl_analytics_studio.presentation.components.states import (
    error_state_panel,
    loading_state_card,
)

_logger = logging.getLogger(__name__)


class AsyncSectionStatus(StrEnum):
    """Execution lifecycle status of an async-loaded presentation container."""

    LOADING = "loading"
    READY = "ready"
    FAILED = "failed"


async def run_async_section[T_co](
    container: ui.column,
    loader: Callable[[], T_co],
    render_ready: Callable[[T_co], None],
    *,
    loading_title: str = "Loading analytical view...",
    loading_subtitle: str | None = None,
    error_title: str = "Failed to Load Analytical View",
) -> AsyncSectionStatus:
    """Render a loading placeholder, execute ``loader`` in I/O thread, and update ``container``."""
    container.clear()
    with container:
        loading_state_card(title=loading_title, subtitle=loading_subtitle)

    try:
        payload = await run.io_bound(loader)
    except Exception as exc:  # top-level page boundary converts errors to visible UI
        _logger.exception("Async section load failed: %s", exc)
        container.clear()
        with container:
            error_state_panel(
                title=error_title,
                message=str(exc) or "Unexpected error while loading analytical data.",
            )
        return AsyncSectionStatus.FAILED

    container.clear()
    with container:
        render_ready(payload)
    return AsyncSectionStatus.READY


__all__ = ["AsyncSectionStatus", "run_async_section"]
