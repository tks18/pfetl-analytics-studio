"""Reusable workspace headers, section headers, methodology disclosure, and provenance strips.

Owns
----
- `SectionMeta` section metadata descriptor.
- `render_workspace_header()`, `render_section_header()`, `render_methodology_disclosure()`,
  `render_provenance_strip()`, and `render_provenance_bar()`.
- Re-exported `BadgeTone`, `kpi_card`, and `status_badge` primitives.

Does not own
------------
- Financial KPI computations or SQL queries.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from nicegui import ui

from pfetl_analytics_studio.presentation.components.models import (
    MethodologyInfo,
    ProvenanceSummary,
)
from pfetl_analytics_studio.ui.cards import BadgeTone, kpi_card, status_badge
from pfetl_analytics_studio.ui.theme import StudioColor


@dataclass(frozen=True, slots=True)
class SectionMeta:
    """Standard metadata describing a logical analytical page section."""

    section_id: str
    title: str
    subtitle: str | None = None
    source_label: str | None = None
    methodology_note: str | None = None


def render_workspace_header(
    title: str,
    *,
    subtitle: str | None = None,
    badge_label: str | None = None,
    badge_tone: BadgeTone = BadgeTone.INFO,
    actions: Callable[[], None] | None = None,
) -> ui.row:
    """Render a consistent top-level workspace title row with optional badge and actions."""
    row = ui.row().classes("w-full items-start justify-between gap-4 flex-wrap mb-4")
    with row:
        with ui.column().classes("gap-1"):
            with ui.row().classes("items-center gap-2"):
                ui.label(title).classes("text-2xl font-bold").style(f"color: {StudioColor.TEXT}")
                if badge_label:
                    status_badge(badge_label, tone=badge_tone)
            if subtitle:
                ui.label(subtitle).classes("text-sm").style(f"color: {StudioColor.MUTED}")
        if actions is not None:
            with ui.row().classes("items-center gap-2"):
                actions()
    return row


def render_section_header(
    meta: SectionMeta,
    *,
    actions: Callable[[], None] | None = None,
) -> ui.row:
    """Render standardized section header with optional source badge and tooltip."""
    row = ui.row().classes("w-full items-center justify-between gap-2 flex-wrap mt-2 mb-2")
    with row:
        with ui.column().classes("gap-0"):
            with ui.row().classes("items-center gap-2"):
                ui.label(meta.title).classes("text-base font-semibold").style(
                    f"color: {StudioColor.TEXT}"
                )
                if meta.methodology_note:
                    with ui.icon("help_outline", size="16px").style(
                        f"color: {StudioColor.MUTED}; cursor: help"
                    ):
                        ui.tooltip(meta.methodology_note).classes("studio-tooltip").props(
                            "delay=200"
                        )
            if meta.subtitle:
                ui.label(meta.subtitle).classes("text-xs").style(f"color: {StudioColor.MUTED}")
        with ui.row().classes("items-center gap-2"):
            if meta.source_label:
                status_badge(meta.source_label, tone=BadgeTone.NEUTRAL)
            if actions is not None:
                actions()
    return row


def render_methodology_disclosure(info: MethodologyInfo) -> ui.expansion:
    """Render progressive methodology disclosure keeping primary view uncluttered."""
    exp = ui.expansion("Methodology & Sources", icon="info_outline").classes(
        "w-full text-xs rounded-xl"
    )
    with exp:
        with ui.column().classes("gap-1.5 py-1"):
            ui.label(info.definition).classes("text-xs").style(f"color: {StudioColor.TEXT}")
            if info.source_tables:
                ui.label(f"Sources: {', '.join(info.source_tables)}").classes(
                    "text-xs font-mono"
                ).style(f"color: {StudioColor.MUTED}")
            meta_parts: list[str] = []
            if info.period_label:
                meta_parts.append(f"Period: {info.period_label}")
            if info.comparison_basis:
                meta_parts.append(f"Comparison: {info.comparison_basis}")
            if meta_parts:
                ui.label(" · ".join(meta_parts)).classes("text-xs").style(
                    f"color: {StudioColor.DIM}"
                )
            if info.completeness_caveat:
                ui.label(f"Caveat: {info.completeness_caveat}").classes("text-xs").style(
                    f"color: {StudioColor.WARNING}"
                )
            if info.is_indicative:
                status_badge("Indicative Estimate", tone=BadgeTone.WARNING)
    return exp


def render_provenance_strip(
    *,
    period_label: str,
    as_of_label: str | None = None,
    run_id: str | None = None,
    compatibility_status: str | None = None,
) -> ui.row:
    """Render compact provenance metadata strip across workspace headers."""
    row = (
        ui.row()
        .classes("w-full items-center justify-between px-4 py-2.5 rounded-xl mb-4 flex-wrap gap-2")
        .style(
            f"background-color: {StudioColor.SURFACE_ALT}; border: 1px solid {StudioColor.BORDER};"
        )
    )
    with row:
        with ui.row().classes("items-center gap-3 flex-wrap"):
            ui.icon("insights", size="sm").style(f"color: {StudioColor.ACC_HOV}")
            ui.label(period_label).classes("text-sm font-medium").style(
                f"color: {StudioColor.TEXT}"
            )
            if as_of_label:
                status_badge(as_of_label, tone=BadgeTone.INFO)
        with ui.row().classes("items-center gap-2"):
            if run_id:
                status_badge(f"Run {run_id}", tone=BadgeTone.NEUTRAL)
            if compatibility_status:
                tone = (
                    BadgeTone.SUCCESS if compatibility_status == "COMPATIBLE" else BadgeTone.WARNING
                )
                status_badge(compatibility_status, tone=tone)
    return row


def render_provenance_bar(summary: ProvenanceSummary) -> ui.row:
    """Render standardized compact provenance bar from a typed ``ProvenanceSummary``."""
    row = render_provenance_strip(
        period_label=summary.period_label or "Active Session",
        as_of_label=summary.as_of_label,
        run_id=summary.run_id,
        compatibility_status=summary.compatibility_status,
    )
    with row:
        with ui.row().classes("items-center gap-2"):
            if summary.core_version:
                status_badge(f"Core {summary.core_version}", tone=BadgeTone.NEUTRAL)
            if summary.drift_status and summary.drift_status != "MATCH":
                status_badge(f"Drift: {summary.drift_status}", tone=BadgeTone.WARNING)
    return row


__all__ = [
    "BadgeTone",
    "SectionMeta",
    "kpi_card",
    "render_methodology_disclosure",
    "render_provenance_bar",
    "render_provenance_strip",
    "render_section_header",
    "render_workspace_header",
    "status_badge",
]
