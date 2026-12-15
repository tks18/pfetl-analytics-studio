"""Standardized drill, evidence, and methodology dialog shell.

Owns
----
- `render_detail_dialog()` creating consistent dark-themed modal shells with header & close action.

Does not own
------------
- Domain-specific lot/transaction SQL queries (`analytics/`).
"""

from __future__ import annotations

from collections.abc import Callable

from nicegui import ui

from pfetl_analytics_studio.contracts import SyncVoidHandler
from pfetl_analytics_studio.ui.theme import StudioColor


def render_detail_dialog(
    title: str,
    *,
    subtitle: str | None = None,
    build_body: Callable[[ui.column], None] | None = None,
    on_close: SyncVoidHandler | None = None,
) -> ui.dialog:
    """Construct a standardized modal dialog shell for drill/evidence inspection."""
    dialog = ui.dialog()
    with dialog, ui.card().classes("studio-card w-full max-w-3xl p-5 rounded-2xl gap-3"):
        with ui.row().classes("w-full items-start justify-between gap-2"):
            with ui.column().classes("gap-0"):
                ui.label(title).classes("text-lg font-bold").style(f"color: {StudioColor.TEXT}")
                if subtitle:
                    ui.label(subtitle).classes("text-xs").style(f"color: {StudioColor.MUTED}")

            def _handle_close() -> None:
                dialog.close()
                if on_close is not None:
                    on_close()

            ui.button(icon="close", on_click=_handle_close).props("flat round dense")

        body_col = ui.column().classes("w-full gap-3")
        if build_body is not None:
            build_body(body_col)
    return dialog


__all__ = ["render_detail_dialog"]
