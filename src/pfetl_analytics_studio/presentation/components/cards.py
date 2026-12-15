"""Standardized KPI cards, comparison KPI cards, KPI strips, and insight strips.

Owns
----
- `render_kpi_card()`, `render_comparison_kpi_card()`, `render_kpi_strip()`,
  and `render_insight_strip()`.
- Re-exported `BadgeTone`, `kpi_card`, and `status_badge`.

Does not own
------------
- Financial KPI computations or SQL queries (`analytics/`).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from nicegui import ui

from pfetl_analytics_studio.contracts import SyncVoidHandler
from pfetl_analytics_studio.presentation.components.models import (
    ComponentDensity,
    InsightItem,
    KpiViewModel,
)
from pfetl_analytics_studio.ui.cards import BadgeTone, kpi_card, status_badge
from pfetl_analytics_studio.ui.theme import StudioColor


def _comparison_delta_display(model: KpiViewModel) -> tuple[str | None, BadgeTone]:
    """Build accessible comparison delta label with non-color directional marker."""
    comp = model.comparison
    if comp is None:
        return None, BadgeTone.NEUTRAL
    if comp.unavailable_reason:
        return comp.unavailable_reason, BadgeTone.NEUTRAL
    parts = [p for p in (comp.delta_absolute_display, comp.delta_percent_display) if p]
    if not parts:
        return None, BadgeTone.NEUTRAL
    prefix = ""
    if comp.is_favorable is True:
        prefix = "▲ "
    elif comp.is_favorable is False:
        prefix = "▼ "
    text = f"{prefix}{' / '.join(parts)}"
    if comp.comparison_label:
        text = f"{text} {comp.comparison_label}"
    tone = (
        BadgeTone.SUCCESS
        if comp.is_favorable is True
        else (BadgeTone.WARNING if comp.is_favorable is False else BadgeTone.NEUTRAL)
    )
    return text, tone


def _methodology_tooltip(model: KpiViewModel) -> str | None:
    """Format concise methodology tooltip fallback from ``MethodologyInfo``."""
    info = model.methodology
    if info is None:
        return None
    lines = [info.definition]
    if info.source_tables:
        lines.append(f"Source: {', '.join(info.source_tables)}")
    if info.period_label:
        lines.append(f"Period: {info.period_label}")
    if info.completeness_caveat:
        lines.append(f"Note: {info.completeness_caveat}")
    if info.is_indicative:
        lines.append("Indicative / estimated figure.")
    return "\n".join(lines)


def render_kpi_card(
    model: KpiViewModel,
    *,
    on_drill: SyncVoidHandler | None = None,
) -> ui.card:
    """Render a standardized KPI card from a typed ``KpiViewModel``."""
    delta_text, delta_tone = _comparison_delta_display(model)
    drill_target = model.drill_route if on_drill is None else None
    card = kpi_card(
        title=model.label,
        value=model.formatted_value if model.available else "Unavailable",
        subtitle=model.subtitle or None,
        delta=delta_text,
        delta_tone=delta_tone,
        tooltip=_methodology_tooltip(model),
        drill_route=drill_target,
        icon=model.icon,
        available=model.available,
        compact=model.density == ComponentDensity.COMPACT,
        status_pill=model.status_label,
        status_pill_tone=model.status_tone,
        progress_fraction=model.progress_fraction,
        breakups=model.breakups,
    )
    if on_drill is not None and model.available:
        card.on("click", on_drill)
        card.classes("cursor-pointer")
    return card


def render_comparison_kpi_card(
    model: KpiViewModel,
    *,
    on_drill: SyncVoidHandler | None = None,
) -> ui.card:
    """Render a dedicated comparison KPI card showing current, reference, and deltas."""
    comp = model.comparison
    card = ui.card().classes("studio-card w-full p-4 rounded-2xl gap-2")
    with card:
        with ui.row().classes("w-full items-center justify-between gap-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon(model.icon, size="18px").style(f"color: {StudioColor.ACC_HOV}")
                ui.label(model.label).classes(
                    "text-xs font-semibold uppercase tracking-wider"
                ).style(f"color: {StudioColor.MUTED}")
            if model.status_label:
                status_badge(model.status_label, tone=model.status_tone)

        ui.label(model.formatted_value if model.available else "Unavailable").classes(
            "text-2xl font-bold tabular-nums"
        ).style(f"color: {StudioColor.TEXT if model.available else StudioColor.DIM}")

        if comp is not None:
            delta_text, delta_tone = _comparison_delta_display(model)
            with ui.row().classes("w-full items-center justify-between gap-2 flex-wrap"):
                if comp.reference_display:
                    ui.label(f"Ref: {comp.reference_display}").classes(
                        "text-xs tabular-nums"
                    ).style(f"color: {StudioColor.MUTED}")
                if delta_text:
                    status_badge(delta_text, tone=delta_tone)
        if model.subtitle:
            ui.label(model.subtitle).classes("text-xs").style(f"color: {StudioColor.DIM}")
    if on_drill is not None and model.available:
        card.on("click", on_drill)
        card.classes("cursor-pointer")
    return card


def _make_drill_cb(fn: Callable[[str], None], target: str) -> SyncVoidHandler:
    """Bind a typed drill callback to its route target."""

    def _cb() -> None:
        fn(target)

    return _cb


def render_kpi_strip(
    models: Sequence[KpiViewModel],
    *,
    on_drill: Callable[[str], None] | None = None,
) -> ui.element:
    """Render a responsive KPI strip from typed ``KpiViewModel`` entries."""
    grid = ui.element("div").classes("studio-kpi-grid")
    with grid:
        for item in models:
            callback: SyncVoidHandler | None = None
            if on_drill is not None and item.drill_route:
                callback = _make_drill_cb(on_drill, item.drill_route)
            render_kpi_card(item, on_drill=callback)
    return grid


def render_insight_strip(items: Sequence[InsightItem]) -> ui.column:
    """Render typed alert/diagnostic/completeness items without raw HTML injection."""
    container = ui.column().classes("w-full gap-2")
    with container:
        for item in items:
            row = (
                ui.row()
                .classes(
                    "w-full items-center justify-between px-4 py-2.5 rounded-xl gap-3 flex-wrap"
                )
                .style(
                    f"background-color: {StudioColor.SURFACE_ALT}; "
                    f"border: 1px solid {StudioColor.BORDER};"
                )
            )
            with row:
                with ui.row().classes("items-center gap-3 flex-1"):
                    status_badge(item.severity.value.upper(), tone=item.severity)
                    with ui.column().classes("gap-0"):
                        ui.label(item.headline).classes("text-sm font-semibold").style(
                            f"color: {StudioColor.TEXT}"
                        )
                        ui.label(item.explanation).classes("text-xs").style(
                            f"color: {StudioColor.MUTED}"
                        )
                with ui.row().classes("items-center gap-2"):
                    if item.source_ref:
                        status_badge(item.source_ref, tone=BadgeTone.NEUTRAL)
                    if item.action_label and item.action_route:
                        target_route = item.action_route
                        ui.button(
                            item.action_label,
                            on_click=_make_drill_cb(ui.navigate.to, target_route),
                        ).props("outline dense size=sm no-caps color=primary")
    return container


__all__ = [
    "BadgeTone",
    "kpi_card",
    "render_comparison_kpi_card",
    "render_insight_strip",
    "render_kpi_card",
    "render_kpi_strip",
    "status_badge",
]
