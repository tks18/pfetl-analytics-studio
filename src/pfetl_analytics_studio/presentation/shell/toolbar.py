"""Route-aware global period and filter toolbar for the NiceGUI shell."""

from __future__ import annotations

from nicegui import ui

from pfetl_analytics_studio.application import ROUTE_FILTER_SCOPE, AppContext, AppSessionManager
from pfetl_analytics_studio.semantic import (
    FilterField,
    FilterSet,
    FilterSpec,
    PeriodRequest,
    format_period_label,
)
from pfetl_analytics_studio.ui import (
    BadgeTone,
    StudioColor,
    filter_chips_bar,
    period_selector,
    status_badge,
)


def render_analytical_toolbar(
    session: AppSessionManager,
    ctx: AppContext,
    active_path: str,
    route_id: str = "overview",
) -> None:
    """Render route-aware interactive semantic period controls and global domain filter bar."""
    if ctx.profile is None:
        return

    scope = ROUTE_FILTER_SCOPE.get(route_id)
    uses_period = scope.filters_enabled if scope is not None else True
    allowed_fields = scope.allowed_fields if scope is not None else tuple(FilterField)
    scope_hint = scope.scope_caption if scope is not None else "Global Period & Domain Filters"

    if not uses_period and not allowed_fields:
        with ui.card().classes("studio-toolbar w-full px-4 py-2.5 rounded-2xl"):
            with ui.row().classes("w-full items-center justify-between gap-2"):
                status_badge(scope_hint, tone=BadgeTone.NEUTRAL, outline=True)
                ui.label(
                    "Global financial period & domain filters do not apply to this workspace."
                ).classes("text-xs").style(f"color: {StudioColor.DIM}")
        return

    def _on_period_request(req: PeriodRequest) -> None:
        session.set_period(req)
        ui.navigate.to(active_path)

    def _on_add_filter(spec: FilterSpec) -> None:
        updated = ctx.filters.without_field(spec.field).with_filter(spec)
        session.set_filters(updated)
        ui.navigate.to(active_path)

    def _on_remove_filter(field: FilterField) -> None:
        session.set_filters(ctx.filters.without_field(field))
        ui.navigate.to(active_path)

    def _on_clear_filters() -> None:
        session.set_filters(FilterSet())
        ui.navigate.to(active_path)

    badge_text = format_period_label(ctx.period_context) if ctx.period_context else None
    avail_fys = ctx.period_options.financial_years if ctx.period_options is not None else ()

    with ui.card().classes("studio-toolbar w-full px-4 py-3.5 rounded-2xl gap-3"):
        if uses_period:
            period_selector(
                current_request=ctx.period_request,
                on_request_change=_on_period_request,
                period_options=ctx.period_options,
                period_context=ctx.period_context,
                resolved_badge=badge_text,
            )
        filter_chips_bar(
            ctx.filters,
            on_remove=_on_remove_filter,
            on_clear=_on_clear_filters,
            on_add=_on_add_filter,
            available_fys=avail_fys,
            filter_options=ctx.filter_options,
            allowed_fields=allowed_fields,
            scope_hint=scope_hint,
        )


__all__ = ["render_analytical_toolbar"]
