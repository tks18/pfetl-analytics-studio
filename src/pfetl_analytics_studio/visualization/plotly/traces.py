"""Typed Plotly trace helpers and centralized hovertemplate compiler.

Owns
----
- `compile_hover_template()` converting `TooltipSpec` into HTML-escaped hovertemplates.
- Deterministic trace builders returning `JsonObject` for bar, line, area, waterfall,
  pie/donut, Sankey, sunburst, treemap, heatmap, and gauge charts.

Does not own
------------
- NiceGUI chart panels or domain analytics queries.
"""

from __future__ import annotations

from collections.abc import Sequence

from pfetl_analytics_studio.contracts import JsonObject, JsonScalar, JsonValue
from pfetl_analytics_studio.visualization.contracts import SemanticColorRole, TooltipSpec
from pfetl_analytics_studio.visualization.plotly.formatting import escape_hover_text
from pfetl_analytics_studio.visualization.plotly.layout import null_preserving_series
from pfetl_analytics_studio.visualization.plotly.tokens import PlotColor, semantic_color


def _json_series(values: Sequence[float | None]) -> list[JsonValue]:
    """Convert null-preserving float series into a JSON-typed list."""
    return list(null_preserving_series(values))


def compile_hover_template(tooltip: TooltipSpec) -> str | None:
    """Compile a declarative ``TooltipSpec`` into a safe Plotly ``hovertemplate``."""
    if not tooltip.fields:
        return None
    lines: list[str] = []
    for idx, field in enumerate(tooltip.fields):
        safe_label = escape_hover_text(field.label)
        token = f"%{{customdata[{idx}]}}" if field.value_key != "y" else "%{y}"
        if field.value_key == "x":
            token = "%{x}"
        if field.emphasized:
            lines.append(f"<b>{safe_label}:</b> {token}")
        else:
            lines.append(f"{safe_label}: {token}")
    if tooltip.completeness_indicator:
        lines.append(f"<i>{escape_hover_text(tooltip.completeness_indicator)}</i>")
    return "<br>".join(lines) + "<extra></extra>"


def build_bar_trace(
    *,
    name: str,
    x: Sequence[JsonScalar],
    y: Sequence[float | None],
    role: SemanticColorRole = SemanticColorRole.PRIMARY_SERIES,
    orientation: str = "v",
    hovertemplate: str | None = None,
) -> JsonObject:
    """Build a deterministic bar trace preserving ``None`` values."""
    trace: JsonObject = {
        "type": "bar",
        "name": name,
        "x": list(x),
        "y": _json_series(y),
        "orientation": orientation,
        "marker": {"color": semantic_color(role)},
    }
    if hovertemplate:
        trace["hovertemplate"] = hovertemplate
    return trace


def build_line_trace(
    *,
    name: str,
    x: Sequence[JsonScalar],
    y: Sequence[float | None],
    role: SemanticColorRole = SemanticColorRole.PRIMARY_SERIES,
    dash: str = "solid",
    width: float = 2.2,
    show_markers: bool = True,
    hovertemplate: str | None = None,
) -> JsonObject:
    """Build a deterministic line/scatter trace preserving null gaps."""
    trace: JsonObject = {
        "type": "scatter",
        "mode": "lines+markers" if show_markers else "lines",
        "name": name,
        "x": list(x),
        "y": _json_series(y),
        "connectgaps": False,
        "line": {"color": semantic_color(role), "width": width, "dash": dash},
        "marker": {"size": 5, "color": semantic_color(role)},
    }
    if hovertemplate:
        trace["hovertemplate"] = hovertemplate
    return trace


def build_area_trace(
    *,
    name: str,
    x: Sequence[JsonScalar],
    y: Sequence[float | None],
    role: SemanticColorRole = SemanticColorRole.PRIMARY_SERIES,
    fill: str = "tozeroy",
) -> JsonObject:
    """Build a deterministic area trace."""
    return {
        "type": "scatter",
        "mode": "lines",
        "name": name,
        "x": list(x),
        "y": _json_series(y),
        "fill": fill,
        "connectgaps": False,
        "line": {"color": semantic_color(role), "width": 2.0},
    }


