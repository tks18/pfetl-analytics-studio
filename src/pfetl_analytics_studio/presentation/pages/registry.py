"""Default workspace page registry binding the nine stable routes."""

from __future__ import annotations

from pfetl_analytics_studio.application import AppContext, AppSessionManager, PageRegistry


def create_default_page_registry() -> PageRegistry:
    """Build a ``PageRegistry`` binding all nine stable workspace routes uniformly."""
    from pfetl_analytics_studio.pages.explorer import render_explorer_page
    from pfetl_analytics_studio.pages.fire import render_fire_page
    from pfetl_analytics_studio.pages.household import render_household_page
    from pfetl_analytics_studio.pages.investments import render_investments_page
    from pfetl_analytics_studio.pages.operations import render_operations_page
    from pfetl_analytics_studio.pages.reports import render_reports_page
    from pfetl_analytics_studio.pages.tax import render_tax_page
    from pfetl_analytics_studio.pages.wealth import render_wealth_page
    from pfetl_analytics_studio.presentation.pages.overview import render_overview_page

    def _overview(ctx: AppContext, session: AppSessionManager) -> None:
        render_overview_page(ctx, cache=session.cache)

    def _household(ctx: AppContext, session: AppSessionManager) -> None:
        render_household_page(
            ctx,
            cache=session.cache,
            initial_tab=ctx.active_tabs.get("household", "income"),
            on_tab_change=lambda tab_id: session.set_active_tab("household", tab_id),
        )

    def _wealth(ctx: AppContext, session: AppSessionManager) -> None:
        render_wealth_page(ctx, cache=session.cache)

    def _investments(ctx: AppContext, session: AppSessionManager) -> None:
        render_investments_page(
            ctx,
            cache=session.cache,
            initial_tab=ctx.active_tabs.get("investments", "overview"),
            on_tab_change=lambda tab_id: session.set_active_tab("investments", tab_id),
        )

    def _tax(ctx: AppContext, session: AppSessionManager) -> None:
        render_tax_page(
            ctx,
            cache=session.cache,
            initial_tab=ctx.active_tabs.get("tax", "overview"),
            on_tab_change=lambda tab_id: session.set_active_tab("tax", tab_id),
        )

    def _fire(ctx: AppContext, session: AppSessionManager) -> None:
        render_fire_page(
            ctx,
            cache=session.cache,
            initial_tab=ctx.active_tabs.get("fire", "trajectory"),
            on_tab_change=lambda tab_id: session.set_active_tab("fire", tab_id),
        )

    def _operations(ctx: AppContext, session: AppSessionManager) -> None:
        render_operations_page(
            ctx,
            cache=session.cache,
            initial_tab=ctx.active_tabs.get("operations", "runs"),
            on_tab_change=lambda tab_id: session.set_active_tab("operations", tab_id),
        )

    def _explorer(ctx: AppContext, _session: AppSessionManager) -> None:
        render_explorer_page(ctx)

    def _reports(ctx: AppContext, _session: AppSessionManager) -> None:
        render_reports_page(ctx)

    registry = PageRegistry()
    registry.register("overview", _overview)
    registry.register("household", _household)
    registry.register("wealth", _wealth)
    registry.register("investments", _investments)
    registry.register("tax", _tax)
    registry.register("fire", _fire)
    registry.register("operations", _operations)
    registry.register("explorer", _explorer)
    registry.register("reports", _reports)
    return registry


__all__ = ["create_default_page_registry"]
