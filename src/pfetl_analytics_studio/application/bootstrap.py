"""Application dependency wiring and session container factory."""

from __future__ import annotations

from dataclasses import dataclass

from pfetl_analytics_studio.application.profile import PFETLProfile
from pfetl_analytics_studio.application.routing import PageRegistry
from pfetl_analytics_studio.application.session import AppSessionManager
from pfetl_analytics_studio.data import QueryCache


@dataclass(frozen=True)
class ApplicationContainer:
    """Explicit application dependency container wired at shell startup."""

    session: AppSessionManager
    page_registry: PageRegistry


def build_application_container(
    initial_profile: PFETLProfile | None = None,
    *,
    cache: QueryCache | None = None,
    page_registry: PageRegistry | None = None,
) -> ApplicationContainer:
    """Construct an explicit ``ApplicationContainer`` for shell bootstrap."""
    session = AppSessionManager(initial_profile=initial_profile, cache=cache)
    registry = page_registry if page_registry is not None else PageRegistry()
    return ApplicationContainer(session=session, page_registry=registry)


__all__ = [
    "ApplicationContainer",
    "build_application_container",
]