def build_waterfall_trace(
    *,
    name: str,
    x: Sequence[str],
    y: Sequence[float | None],
    measure: Sequence[str],
) -> JsonObject:
    """Build a deterministic attribution waterfall trace using semantic role colors."""
    return {
        "type": "waterfall",
        "name": name,
        "x": list(x),
        "y": _json_series(y),
        "measure": list(measure),
        "increasing": {"marker": {"color": semantic_color(SemanticColorRole.POSITIVE)}},
        "decreasing": {"marker": {"color": semantic_color(SemanticColorRole.NEGATIVE)}},
        "totals": {"marker": {"color": semantic_color(SemanticColorRole.PRIMARY_SERIES)}},
        "connector": {"line": {"color": PlotColor.BORDER.value, "width": 1}},
    }


def build_pie_trace(
    *,
    name: str,
    labels: Sequence[str],
    values: Sequence[float],
    hole: float = 0.45,
) -> JsonObject:
    """Build a deterministic pie or donut trace."""
    return {
        "type": "pie",
        "name": name,
        "labels": list(labels),
        "values": [float(v) for v in values],
        "hole": hole,
        "textinfo": "label+percent",
    }


def build_sankey_trace(
    *,
    labels: Sequence[str],
    sources: Sequence[int],
    targets: Sequence[int],
    values: Sequence[float],
    node_colors: Sequence[str] | None = None,
) -> JsonObject:
    """Build a deterministic Sankey flow trace."""
    node_obj: JsonObject = {
        "pad": 14,
        "thickness": 18,
        "label": list(labels),
    }
    if node_colors is not None:
        node_obj["color"] = list(node_colors)
    return {
        "type": "sankey",
        "arrangement": "snap",
        "node": node_obj,
        "link": {
            "source": list(sources),
            "target": list(targets),
            "value": [float(v) for v in values],
        },
    }


def build_sunburst_trace(
    *,
    labels: Sequence[str],
    parents: Sequence[str],
    values: Sequence[float],
) -> JsonObject:
    """Build a deterministic hierarchical sunburst trace."""
    return {
        "type": "sunburst",
        "labels": list(labels),
        "parents": list(parents),
        "values": [float(v) for v in values],
        "branchvalues": "total",
    }


def build_treemap_trace(
    *,
    labels: Sequence[str],
    parents: Sequence[str],
    values: Sequence[float],
) -> JsonObject:
    """Build a deterministic hierarchical treemap trace."""
    return {
        "type": "treemap",
        "labels": list(labels),
        "parents": list(parents),
        "values": [float(v) for v in values],
        "branchvalues": "total",
    }


def build_heatmap_trace(
    *,
    x: Sequence[JsonScalar],
    y: Sequence[JsonScalar],
    z: Sequence[Sequence[float | None]],
) -> JsonObject:
    """Build a deterministic heatmap trace preserving ``None`` cells."""
    return {
        "type": "heatmap",
        "x": list(x),
        "y": list(y),
        "z": [_json_series(row) for row in z],
        "colorscale": "Viridis",
    }


def build_gauge_trace(
    *,
    title: str,
    value: float | None,
    max_value: float = 100.0,
    target_value: float | None = None,
    suffix: str = "%",
) -> JsonObject:
    """Build a deterministic indicator/gauge trace."""
    gauge: JsonObject = {
        "axis": {"range": [0.0, float(max_value)]},
        "bar": {"color": semantic_color(SemanticColorRole.ACTUAL)},
    }
    if target_value is not None:
        gauge["threshold"] = {
            "line": {"color": semantic_color(SemanticColorRole.TARGET), "width": 3},
            "thickness": 0.75,
            "value": float(target_value),
        }
    return {
        "type": "indicator",
        "mode": "gauge+number",
        "value": float(value) if value is not None else None,
        "number": {"suffix": suffix},
        "title": {"text": title},
        "gauge": gauge,
    }


__all__ = [
    "build_area_trace",
    "build_bar_trace",
    "build_gauge_trace",
    "build_heatmap_trace",
    "build_line_trace",
    "build_pie_trace",
    "build_sankey_trace",
    "build_sunburst_trace",
    "build_treemap_trace",
    "build_waterfall_trace",
    "compile_hover_template",
]
