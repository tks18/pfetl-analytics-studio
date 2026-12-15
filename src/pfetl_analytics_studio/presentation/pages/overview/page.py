"""Overview route-level page composer and async loading orchestration.

Owns
----
- `render_overview_page()`: route header, compatibility/lock/profile guards,
  async snapshot loading hook, and section body dispatch.

Does not own
------------
- Direct DuckDB queries (`analytics.overview`) or raw Plotly trace assembly.
"""

from __future__ import annotations

import asyncio

from nicegui import ui

from pfetl_analytics_studio.analytics import OverviewService, OverviewSnapshot
from pfetl_analytics_studio.context import ROUTES_BY_ID, AppContext
from pfetl_analytics_studio.data import QueryCache
from pfetl_analytics_studio.presentation.components import (
    EmptyStateReason,
    PageStateKind,
    render_state_view,
    run_async_section,
)
from pfetl_analytics_studio.presentation.pages.overview.sections import render_overview_body
from pfetl_analytics_studio.ui import StudioColor


def _render_overview_header() -> None:
    """Render standardized Overview workspace header."""
    route = ROUTES_BY_ID["overview"]
    with ui.row().classes("w-full items-center justify-between flex-wrap gap-2"):
        with ui.row().classes("items-center gap-3"):
            with (
                ui.element("div")
                .classes("w-9 h-9 rounded-lg flex items-center justify-center shrink-0")
                .style(
                    "background-color: rgba(59, 130, 246, 0.16); "
                    "border: 1px solid rgba(96, 165, 250, 0.28);"
                )
            ):
                ui.icon(route.icon, size="20px").style(f"color: {StudioColor.ACC_HOV}")
            with ui.column().classes("gap-0"):
                ui.label(route.label).classes("text-2xl font-bold tracking-tight").style(
                    f"color: {StudioColor.TEXT}"
                )
                ui.label(route.description).classes("text-sm").style(f"color: {StudioColor.MUTED}")


def render_overview_page(context: AppContext, *, cache: QueryCache | None = None) -> None:
    """Render the Overview monthly financial decision cockpit from shared ``AppContext``.

    Parameters
    ----------
    context : AppContext
        Active session context containing profile, run provenance, period, and filters.
    cache : QueryCache | None, optional
        Optional bounded session cache used to accelerate repeated period renders.
    """
    with ui.column().classes("w-full gap-4"):
        _render_overview_header()

        if context.profile is None:
            render_state_view(
                PageStateKind.EMPTY,
                reason=EmptyStateReason.NO_PROFILE,
                title="Select a PFETL Profile to Launch Your Cockpit",
                message=(
                    "Choose a PFETL Settings TOML and FinancialRules TOML below (or open a "
                    "recent profile) to inspect Gold analytics, attribution, and run provenance."
                ),
            )
            return

        if context.is_warehouse_locked:
            render_state_view(
                PageStateKind.EMPTY,
                reason=EmptyStateReason.LOCKED_WAREHOUSE,
                title="Overview Paused While PFETL Lock Is Active",
                message=(
                    "PFETL Core holds `pipeline.lock` on the DuckDB warehouse. Studio defers "
                    "warehouse queries until Core finishes writing cleanly."
                ),
                hint="Control Plane run telemetry and logs remain available under Operations.",
                action_label="Inspect Operations & Runs",
                action_target="/operations",
            )
            return

        if context.is_incompatible and context.compatibility:
            render_state_view(
                PageStateKind.INCOMPATIBLE,
                title="Overview Blocked by Compatibility Check",
                message=(
                    "Required upstream PFETL surfaces or columns did not match expected "
                    "catalog contracts. Operations and profile diagnostics remain accessible."
                ),
                details=list(context.compatibility.diagnostics[:6]),
            )
            return

        def _fetch_sync() -> OverviewSnapshot:
            assert context.profile is not None
            return OverviewService.get_snapshot(
                context.profile,
                context.period_context,
                run_id=context.analytical_run_id,
                provenance=context.analytical_provenance or context.provenance,
                compatibility=context.compatibility,
                catalog_snapshot=context.catalog_snapshot,
                filters=context.filters,
                cache=cache,
            )

        try:
            asyncio.get_running_loop()
            has_loop = True
        except RuntimeError:
            has_loop = False

        if not has_loop:
            render_overview_body(_fetch_sync())
            return

        body_slot = ui.column().classes("w-full gap-4")

        async def _load_async() -> None:
            await run_async_section(
                body_slot,
                _fetch_sync,
                render_overview_body,
                loading_title="Loading Overview cockpit...",
                error_title="Failed to Load Overview Cockpit",
            )

        ui.timer(0.01, _load_async, once=True)


__all__ = ["render_overview_page"]
