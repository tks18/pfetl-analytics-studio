"""Specialized Plotly diagram builders (Sankey, Sunburst, Gauge/Bullet, Fan Band, Quadrant)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, Literal

from pfetl_analytics_studio.contracts import JsonValue, VisualId
from pfetl_analytics_studio.ui.charts import (
    ChartInteractionMode,
    chart_config,
    numeric_ticks,
    studio_plotly_layout,
)
from pfetl_analytics_studio.ui.formatting import format_currency, format_percent
from pfetl_analytics_studio.ui.theme import (
    CHART_ROLE_COLORS,
    CHART_SERIES_COLORS,
    ChartColorRole,
    StudioColor,
)
from pfetl_analytics_studio.visualization.primitives import (
    FlowLink,
    FlowNode,
    build_flow_sankey,
)


@dataclass(frozen=True)
class SunburstNode:
    """Single hierarchical node for a multi-ring Sunburst diagram."""

    node_id: str
    label: str
    parent_id: str
    value: float
    share_pct: float | None = None
    color: str | None = None
    key: str | None = None


@dataclass(frozen=True)
class SankeyNode:
    """Node definition for a Plotly Sankey flow diagram."""

    label: str
    color: str | None = None


@dataclass(frozen=True)
class SankeyLink:
    """Directed weighted flow link between two `SankeyNode` indices."""

    source: int
    target: int
    value: float
    color: str = "rgba(96, 165, 250, 0.28)"
    label: str | None = None


@dataclass(frozen=True)
class QuadrantPoint:
    """Point for a 2D bubble/quadrant scatter plot with crosshair reference lines."""

    label: str
    x: float
    y: float
    size_value: float = 1.0
    group: str = "Default"
    color: str | None = None
    hover_detail: str | None = None
    key: str | None = None


def build_sankey_figure(
    nodes: Sequence[SankeyNode],
    links: Sequence[SankeyLink],
    *,
    currency_id: str = "INR_INR",
    is_currency: bool = True,
    height: int = 360,
    interaction_mode: ChartInteractionMode = "cockpit",
) -> dict[str, Any] | None:
    """Build a dark-themed Plotly Sankey flow diagram with formatted hover totals."""
    valid_links = [lnk for lnk in links if lnk.value > 0]
    if not nodes or not valid_links:
        return None
    flow_nodes = [FlowNode(node_id=f"n{i}", label=n.label) for i, n in enumerate(nodes)]
    flow_links = [
        FlowLink(source_id=f"n{lnk.source}", target_id=f"n{lnk.target}", value=lnk.value)
        for lnk in valid_links
        if 0 <= lnk.source < len(nodes) and 0 <= lnk.target < len(nodes)
    ]
    base_fig = build_flow_sankey(
        visual_id=VisualId("legacy_sankey"),
        title="",
        nodes=flow_nodes,
        links=flow_links,
        interaction_mode=interaction_mode,
        height=height,
    )
    if base_fig.is_empty:
        return None
    node_colors = [
        n.color or CHART_SERIES_COLORS[i % len(CHART_SERIES_COLORS)] for i, n in enumerate(nodes)
    ]
    link_labels = [
        lnk.label
        or (
            format_currency(lnk.value, currency_id, compact=True)
            if is_currency
            else f"{int(round(lnk.value)):,}"
        )
        for lnk in valid_links
    ]
    trace = dict(base_fig.data[0])
    node_val = trace.get("node")
    if isinstance(node_val, dict):
        trace["node"] = {
            **node_val,
            "pad": 16,
            "line": {"color": "rgba(255, 255, 255, 0.14)", "width": 0.8},
            "color": list[JsonValue](node_colors),
            "hovertemplate": "<b>%{label}</b><br>Total: %{value:,.0f}<extra></extra>",
        }
    link_val = trace.get("link")
    if isinstance(link_val, dict):
        trace["link"] = {
            **link_val,
            "color": list[JsonValue]([lnk.color for lnk in valid_links]),
            "customdata": list[JsonValue](link_labels),
            "hovertemplate": "%{source.label} → %{target.label}<br><b>%{customdata}</b><extra></extra>",
        }
    return {
        "data": [trace],
        "layout": {
            **base_fig.layout,
            "margin": {"l": 12, "r": 12, "t": 16, "b": 16},
        },
        "config": chart_config(interaction_mode),
    }


def build_sunburst_figure(
    nodes: Sequence[SunburstNode],
    *,
    currency_id: str = "INR_INR",
    is_currency: bool = True,
    height: int = 350,
    interaction_mode: ChartInteractionMode = "cockpit",
) -> dict[str, Any] | None:
    """Build a multi-ring hierarchical Sunburst diagram with drill-friendly labels."""
    if not nodes:
        return None
    ids = [n.node_id for n in nodes]
    labels = [n.label for n in nodes]
    parents = [n.parent_id for n in nodes]
    values = [round(max(n.value, 0.0), 2) for n in nodes]
    colors = [
        n.color or CHART_SERIES_COLORS[i % len(CHART_SERIES_COLORS)] for i, n in enumerate(nodes)
    ]
    customdata = [
        {
            "key": n.key or n.node_id,
            "label": n.label,
            "display": (
                (
                    format_currency(n.value, currency_id, compact=True)
                    if is_currency
                    else f"{int(round(n.value)):,}"
                )
                + (
                    f" ({format_percent(n.share_pct, decimals=1)})"
                    if n.share_pct is not None
                    else ""
                )
            ),
        }
        for n in nodes
    ]
    traces: list[dict[str, Any]] = [
        {
            "type": "sunburst",
            "ids": ids,
            "labels": labels,
            "parents": parents,
            "values": values,
            "branchvalues": "total",
            "maxdepth": 3,
            "insidetextorientation": "radial",
            "customdata": customdata,
            "hovertemplate": "<b>%{label}</b><br>%{customdata.display}<extra></extra>",
            "marker": {"colors": colors, "line": {"width": 1.2, "color": StudioColor.BG.value}},
        }
    ]
    return {
        "data": traces,
        "layout": {
            "height": height,
            "margin": {"l": 10, "r": 10, "t": 14, "b": 10},
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(0,0,0,0)",
            "font": {"color": StudioColor.TEXT.value, "size": 12},
            "hoverlabel": {
                "bgcolor": "#0F172A",
                "bordercolor": "rgba(148, 163, 184, 0.42)",
                "font": {"color": StudioColor.TEXT.value, "size": 12},
            },
        },
        "config": chart_config(interaction_mode),
    }


def build_gauge_bullet_figure(
    value: float,
    *,
    title: str = "",
    max_value: float = 100.0,
    target_value: float | None = None,
    suffix: str = "%",
    steps: Sequence[tuple[float, float, str]] = (
        (0.0, 50.0, "rgba(248, 113, 113, 0.22)"),
        (50.0, 80.0, "rgba(251, 191, 36, 0.22)"),
        (80.0, 100.0, "rgba(52, 211, 153, 0.22)"),
    ),
    bar_color: str = "#38BDF8",
    hover_summary: str | None = None,
    height: int = 240,
    interaction_mode: ChartInteractionMode = "cockpit",
) -> dict[str, Any]:
    """Build a sleek dark Plotly radial gauge / bullet indicator with target & hover."""
    gauge_cfg: dict[str, Any] = {
        "axis": {
            "range": [0, max_value],
            "tickcolor": StudioColor.DIM.value,
            "tickfont": {"color": StudioColor.MUTED.value, "size": 10},
            "ticksuffix": suffix,
        },
        "bar": {"color": bar_color, "thickness": 0.35},
        "bgcolor": "rgba(255, 255, 255, 0.04)",
        "borderwidth": 1,
        "bordercolor": "rgba(255, 255, 255, 0.09)",
        "steps": [{"range": [lo, hi], "color": col} for lo, hi, col in steps],
    }
    if target_value is not None:
        gauge_cfg["threshold"] = {
            "line": {"color": CHART_ROLE_COLORS[ChartColorRole.TARGET], "width": 3},
            "thickness": 0.78,
            "value": target_value,
        }
    indicator: dict[str, Any] = {
        "type": "indicator",
        "mode": "gauge+number+delta" if target_value is not None else "gauge+number",
        "value": round(value, 2),
        "number": {"suffix": suffix, "font": {"color": StudioColor.TEXT.value, "size": 26}},
        "gauge": gauge_cfg,
    }
    if title:
        indicator["title"] = {"text": title, "font": {"color": StudioColor.MUTED.value, "size": 12}}
    if target_value is not None:
        indicator["delta"] = {
            "reference": round(target_value, 2),
            "suffix": suffix,
            "increasing": {"color": CHART_ROLE_COLORS[ChartColorRole.POSITIVE]},
            "decreasing": {"color": CHART_ROLE_COLORS[ChartColorRole.NEGATIVE]},
        }
    target_txt = (
        f"<br>Target: <b>{target_value:.1f}{suffix}</b> ({value - target_value:+.1f}{suffix})"
        if target_value is not None
        else ""
    )
    extra_txt = f"<br>{hover_summary}" if hover_summary else ""
    hover_text = (
        f"<b>{title or 'Gauge'}</b><br>Current: <b>{value:.1f}{suffix}</b>{target_txt}{extra_txt}"
    )
    hover_overlay: dict[str, Any] = {
        "type": "scatter",
        "x": [0.5],
        "y": [0.42],
        "mode": "markers",
        "marker": {"size": 140, "opacity": 0.0},
        "showlegend": False,
        "customdata": [hover_text],
        "hovertemplate": "%{customdata}<extra></extra>",
    }
    return {
        "data": [indicator, hover_overlay],
        "layout": {
            "height": height,
            "margin": {"l": 24, "r": 24, "t": 36, "b": 16},
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(0,0,0,0)",
            "font": {"color": StudioColor.TEXT.value, "size": 12},
            "xaxis": {"visible": False, "range": [0, 1], "fixedrange": True},
            "yaxis": {"visible": False, "range": [0, 1], "fixedrange": True},
            "hovermode": "closest",
            "hoverlabel": {
                "bgcolor": "#0F172A",
                "bordercolor": "rgba(148, 163, 184, 0.42)",
                "font": {"color": StudioColor.TEXT.value, "size": 12},
            },
        },
        "config": chart_config(interaction_mode),
    }


def build_fan_band_figure(
    x_values: Sequence[str],
    p10_values: Sequence[float | None],
    p50_values: Sequence[float | None],
    p90_values: Sequence[float | None],
    *,
    p10_name: str = "Aggressive (P10)",
    p50_name: str = "Base (P50)",
    p90_name: str = "Conservative (P90)",
    extra_traces: Sequence[dict[str, Any]] = (),
    y_suffix: str = "",
    y_ticks: tuple[list[float], list[str]] | None = None,
    x_axis_type: Literal["date", "category", "linear"] = "date",
    height: int = 330,
    interaction_mode: ChartInteractionMode = "cockpit",
) -> dict[str, Any] | None:
    """Build a shaded P10–P50–P90 Monte Carlo confidence cone chart."""
    if not x_values:
        return None
    x_list = list(x_values)

    def _fmt(v: float | None) -> str:
        if v is None:
            return "—"
        return f"{v:,.1f}{y_suffix}"

    traces: list[dict[str, Any]] = [
        {
            "type": "scatter",
            "mode": "lines",
            "name": p90_name,
            "x": x_list,
            "y": list(p90_values),
            "customdata": [_fmt(v) for v in p90_values],
            "hovertemplate": f"{p90_name}: <b>%{{customdata}}</b><extra></extra>",
            "line": {"color": "rgba(248, 113, 113, 0.78)", "width": 1.6, "dash": "dash"},
        },
        {
            "type": "scatter",
            "mode": "lines",
            "name": p10_name,
            "x": x_list,
            "y": list(p10_values),
            "fill": "tonexty",
            "fillcolor": "rgba(56, 189, 248, 0.14)",
            "customdata": [_fmt(v) for v in p10_values],
            "hovertemplate": f"{p10_name}: <b>%{{customdata}}</b><extra></extra>",
            "line": {"color": "rgba(52, 211, 153, 0.78)", "width": 1.6, "dash": "dot"},
        },
        {
            "type": "scatter",
            "mode": "lines+markers",
            "name": p50_name,
            "x": x_list,
            "y": list(p50_values),
            "customdata": [_fmt(v) for v in p50_values],
            "hovertemplate": f"{p50_name}: <b>%{{customdata}}</b><extra></extra>",
            "line": {"color": "#60A5FA", "width": 2.8},
            "marker": {"size": 5},
        },
        *extra_traces,
    ]
    all_vals = [
        float(v) for seq in (p10_values, p50_values, p90_values) for v in seq if v is not None
    ]
    resolved_ticks = y_ticks or numeric_ticks(all_vals, suffix=y_suffix)
    layout = studio_plotly_layout(
        height=height,
        y_ticks=resolved_ticks,
        x_axis_type=x_axis_type,
        interaction_mode=interaction_mode,
    )
    return {
        "data": traces,
        "layout": layout,
        "config": chart_config(interaction_mode),
    }


def build_quadrant_scatter_figure(
    points: Sequence[QuadrantPoint],
    *,
    x_title: str,
    y_title: str,
    x_ref: float | None = None,
    y_ref: float | None = None,
    x_suffix: str = "%",
    y_suffix: str = "%",
    height: int = 340,
    interaction_mode: ChartInteractionMode = "cockpit",
) -> dict[str, Any] | None:
    """Build a 2D bubble/quadrant scatter with optional median/target crosshair lines."""
    if not points:
        return None
    max_sz = max((abs(pt.size_value) for pt in points), default=1.0) or 1.0
    grouped: dict[str, list[QuadrantPoint]] = {}
    for pt in points:
        grouped.setdefault(pt.group, []).append(pt)

    traces: list[dict[str, Any]] = []
    for idx, (grp, items) in enumerate(grouped.items()):
        color = items[0].color or CHART_SERIES_COLORS[idx % len(CHART_SERIES_COLORS)]
        sizes = [max(10.0, min(38.0, 10.0 + 28.0 * (abs(p.size_value) / max_sz))) for p in items]
        traces.append(
            {
                "type": "scatter",
                "mode": "markers",
                "name": grp,
                "x": [round(p.x, 2) for p in items],
                "y": [round(p.y, 2) for p in items],
                "customdata": [
                    {
                        "key": p.key or p.label,
                        "label": p.label,
                        "detail": p.hover_detail
                        or f"X: {p.x:.1f}{x_suffix} · Y: {p.y:.1f}{y_suffix}",
                    }
                    for p in items
                ],
                "hovertemplate": "<b>%{customdata.label}</b><br>%{customdata.detail}<extra></extra>",
                "marker": {
                    "size": sizes,
                    "color": color,
                    "opacity": 0.84,
                    "line": {"color": StudioColor.BG.value, "width": 1.2},
                },
            }
        )
    all_x = [p.x for p in points]
    all_y = [p.y for p in points]
    if x_ref is not None:
        all_x.append(x_ref)
    if y_ref is not None:
        all_y.append(y_ref)
    layout = studio_plotly_layout(
        height=height,
        x_axis_type="linear",
        y_ticks=numeric_ticks(all_y, suffix=y_suffix),
        interaction_mode=interaction_mode,
    )
    layout["hovermode"] = "closest"
    layout["xaxis"]["title"] = {
        "text": x_title,
        "font": {"size": 11, "color": StudioColor.MUTED.value},
    }
    layout["yaxis"]["title"] = {
        "text": y_title,
        "font": {"size": 11, "color": StudioColor.MUTED.value},
    }
    x_ticks = numeric_ticks(all_x, suffix=x_suffix)
    if x_ticks is not None:
        layout["xaxis"]["tickmode"] = "array"
        layout["xaxis"]["tickvals"] = x_ticks[0]
        layout["xaxis"]["ticktext"] = x_ticks[1]
        layout["xaxis"]["range"] = [x_ticks[0][0], x_ticks[0][-1]]
    shapes: list[dict[str, Any]] = []
    if x_ref is not None:
        shapes.append(
            {
                "type": "line",
                "xref": "x",
                "x0": x_ref,
                "x1": x_ref,
                "yref": "paper",
                "y0": 0,
                "y1": 1,
                "line": {"color": "rgba(148, 163, 184, 0.45)", "width": 1.2, "dash": "dash"},
            }
        )
    if y_ref is not None:
        shapes.append(
            {
                "type": "line",
                "xref": "paper",
                "x0": 0,
                "x1": 1,
                "yref": "y",
                "y0": y_ref,
                "y1": y_ref,
                "line": {"color": "rgba(148, 163, 184, 0.45)", "width": 1.2, "dash": "dash"},
            }
        )
    if shapes:
        layout["shapes"] = shapes
    return {
        "data": traces,
        "layout": layout,
        "config": chart_config(interaction_mode),
    }
