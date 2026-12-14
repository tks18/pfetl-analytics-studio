"""Presentation shell diagnostics dialog and status tone helpers."""

from __future__ import annotations

from nicegui import ui

from pfetl_analytics_studio.application import AppContext, AppSessionManager, ProfileDriftStatus
from pfetl_analytics_studio.data import CompatibilityStatus, SurfaceLayer
from pfetl_analytics_studio.presentation.shell.profile_picker import render_recent_profiles_card
from pfetl_analytics_studio.ui import BadgeTone, StudioColor


def drift_tone(status: ProfileDriftStatus) -> BadgeTone:
    """Map profile drift classification to semantic badge tone."""
    if status == ProfileDriftStatus.MATCH:
        return BadgeTone.SUCCESS
    return BadgeTone.WARNING


def compat_tone(status: CompatibilityStatus) -> BadgeTone:
    """Map compatibility classification to semantic badge tone."""
    return {
        CompatibilityStatus.COMPATIBLE: BadgeTone.SUCCESS,
        CompatibilityStatus.DEGRADED: BadgeTone.WARNING,
        CompatibilityStatus.INCOMPATIBLE: BadgeTone.ERROR,
    }[status]


def open_profile_diagnostics_dialog(session: AppSessionManager, ctx: AppContext) -> None:
    """Open modal showing active profile file paths, 82-surface counts, and recent switcher."""
    if ctx.profile is None:
        return
    dialog = ui.dialog()
    with dialog, ui.card().classes("studio-card w-[760px] max-w-full p-6 rounded-xl gap-4"):
        with ui.row().classes("w-full items-center justify-between"):
            with ui.row().classes("items-center gap-2.5"):
                ui.icon("verified_user", size="sm").style(f"color: {StudioColor.ACCENT}")
                ui.label("Profile Paths & Upstream Surface Coverage").classes(
                    "text-lg font-semibold"
                )
            ui.button(icon="close", on_click=dialog.close).props("flat round dense color=white")

        with ui.grid(columns=2).classes("w-full gap-3 text-xs"):
            for title, val in (
                ("Settings TOML", str(ctx.profile.settings_path)),
                ("FinancialRules TOML", str(ctx.profile.rules_path)),
                ("DuckDB Warehouse", str(ctx.profile.duckdb_path)),
                ("Control Plane SQLite", str(ctx.profile.control_plane_path)),
            ):
                with ui.column().classes("gap-0"):
                    ui.label(title).style(f"color: {StudioColor.MUTED}")
                    ui.label(val).classes("font-mono break-all")

        if ctx.compatibility is not None:
            with ui.grid(columns=5).classes("w-full gap-2 text-center"):
                for label, layer, target in (
                    ("Bronze", SurfaceLayer.BRONZE, 20),
                    ("Silver", SurfaceLayer.SILVER, 24),
                    ("Gold", SurfaceLayer.GOLD, 22),
                    ("Meta", SurfaceLayer.META, 6),
                    ("Control Plane", SurfaceLayer.CONTROL_PLANE, 10),
                ):
                    found = ctx.compatibility.layer_counts.get(layer, 0)
                    with (
                        ui.column()
                        .classes("items-center p-2 rounded-lg border")
                        .style(
                            f"background-color: {StudioColor.SIDEBAR}; "
                            "border-color: rgba(148, 163, 184, 0.16);"
                        )
                    ):
                        ui.label(label).classes("text-xs").style(f"color: {StudioColor.MUTED}")
                        ui.label(f"{found}/{target}").classes("text-sm font-bold tabular-nums")

        render_recent_profiles_card(session)
    dialog.open()


__all__ = [
    "compat_tone",
    "drift_tone",
    "open_profile_diagnostics_dialog",
]
