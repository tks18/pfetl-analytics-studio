"""Single-row top shell header with profile switcher, run selector, and health pills."""

from __future__ import annotations

from nicegui import ui
from nicegui.events import ValueChangeEventArguments

from pfetl_analytics_studio.application import AppContext, AppSessionManager, RunSelectionMode
from pfetl_analytics_studio.presentation.shell.diagnostics import (
    compat_tone,
    drift_tone,
    open_profile_diagnostics_dialog,
)
from pfetl_analytics_studio.presentation.shell.profile_picker import open_profile_picker_dialog
from pfetl_analytics_studio.ui import BadgeTone, StudioColor, status_badge

_LATEST_SENTINEL = "__latest__"


def render_shell_header(
    session: AppSessionManager,
    ctx: AppContext,
    drawer: ui.left_drawer,
    active_path: str,
    logo_url: str | None = None,
) -> None:
    """Render sleek single-row top bar with profile switcher, run selector, and health pills."""
    with ui.header().classes("items-center justify-between px-4 py-2 gap-3 no-wrap"):
        with ui.row().classes("items-center gap-2.5 min-w-0 no-wrap"):
            initial_icon = "menu" if ctx.sidebar_collapsed else "menu_open"
            toggle_btn = ui.button(icon=initial_icon).props("flat round dense color=white")

            def _toggle_sidebar() -> None:
                collapsed = not session.context.sidebar_collapsed
                session.set_sidebar_collapsed(collapsed)
                if collapsed:
                    drawer.props("mini")
                else:
                    drawer.props(remove="mini")
                toggle_btn.props(f"icon={'menu' if collapsed else 'menu_open'}")

            toggle_btn.on_click(_toggle_sidebar)
            with toggle_btn:
                ui.tooltip("Toggle sidebar rail")
            with ui.link(target="/overview").classes(
                "no-underline text-inherit hover:opacity-90 transition-opacity"
            ):
                with ui.row().classes("items-center gap-2 cursor-pointer no-wrap select-none"):
                    if logo_url:
                        ui.image(logo_url).props("fit=contain no-spinner").classes(
                            "w-6 h-6 rounded shrink-0"
                        )
                    else:
                        ui.icon("analytics", size="sm").style(f"color: {StudioColor.ACCENT}")
                    ui.label("PFETL Analytics Studio").classes(
                        "text-sm font-bold tracking-tight whitespace-nowrap"
                    )

            if ctx.profile is not None:
                ui.button(
                    ctx.profile.label,
                    icon="swap_horiz",
                    on_click=lambda: open_profile_picker_dialog(session, ctx, active_path),
                ).props("outline dense size=sm color=primary no-caps").classes("px-2.5 text-xs")

                def _on_deselect() -> None:
                    session.clear_profile()
                    ui.navigate.to("/overview")

                deselect_btn = ui.button(
                    icon="link_off",
                    on_click=_on_deselect,
                ).props("flat round dense size=sm color=grey-4")
                with deselect_btn:
                    ui.tooltip("Unload / Deselect active profile")
                if ctx.compatibility is not None:
                    cov_text = (
                        f"{ctx.compatibility.total_discovered}/"
                        f"{ctx.compatibility.total_expected} Surfaces"
                    )
                    ui.button(
                        cov_text,
                        icon="verified_user",
                        on_click=lambda: open_profile_diagnostics_dialog(session, ctx),
                    ).props("flat dense size=sm no-caps color=positive").classes("text-xs px-2")
            else:
                status_badge("No Profile", tone=BadgeTone.WARNING, outline=True)
                ui.button(
                    "Open Profile",
                    icon="folder_open",
                    on_click=lambda: open_profile_picker_dialog(session, ctx, active_path),
                ).props("outline dense size=sm color=primary no-caps")

        with ui.row().classes("items-center gap-2 shrink-0 no-wrap"):
            is_ops_route = active_path == "/operations"
            if ctx.profile is not None and ctx.available_runs and is_ops_route:
                run_opts: dict[str, str] = {_LATEST_SENTINEL: "Latest Successful Run"}
                for opt in ctx.available_runs:
                    run_opts[opt.run_id] = opt.label
                current_run_val = (
                    ctx.selected_run_id
                    if ctx.run_mode == RunSelectionMode.HISTORICAL_RUN
                    and ctx.selected_run_id in run_opts
                    else _LATEST_SENTINEL
                )

                def _on_run_change(evt: ValueChangeEventArguments[str]) -> None:
                    chosen = None if evt.value == _LATEST_SENTINEL else str(evt.value)
                    session.select_run(chosen)
                    ui.navigate.to(active_path)

                ui.select(
                    options=run_opts,
                    value=current_run_val,
                    label="Inspect Run (Ops)",
                    on_change=_on_run_change,
                ).props("dense filled dark options-dark").classes("studio-field min-w-[205px]")
            elif ctx.profile is not None and ctx.effective_run_id:
                status_badge(
                    f"Warehouse Run {ctx.effective_run_id[:8]}",
                    tone=BadgeTone.INFO,
                    tooltip="Analytical views are bound to the latest committed warehouse run.",
                )

            header_prov = (
                ctx.provenance if is_ops_route else (ctx.analytical_provenance or ctx.provenance)
            )
            if header_prov and header_prov.application_version:
                status_badge(
                    f"Core {header_prov.application_version}",
                    tone=BadgeTone.NEUTRAL,
                )
            if ctx.drift is not None:
                status_badge(ctx.drift.status.value, tone=drift_tone(ctx.drift.status))
            if ctx.compatibility is not None:
                status_badge(
                    ctx.compatibility.status.value,
                    tone=compat_tone(ctx.compatibility.status),
                )
            if ctx.profile is not None:

                def _on_refresh() -> None:
                    session.refresh()
                    ui.navigate.to(active_path)

                ui.button(icon="refresh", on_click=_on_refresh).props(
                    "flat round dense color=white"
                )


__all__ = ["render_shell_header"]
