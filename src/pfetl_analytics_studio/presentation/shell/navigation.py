"""Left navigation drawer component for the NiceGUI application shell."""

from __future__ import annotations

from nicegui import ui

from pfetl_analytics_studio import __version__
from pfetl_analytics_studio.application import NAV_ROUTES, AppContext
from pfetl_analytics_studio.ui import BadgeTone, StudioColor, status_badge


def render_navigation_drawer(active_route_id: str, ctx: AppContext) -> ui.left_drawer:
    """Render sleek left sidebar with collapsible icon rail and subtle active accent bar."""
    drawer_props = ":width=240 :mini-width=64"
    if ctx.sidebar_collapsed:
        drawer_props += " mini"
    drawer = (
        ui.left_drawer(value=True, bordered=True)
        .props(drawer_props)
        .classes("studio-drawer-inner p-3.5 justify-between")
    )
    with drawer:
        with ui.column().classes("w-full gap-1"):
            ui.label("WORKSPACE").classes(
                "studio-drawer-hide text-xs font-semibold px-3 py-1.5 tracking-wider"
            ).style(f"color: {StudioColor.DIM}")
            for idx, route in enumerate(NAV_ROUTES):
                if idx == 6:
                    ui.element("div").classes("w-full my-2").style(
                        "height: 1px; background-color: rgba(255, 255, 255, 0.08);"
                    )
                    ui.label("OPERATIONS & DATA").classes(
                        "studio-drawer-hide text-xs font-semibold px-3 py-1 tracking-wider"
                    ).style(f"color: {StudioColor.DIM}")

                is_active = route.route_id == active_route_id
                bg = "rgba(59, 130, 246, 0.16)" if is_active else "transparent"
                fg = StudioColor.TEXT if is_active else StudioColor.MUTED
                border_left = (
                    f"3px solid {StudioColor.ACC_HOV}" if is_active else "3px solid transparent"
                )
                with (
                    ui.row()
                    .classes(
                        "studio-nav-item w-full items-center gap-3 px-3 py-2.5 "
                        "rounded-lg cursor-pointer no-wrap"
                    )
                    .style(f"background-color: {bg}; color: {fg}; border-left: {border_left};")
                    .on("click", lambda _, p=route.path: ui.navigate.to(p))
                ):
                    icon_color = StudioColor.ACC_HOV if is_active else StudioColor.DIM
                    ui.icon(route.icon, size="18px").style(f"color: {icon_color}")
                    ui.label(route.label).classes(
                        "studio-drawer-hide text-sm font-semibold whitespace-nowrap"
                        if is_active
                        else "studio-drawer-hide text-sm font-medium whitespace-nowrap"
                    )
                    ui.tooltip(route.label).props(
                        "anchor='center right' self='center left' :delay=200"
                    )

        with (
            ui.column()
            .classes("w-full gap-2 pt-3 border-t")
            .style("border-color: rgba(255, 255, 255, 0.08)")
        ):
            with ui.row().classes("studio-drawer-hide items-center justify-between w-full px-1"):
                status_badge("READ-ONLY", tone=BadgeTone.SUCCESS)
                ui.label(f"v{__version__}").classes("text-xs font-mono").style(
                    f"color: {StudioColor.MUTED}"
                )
            if ctx.profile is not None:
                ui.label(f"ID: {ctx.profile.profile_id}").classes(
                    "studio-drawer-hide text-xs font-mono px-1 truncate"
                ).style(f"color: {StudioColor.DIM}")
            with ui.row().classes("studio-drawer-mini-only w-full justify-center py-1"):
                ui.icon("verified_user", size="18px").style(f"color: {StudioColor.SUCCESS}")
                ui.tooltip(f"READ-ONLY • v{__version__}").props(
                    "anchor='center right' self='center left' :delay=200"
                )

    return drawer


__all__ = ["render_navigation_drawer"]
