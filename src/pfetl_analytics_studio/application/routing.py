"""Typed page renderer registry mapping stable route IDs to handlers."""

from __future__ import annotations

from collections.abc import Callable

from pfetl_analytics_studio.application.context import AppContext
from pfetl_analytics_studio.application.navigation import ROUTES_BY_ID
from pfetl_analytics_studio.application.session import AppSessionManager

type PageRenderer = Callable[[AppContext, AppSessionManager], None]


class PageRegistry:
    """Registry mapping validated application route IDs to presentation renderers."""

    def __init__(self) -> None:
        """Initialize an empty page renderer mapping."""
        self._renderers: dict[str, PageRenderer] = {}

    def register(self, route_id: str, renderer: PageRenderer) -> None:
        """Bind a renderer callback to an approved ``route_id``."""
        if route_id not in ROUTES_BY_ID:
            raise KeyError(f"Unknown route ID: '{route_id}'.")
        self._renderers[route_id] = renderer

    def get(self, route_id: str) -> PageRenderer:
        """Retrieve the registered renderer for ``route_id``."""
        if route_id not in self._renderers:
            raise KeyError(f"No page renderer registered for route '{route_id}'.")
        return self._renderers[route_id]

    def has(self, route_id: str) -> bool:
        """Check whether a renderer is registered for ``route_id``."""
        return route_id in self._renderers

    def registered_route_ids(self) -> tuple[str, ...]:
        """Return all registered route IDs in deterministic navigation order."""
        return tuple(r_id for r_id in ROUTES_BY_ID if r_id in self._renderers)


__all__ = [
    "PageRegistry",
    "PageRenderer",
]
