"""Centralized Plotly layout defaults, axis semantics, category ordering, and annotations.

Owns
----
- `plotly_config()` for cockpit vs interactive analytical modebars.
- `build_base_layout()` centralizing background, fonts, grids, margins, hovermode, and axes.
- `apply_category_order()` and `null_preserving_series()` determinism helpers.
- `build_semantic_annotation()` for target/benchmark/incomplete markers.

Does not own
------------
- NiceGUI widgets or domain-specific SQL queries.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Literal

from pfetl_analytics_studio.contracts import JsonObject, JsonScalar
from pfetl_analytics_studio.visualization.contracts import AxisSemantics, SemanticColorRole
from pfetl_analytics_studio.visualization.plotly.tokens import (
    PLOT_FONT_FAMILY,
    PlotColor,
    semantic_color,
)

ChartInteractionMode = Literal["cockpit", "analytical"]

_DISALLOWED_MODEBAR_BUTTONS: list[JsonScalar] = [
    "select2d",
    "lasso2d",
    "zoomIn2d",
    "zoomOut2d",
    "autoScale2d",
    "hoverClosestCartesian",
    "hoverCompareCartesian",
    "toggleSpikelines",
    "toImage",
]


def plotly_config(interaction_mode: ChartInteractionMode = "cockpit") -> JsonObject:
    """Return Plotly runtime config for ``cockpit`` or ``analytical`` mode."""
    if interaction_mode == "analytical":
        return {
            "displayModeBar": True,
            "displaylogo": False,
            "modeBarButtonsToRemove": list(_DISALLOWED_MODEBAR_BUTTONS),
            "responsive": True,
        }
    return {"displayModeBar": False, "responsive": True}


def apply_category_order(
    categories: Sequence[str],
    *,
    mode: Literal["explicit", "descending_value", "chronological"] = "explicit",
    values: Sequence[float | None] | None = None,
) -> list[str]:
    """Return deterministic category ordering for categorical Plotly axes."""
    if mode == "chronological":
        return sorted(categories)
    if mode == "descending_value" and values is not None and len(values) == len(categories):
        paired = list(zip(categories, values, strict=True))
        paired.sort(
            key=lambda item: float(item[1]) if item[1] is not None else float("-inf"), reverse=True
        )
        return [cat for cat, _ in paired]
    return list(categories)


def null_preserving_series(values: Sequence[float | None]) -> list[float | None]:
    """Preserve explicit ``None`` gaps in Plotly series without coercing null to zero."""
    return [float(v) if v is not None else None for v in values]


def build_semantic_annotation(
    text: str,
    *,
    role: SemanticColorRole,
    x: JsonScalar,
    y: JsonScalar,
    xref: str = "paper",
    yref: str = "paper",
) -> JsonObject:
    """Construct a standardized Plotly annotation styled via ``SemanticColorRole``."""
    color = semantic_color(role)
    return {
        "text": text,
        "x": x,
        "y": y,
        "xref": xref,
        "yref": yref,
        "showarrow": False,
        "font": {"color": color, "size": 11, "family": PLOT_FONT_FAMILY},
        "bgcolor": PlotColor.HOVER_BG.value,
        "bordercolor": color,
        "borderwidth": 1,
        "borderpad": 4,
    }


def _axis_dict(
    semantics: AxisSemantics | None,
    *,
    showgrid: bool,
    categories: Sequence[str] | None = None,
) -> JsonObject:
    """Build a deterministic axis layout dictionary from optional ``AxisSemantics``."""
    axis: JsonObject = {
        "showgrid": showgrid,
        "gridcolor": PlotColor.GRID.value,
        "zeroline": bool(semantics.include_zero) if semantics is not None else False,
        "zerolinecolor": PlotColor.BORDER.value,
        "tickfont": {"color": PlotColor.MUTED.value, "size": 11, "family": PLOT_FONT_FAMILY},
        "automargin": True,
    }
    if semantics is not None and semantics.title:
        axis["title"] = {
            "text": semantics.title,
            "font": {"color": PlotColor.MUTED.value, "size": 12, "family": PLOT_FONT_FAMILY},
        }
    if categories is not None and len(categories) > 0:
        axis["type"] = "category"
        axis["categoryorder"] = "array"
        axis["categoryarray"] = list(categories)
    return axis


def build_base_layout(
    *,
    title: str = "",
    height: int = 340,
    x_axis: AxisSemantics | None = None,
    y_axis: AxisSemantics | None = None,
    x_categories: Sequence[str] | None = None,
    barmode: str | None = None,
    show_legend: bool = True,
) -> JsonObject:
    """Build centralized dark-terminal Plotly layout defaults."""
    layout: JsonObject = {
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "height": height,
        "margin": {"l": 48, "r": 24, "t": 44 if title else 24, "b": 44},
        "font": {"color": PlotColor.TEXT.value, "size": 12, "family": PLOT_FONT_FAMILY},
        "hovermode": "x unified",
        "hoverlabel": {
            "bgcolor": PlotColor.HOVER_BG.value,
            "bordercolor": PlotColor.HOVER_BORDER.value,
            "font": {"color": PlotColor.TEXT.value, "size": 12, "family": PLOT_FONT_FAMILY},
        },
        "showlegend": show_legend,
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0.0,
            "font": {"color": PlotColor.MUTED.value, "size": 11, "family": PLOT_FONT_FAMILY},
        },
        "xaxis": _axis_dict(x_axis, showgrid=False, categories=x_categories),
        "yaxis": _axis_dict(y_axis, showgrid=True),
    }
    if title:
        layout["title"] = {
            "text": title,
            "font": {"color": PlotColor.TEXT.value, "size": 14, "family": PLOT_FONT_FAMILY},
            "x": 0.0,
            "xanchor": "left",
        }
    if barmode is not None:
        layout["barmode"] = barmode
    return layout


__all__ = [
    "ChartInteractionMode",
    "apply_category_order",
    "build_base_layout",
    "build_semantic_annotation",
    "null_preserving_series",
    "plotly_config",
]
