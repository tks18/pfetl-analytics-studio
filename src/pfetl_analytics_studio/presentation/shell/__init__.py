"""Presentation shell package composing header, navigation, toolbar, and route mounting.

Owns
----
- Unified NiceGUI shell layout (header, drawer, analytical toolbar, profile picker,
  and diagnostics modal).
- Route mounting via ``create_shell_app`` delegating to ``PageRegistry``.

Does not own
------------
- Application session/context state transitions (owned by ``application``).
- Direct database access or domain queries (owned by ``data`` and ``analytics``).
"""

from __future__ import annotations

from collections.abc import Callable

from nicegui import app, ui

from pfetl_analytics_studio.application import (
    NAV_ROUTES,
    NavRoute,
    PFETLProfile,
    build_application_container,
)
from pfetl_analytics_studio.presentation.pages.registry import create_default_page_registry
from pfetl_analytics_studio.presentation.shell.header import render_shell_header
from pfetl_analytics_studio.presentation.shell.navigation import render_navigation_drawer
from pfetl_analytics_studio.presentation.shell.profile_picker import (
    list_available_picker_roots,
    list_toml_picker_entries,
    open_profile_picker_dialog,
    pick_native_toml_file,
    render_overview_context_cards,
    render_profile_picker_form,
    render_recent_profiles_card,
)
from pfetl_analytics_studio.presentation.shell.toolbar import render_analytical_toolbar
from pfetl_analytics_studio.ui import apply_studio_theme, locked_warehouse_banner


def create_shell_app(profile: PFETLProfile | None = None) -> None:
    """Register all nine application routes and render the unified NiceGUI shell.

    Parameters
    ----------
    profile : PFETLProfile | None, optional
        Active loaded PFETL profile, by default None.

    Notes
    -----
    Registers routes cleanly without opening DuckDB or SQLite during initialization.
    """
    from pfetl_analytics_studio.runtime.resources import resolve_resource_path

    container = build_application_container(
        initial_profile=profile,
        page_registry=create_default_page_registry(),
    )
    session = container.session
    page_registry = container.page_registry

    logo_path = resolve_resource_path("logo.png")
    logo_url = (
        app.add_static_file(local_file=logo_path, url_path="/assets/pfetl-logo.png")
        if logo_path is not None
        else None
    )

    def _render_route(route: NavRoute, active_path: str, show_profile_cards: bool) -> None:
        apply_studio_theme()
        ctx = session.ensure_hydrated()
        if session.check_run_freshness():
            ctx = session.context
        drawer = render_navigation_drawer(route.route_id, ctx)
        render_shell_header(session, ctx, drawer, active_path, logo_url=logo_url)

        with ui.column().classes("w-full max-w-[1440px] mx-auto px-6 py-5 gap-4"):
            if ctx.is_warehouse_locked:
                locked_warehouse_banner()

            render_analytical_toolbar(session, ctx, active_path, route.route_id)

            renderer = page_registry.get(route.route_id)
            renderer(ctx, session)

            if show_profile_cards or ctx.profile is None:
                render_overview_context_cards(session, ctx)

    favicon_path = resolve_resource_path("logo.ico") or logo_path

    @ui.page("/", favicon=favicon_path)
    def index_route() -> None:
        """Render landing Overview route cleanly inside shared shell."""
        _render_route(NAV_ROUTES[0], "/", show_profile_cards=True)

    for route in NAV_ROUTES:

        def _make_handler(
            target_route: NavRoute = route,
        ) -> Callable[[], None]:
            show_cards = target_route.route_id == "overview"

            def _page_handler() -> None:
                _render_route(target_route, target_route.path, show_profile_cards=show_cards)

            return _page_handler

        ui.page(route.path, favicon=favicon_path)(_make_handler(route))


__all__ = [
    "create_shell_app",
    "list_available_picker_roots",
    "list_toml_picker_entries",
    "open_profile_picker_dialog",
    "pick_native_toml_file",
    "render_navigation_drawer",
    "render_overview_context_cards",
    "render_profile_picker_form",
    "render_recent_profiles_card",
]
