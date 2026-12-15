"""Framework-independent application orchestration package for PFETL Analytics Studio.

Owns
----
- ``PFETLProfile``, ``AppContext``, ``AppSessionManager``, ``NavRoute``, ``NAV_ROUTES``,
  and ``ROUTES_BY_ID`` contracts.
- Profile/recent-profile application commands and ``PageRegistry`` routing contracts.
- Explicit dependency container wiring via ``ApplicationContainer``.

Does not own
------------
- NiceGUI widgets, dialogs, or CSS/theme styling (owned by ``presentation``).
- Direct server, CLI, or tray lifecycle management (owned by ``runtime``).
"""

from __future__ import annotations

from pfetl_analytics_studio.application.bootstrap import (
    ApplicationContainer,
    build_application_container,
)
from pfetl_analytics_studio.application.commands import (
    delete_recent_profile,
    load_recent_profiles,
    open_and_persist_profile,
    rename_recent_profile,
    strip_quotes,
    toggle_profile_pin,
)
from pfetl_analytics_studio.application.context import (
    AppContext,
    RunOption,
    RunSelectionMode,
)
from pfetl_analytics_studio.application.navigation import (
    NAV_ROUTES,
    ROUTE_FILTER_SCOPE,
    ROUTES_BY_ID,
    NavRoute,
    RouteFilterScope,
)
from pfetl_analytics_studio.application.orchestration import (
    ContextIdentity,
    LoadOutcome,
    LoadStatus,
    PerformanceRecorder,
    PerformanceSummary,
    QueryBudgetReport,
    QueryBudgetSpec,
    QueryBudgetViolation,
    QueryCoordinator,
    QueryTimingRecord,
)
from pfetl_analytics_studio.application.profile import (
    PFETLProfile,
    ProfileDriftStatus,
    ProfileLoadError,
    ProfileLoadErrorCode,
    ProfileLoadResult,
)
from pfetl_analytics_studio.application.routing import PageRegistry, PageRenderer
from pfetl_analytics_studio.application.session import AppSessionManager

__all__ = [
    "NAV_ROUTES",
    "ROUTES_BY_ID",
    "ROUTE_FILTER_SCOPE",
    "AppContext",
    "AppSessionManager",
    "ApplicationContainer",
    "ContextIdentity",
    "LoadOutcome",
    "LoadStatus",
    "NavRoute",
    "PFETLProfile",
    "PageRegistry",
    "PageRenderer",
    "PerformanceRecorder",
    "PerformanceSummary",
    "ProfileDriftStatus",
    "ProfileLoadError",
    "ProfileLoadErrorCode",
    "ProfileLoadResult",
    "QueryBudgetReport",
    "QueryBudgetSpec",
    "QueryBudgetViolation",
    "QueryCoordinator",
    "QueryTimingRecord",
    "RouteFilterScope",
    "RunOption",
    "RunSelectionMode",
    "build_application_container",
    "delete_recent_profile",
    "load_recent_profiles",
    "open_and_persist_profile",
    "rename_recent_profile",
    "strip_quotes",
    "toggle_profile_pin",
]
