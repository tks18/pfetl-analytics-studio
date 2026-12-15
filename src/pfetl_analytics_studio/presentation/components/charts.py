"""Reusable chart panel component wrapper for presentation pages.

Owns
----
- `chart_panel` export and `render_figure_spec()` consuming typed `FigureSpec` contracts.

Does not own
------------
- Raw Plotly figure dictionary construction or DuckDB queries.
"""

from __future__ import annotations

from nicegui import ui

from pfetl_analytics_studio.ui.charts import chart_panel
from pfetl_analytics_studio.visualization import FigureSpec, compile_figure_spec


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


__all__ = ["chart_panel", "render_figure_spec"]
