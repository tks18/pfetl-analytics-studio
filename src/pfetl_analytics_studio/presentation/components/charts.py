"""Reusable chart panel and responsive chart grid components.

Owns
----
- `chart_panel` and `render_figure_spec()` compatibility helpers.
- `render_chart_panel()` consuming typed `ChartPanelModel` with loading/empty/error states,
  progressive methodology disclosure, and supported visual action buttons.
- `render_chart_grid()` semantic responsive layout wrapper.

Does not own
------------
- Plotly trace building (`visualization/`) or DuckDB queries (`analytics/`).
"""

from __future__ import annotations

from nicegui import ui

from pfetl_analytics_studio.contracts import SyncVoidHandler
from pfetl_analytics_studio.presentation.components.headers import (
    BadgeTone,
    render_methodology_disclosure,
    status_badge,
)
from pfetl_analytics_studio.presentation.components.models import (
    ChartGridLayout,
    ChartHeightRole,
    ChartPanelModel,
    VisualActionKind,
)
from pfetl_analytics_studio.presentation.components.states import (
    EmptyStateReason,
    PageStateKind,
    render_state_view,
)
from pfetl_analytics_studio.ui.charts import chart_panel
from pfetl_analytics_studio.ui.theme import StudioColor
from pfetl_analytics_studio.visualization import FigureSpec, PlotlyFigure, compile_figure_spec

_HEIGHT_CLASSES: dict[ChartHeightRole, str] = {
    ChartHeightRole.COMPACT: "min-h-[240px]",
    ChartHeightRole.STANDARD: "min-h-[340px]",
    ChartHeightRole.HERO: "min-h-[420px]",
}

_GRID_CLASSES: dict[ChartGridLayout, str] = {
    ChartGridLayout.HERO_SINGLE: "w-full grid grid-cols-1 gap-4",
    ChartGridLayout.PAIRED_TWO: "studio-chart-grid",
    ChartGridLayout.DIAGNOSTICS_THREE: "w-full grid grid-cols-1 md:grid-cols-3 gap-4",
    ChartGridLayout.SPLIT_TWO_ONE: "w-full grid grid-cols-1 lg:grid-cols-3 gap-4",
}


def render_chart_grid(layout: ChartGridLayout = ChartGridLayout.PAIRED_TWO) -> ui.element:
    """Create a semantic responsive chart grid container."""
    return ui.element("div").classes(_GRID_CLASSES[layout])


def render_figure_spec(
    spec: FigureSpec,
    *,
    source_caption: str = "",
    drill_route: str | None = None,
) -> ui.card:
    """Render a typed ``FigureSpec`` inside a presentation chart panel."""
    caption = source_caption or ", ".join(str(s) for s in spec.source_surfaces)
    route = drill_route or spec.interaction.route_target
    empty_msg = (
        spec.empty_state.message
        if spec.empty_state is not None
        else "No observations available inside this horizon."
    )
    payload = compile_figure_spec(spec).to_plotly_dict() if not spec.is_empty else None
    return chart_panel(
        spec.title or str(spec.visual_id),
        spec.subtitle,
        payload,
        source_caption=caption,
        explanation=spec.tooltip.methodology_note,
        drill_route=route,
        empty_message=empty_msg,
    )


def _render_supported_actions(
    model: ChartPanelModel,
    *,
    on_drill: SyncVoidHandler | None,
    on_expand: SyncVoidHandler | None,
    on_export: SyncVoidHandler | None,
) -> None:
    """Render action buttons only when supported by both model and callbacks."""
    for action in model.actions:
        if action == VisualActionKind.EXPAND and on_expand is not None:
            ui.button(icon="open_in_full", on_click=on_expand).props(
                "flat dense round size=sm aria-label='Expand chart'"
            )
        elif action == VisualActionKind.EXPORT_IMAGE and on_export is not None:
            ui.button(icon="download", on_click=on_export).props(
                "flat dense round size=sm aria-label='Export image'"
            )
        elif action == VisualActionKind.DRILL:
            if on_drill is not None:
                ui.button(icon="arrow_forward", on_click=on_drill).props(
                    "flat dense round size=sm aria-label='Drill down'"
                )
            elif model.drill_route:
                route = model.drill_route

                def _go(target: str = route) -> None:
                    ui.navigate.to(target)

                ui.button(
                    icon="arrow_forward",
                    on_click=_go,
                ).props("flat dense round size=sm aria-label='Open drill route'")


def render_chart_panel(
    model: ChartPanelModel,
    *,
    on_drill: SyncVoidHandler | None = None,
    on_expand: SyncVoidHandler | None = None,
    on_export: SyncVoidHandler | None = None,
) -> ui.card:
    """Render a standardized chart panel from a typed ``ChartPanelModel``."""
    height_cls = _HEIGHT_CLASSES[model.height_role]
    card = ui.card().classes(f"studio-card w-full p-5 rounded-2xl gap-3 {height_cls}")
    with card:
        with ui.row().classes("w-full items-start justify-between gap-2 no-wrap"):
            with ui.column().classes("gap-0 flex-1"):
                ui.label(model.title).classes("text-base font-semibold").style(
                    f"color: {StudioColor.TEXT}"
                )
                if model.subtitle:
                    ui.label(model.subtitle).classes("text-xs").style(f"color: {StudioColor.MUTED}")
            with ui.row().classes("items-center gap-1"):
                _render_supported_actions(
                    model,
                    on_drill=on_drill,
                    on_expand=on_expand,
                    on_export=on_export,
                )

        if model.state == PageStateKind.LOADING:
            render_state_view(PageStateKind.LOADING, title=f"Loading {model.title}...")
        elif model.state is not None:
            render_state_view(
                model.state,
                title=model.title,
                message=model.empty_message,
                reason=EmptyStateReason.NO_MATCHING_DATA,
            )
        elif model.figure is None or model.figure.is_empty:
            render_state_view(
                PageStateKind.EMPTY,
                title=model.title,
                message=model.empty_message,
                reason=EmptyStateReason.EMPTY_PERIOD,
            )
        else:
            compiled: PlotlyFigure = (
                compile_figure_spec(model.figure)
                if isinstance(model.figure, FigureSpec)
                else model.figure
            )
            ui.plotly(compiled.to_plotly_dict()).classes("w-full")

        if model.source_surfaces:
            with ui.row().classes("w-full items-center justify-between gap-2 flex-wrap"):
                status_badge(
                    f"Source: {', '.join(model.source_surfaces)}",
                    tone=BadgeTone.NEUTRAL,
                )
        if model.methodology is not None and VisualActionKind.METHODOLOGY in model.actions:
            render_methodology_disclosure(model.methodology)
    return card


__all__ = [
    "chart_panel",
    "render_chart_grid",
    "render_chart_panel",
    "render_figure_spec",
]
