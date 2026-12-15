"""Standardized async section, lazy-tab, and progressive rendering orchestration.

Owns
----
- ``LoadingPhase`` and ``AsyncSectionStatus`` lifecycle state contracts.
- ``SectionLoadOptions`` and ``run_async_section()`` with stale-response suppression
  and lightweight timing capture.
- ``LazyTabController`` deferring inactive tab queries until activation.
- ``SectionTask`` and ``run_progressive_sections()`` with secondary error isolation.

Does not own
------------
- Domain query logic or persistent/distributed task queues.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from nicegui import run, ui

from pfetl_analytics_studio.application.orchestration import (
    ContextIdentity,
    PerformanceRecorder,
    QueryTimingRecord,
)
from pfetl_analytics_studio.presentation.components.states import (
    error_state_panel,
    loading_state_card,
)

_logger = logging.getLogger(__name__)


class LoadingPhase(StrEnum):
    """Distinct presentation loading modes for analytical sections."""

    INITIAL_LOADING = "initial_loading"
    DEFERRED_LOADING = "deferred_loading"
    STALE_REFRESH = "stale_refresh"
    FAILED = "failed"
    EMPTY = "empty"


class AsyncSectionStatus(StrEnum):
    """Execution lifecycle status of an async-loaded presentation container."""

    LOADING = "loading"
    READY = "ready"
    FAILED = "failed"
    STALE_IGNORED = "stale_ignored"


@dataclass(frozen=True)
class SectionLoadOptions:
    """Optional configuration for async section loading and stale-response protection."""

    loading_title: str = "Loading analytical view..."
    loading_subtitle: str | None = None
    error_title: str = "Failed to Load Analytical View"
    loading_phase: LoadingPhase = LoadingPhase.INITIAL_LOADING
    expected_identity: ContextIdentity | None = None
    context_identity_provider: Callable[[], ContextIdentity] | None = None
    recorder: PerformanceRecorder | None = None
    operation_name: str | None = None


def _default_loading_title(phase: LoadingPhase) -> str:
    if phase == LoadingPhase.DEFERRED_LOADING:
        return "Loading deferred section..."
    if phase == LoadingPhase.STALE_REFRESH:
        return "Refreshing analytical view..."
    return "Loading analytical view..."


def _is_stale_completion(opts: SectionLoadOptions) -> bool:
    if opts.expected_identity is None or opts.context_identity_provider is None:
        return False
    return not opts.expected_identity.matches(opts.context_identity_provider())


async def run_async_section[T_co](
    container: ui.column,
    loader: Callable[[], T_co],
    render_ready: Callable[[T_co], None],
    *,
    loading_title: str | None = None,
    loading_subtitle: str | None = None,
    error_title: str | None = None,
    options: SectionLoadOptions | None = None,
) -> AsyncSectionStatus:
    """Render a loading placeholder, execute ``loader`` off-loop, and guard against stale data."""
    opts = options if options is not None else SectionLoadOptions()
    resolved_title = loading_title or (
        opts.loading_title
        if opts.loading_phase == LoadingPhase.INITIAL_LOADING
        else _default_loading_title(opts.loading_phase)
    )
    resolved_subtitle = loading_subtitle if loading_subtitle is not None else opts.loading_subtitle
    resolved_error_title = error_title or opts.error_title

    container.clear()
    with container:
        loading_state_card(title=resolved_title, subtitle=resolved_subtitle)

    started = time.perf_counter()
    try:
        payload = await run.io_bound(loader)
    except Exception as exc:  # top-level page boundary converts errors to visible UI
        if _is_stale_completion(opts):
            return AsyncSectionStatus.STALE_IGNORED
        _logger.exception("Async section load failed: %s", exc)
        container.clear()
        with container:
            error_state_panel(
                title=resolved_error_title,
                message=str(exc) or "Unexpected error while loading analytical data.",
            )
        return AsyncSectionStatus.FAILED

    if _is_stale_completion(opts):
        return AsyncSectionStatus.STALE_IGNORED

    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if opts.recorder is not None and opts.expected_identity is not None:
        opts.recorder.record(
            QueryTimingRecord(
                operation=opts.operation_name or resolved_title,
                cache_hit=False,
                query_count=1,
                query_duration_ms=elapsed_ms,
                assembly_duration_ms=elapsed_ms,
                total_duration_ms=elapsed_ms,
                context_identity=opts.expected_identity,
            )
        )

    container.clear()
    with container:
        render_ready(payload)
    return AsyncSectionStatus.READY


class LazyTabController:
    """Tracks deferred tab loaders so inactive tabs never execute queries until activated."""

    def __init__(self) -> None:
        self._loaders: dict[str, Callable[[], None]] = {}
        self._loaded_identities: dict[str, ContextIdentity | None] = {}

    def register(self, tab_id: str, loader: Callable[[], None]) -> None:
        """Register a deferred loader callback for ``tab_id``."""
        self._loaders[tab_id] = loader

    def is_loaded(self, tab_id: str, identity: ContextIdentity | None = None) -> bool:
        """Return True if ``tab_id`` has already loaded for ``identity``."""
        if tab_id not in self._loaded_identities:
            return False
        if identity is None:
            return True
        return self._loaded_identities[tab_id] == identity

    def activate(self, tab_id: str, identity: ContextIdentity | None = None) -> bool:
        """Load ``tab_id`` on demand if not yet loaded for ``identity``."""
        if tab_id not in self._loaders:
            return False
        if self.is_loaded(tab_id, identity=identity):
            return False
        self._loaders[tab_id]()
        self._loaded_identities[tab_id] = identity
        return True

    def invalidate(self, tab_id: str | None = None) -> None:
        """Invalidate loaded state for ``tab_id``, or for all registered tabs."""
        if tab_id is None:
            self._loaded_identities.clear()
        else:
            self._loaded_identities.pop(tab_id, None)

    def loaded_tabs(self) -> tuple[str, ...]:
        """Return tuple of currently loaded tab identifiers."""
        return tuple(self._loaded_identities.keys())


class SectionRunner(Protocol):
    """Structural protocol for progressive section tasks."""

    @property
    def section_id(self) -> str:
        """Unique section identifier."""
        ...

    def execute(self) -> Awaitable[AsyncSectionStatus]:
        """Run the section load and return its completion status."""
        ...


@dataclass(frozen=True)
class SectionTask[T_co]:
    """Declarative section load task for progressive multi-section page rendering."""

    section_id: str
    container: ui.column
    loader: Callable[[], T_co]
    render_ready: Callable[[T_co], None]
    is_primary: bool = False
    options: SectionLoadOptions | None = None

    def execute(self) -> Awaitable[AsyncSectionStatus]:
        """Execute this section task via ``run_async_section``."""
        return run_async_section(
            self.container,
            self.loader,
            self.render_ready,
            options=self.options,
        )


async def run_progressive_sections(
    tasks: Sequence[SectionRunner],
) -> dict[str, AsyncSectionStatus]:
    """Execute primary and secondary section tasks with per-section error isolation."""
    if not tasks:
        return {}
    statuses = await asyncio.gather(*(task.execute() for task in tasks))
    return {task.section_id: status for task, status in zip(tasks, statuses, strict=True)}


__all__ = [
    "AsyncSectionStatus",
    "LazyTabController",
    "LoadingPhase",
    "SectionLoadOptions",
    "SectionTask",
    "run_async_section",
    "run_progressive_sections",
]
