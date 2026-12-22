# pylint: disable=too-many-lines
"""Plotly chart builders for the Investments Overview & Allocation workspace."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from pfetl_analytics_studio.ui.charts import (
    TreemapNode,
    build_treemap_figure,
    currency_ticks,
    numeric_ticks,
    studio_plotly_layout,
)
from pfetl_analytics_studio.ui.charts_diagrams import (
    QuadrantPoint,
    SunburstNode,
    build_gauge_bullet_figure,
    build_quadrant_scatter_figure,
    build_sunburst_figure,
)
from pfetl_analytics_studio.ui.formatting import format_currency, format_percent

_DIM_PALETTE = [
    "#38BDF8",
    "#34D399",
    "#A78BFA",
    "#FBBF24",
    "#F472B6",
    "#60A5FA",
    "#2DD4BF",
    "#FB923C",
    "#E879F9",
    "#94A3B8",
]


def build_inv_allocation_treemap_figure(
    rows: Sequence[Any],
    currency_id: str,
    *,
    dimension_label: str = "Asset Class",
) -> dict[str, Any] | None:
    """Build a treemap of portfolio allocation (supports 2-level parent_label hierarchy)."""
    _ = dimension_label
    nodes: list[TreemapNode] = []
    parents_seen: dict[str, float] = {}
    for r in rows:
        val = float(getattr(r, "current_value", 0.0))
        if val <= 0:
            continue
        lbl = str(getattr(r, "label", ""))
        parent = str(getattr(r, "parent_label", None) or "")
        if parent:
            parents_seen[parent] = parents_seen.get(parent, 0.0) + val
            nodes.append(
                TreemapNode(
                    node_id=f"{parent}::{lbl}",
                    label=lbl,
                    parent_id=parent,
                    value=val,
                    share_pct=getattr(r, "weight", None),
                )
            )
        else:
            nodes.append(
                TreemapNode(
                    node_id=lbl,
                    label=lbl,
                    parent_id="",
                    value=val,
                    share_pct=getattr(r, "weight", None),
                )
            )
    for parent_lbl, p_val in parents_seen.items():
        nodes.insert(
            0,
            TreemapNode(
                node_id=parent_lbl,
                label=parent_lbl,
                parent_id="",
                value=p_val,
            ),
        )
    if not nodes:
        return None
    return build_treemap_figure(nodes, currency_id=currency_id, height=340)


def build_inv_allocation_bars_figure(
    rows: Sequence[Any],
    currency_id: str,
    *,
    dimension_label: str = "Asset Class",
) -> dict[str, Any] | None:
    """Build horizontal bars comparing Invested vs Current Value across buckets."""
    top_rows = list(rows[:10])
    if not top_rows:
        return None
    top_rows.reverse()
    labels = [str(getattr(r, "label", "")) for r in top_rows]
    invested = [float(getattr(r, "invested_value", 0.0)) for r in top_rows]
    current = [float(getattr(r, "current_value", 0.0)) for r in top_rows]
    weights = [float(getattr(r, "weight", 0.0) or 0.0) for r in top_rows]

    x_ticks = currency_ticks([*invested, *current], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        barmode="group",
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )

    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": invested,
                "name": "Invested",
                "orientation": "h",
                "marker": {"color": "#64748B"},
                "hovertemplate": "%{y}<br>Invested: %{customdata}<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in invested],
            },
            {
                "type": "bar",
                "y": labels,
                "x": current,
                "name": "Current Value",
                "orientation": "h",
                "marker": {"color": "#38BDF8"},
                "hovertemplate": "%{y}<br>Current: %{customdata[0]} (%{customdata[1]})<extra></extra>",
                "customdata": [
                    [format_currency(v, currency_id), format_percent(w)]
                    for v, w in zip(current, weights, strict=True)
                ],
            },
        ],
        "layout": layout,
    }


def build_inv_class_drift_figure(
    rows: Sequence[Any],
    *,
    dimension_label: str = "Asset Class",
) -> dict[str, Any] | None:
    """Build a horizontal bar chart of Market Weight % vs XIRR %."""
    top_rows = list(rows[:10])
    if not top_rows:
        return None
    top_rows.reverse()
    labels = [str(getattr(r, "label", "")) for r in top_rows]
    mkt_w = [_pct(getattr(r, "weight", 0.0)) for r in top_rows]
    xirr_v = [_pct(getattr(r, "xirr", 0.0)) for r in top_rows]

    x_ticks = numeric_ticks([*mkt_w, *xirr_v], suffix="%")
    layout = studio_plotly_layout(
        height=340,
        barmode="group",
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )

    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": mkt_w,
                "name": "Weight %",
                "orientation": "h",
                "marker": {"color": "#A78BFA"},
                "hovertemplate": "%{y}<br>Weight: %{x:.2f}%<extra></extra>",
            },
            {
                "type": "bar",
                "y": labels,
                "x": xirr_v,
                "name": "XIRR %",
                "orientation": "h",
                "marker": {"color": "#34D399"},
                "hovertemplate": "%{y}<br>XIRR: %{x:.2f}%<extra></extra>",
            },
        ],
        "layout": layout,
    }


def build_inv_pnl_decomposition_figure(
    rows: Sequence[Any],
    currency_id: str,
    *,
    dimension_label: str = "Asset Class",
) -> dict[str, Any] | None:
    """Build a stacked bar chart of Asset P&L and Forex P&L (or Unrealized P&L)."""
    top_rows = list(rows[:10])
    if not top_rows:
        return None
    labels = [str(getattr(r, "label", "")) for r in top_rows]
    asset_pnl = [
        float(
            val
            if (val := getattr(r, "asset_pnl", None)) is not None
            else getattr(r, "unrealized_pl", 0.0)
        )
        for r in top_rows
    ]
    forex_pnl = [float(getattr(r, "forex_pnl", 0.0) or 0.0) for r in top_rows]

    y_ticks = currency_ticks([*asset_pnl, *forex_pnl], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        barmode="relative",
        y_ticks=y_ticks,
        x_axis_type="category",
    )

    return {
        "data": [
            {
                "type": "bar",
                "x": labels,
                "y": asset_pnl,
                "name": "Asset P&L",
                "marker": {"color": "#38BDF8"},
                "hovertemplate": "%{x}<br>Asset P&L: %{customdata}<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in asset_pnl],
            },
            {
                "type": "bar",
                "x": labels,
                "y": forex_pnl,
                "name": "Forex P&L",
                "marker": {"color": "#FBBF24"},
                "hovertemplate": "%{x}<br>Forex P&L: %{customdata}<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in forex_pnl],
            },
        ],
        "layout": layout,
    }


def build_inv_holdings_top_figure(
    holdings: Sequence[Any],
    currency_id: str,
    *,
    limit: int = 12,
) -> dict[str, Any] | None:
    """Build a horizontal bar chart of top holdings by Market Value."""
    top = list(holdings[:limit])
    if not top:
        return None
    top.reverse()
    labels = [str(getattr(h, "instrument_name", "") or getattr(h, "isin", ""))[:28] for h in top]
    values = [float(getattr(h, "market_value", 0.0)) for h in top]
    weights = [float(getattr(h, "isin_weight", 0.0) or 0.0) for h in top]

    x_ticks = currency_ticks(values, currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )
    layout["showlegend"] = False

    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": values,
                "orientation": "h",
                "marker": {"color": [_DIM_PALETTE[i % len(_DIM_PALETTE)] for i in range(len(top))]},
                "hovertemplate": "%{y}<br>Value: %{customdata[0]} (%{customdata[1]})<extra></extra>",
                "customdata": [
                    [format_currency(v, currency_id), format_percent(w)]
                    for v, w in zip(values, weights, strict=True)
                ],
            }
        ],
        "layout": layout,
    }


def build_inv_risk_return_scatter_figure(
    holdings: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build a Weight % vs XIRR % scatter bubble chart across ISIN holdings."""
    pts = [
        h
        for h in holdings
        if getattr(h, "isin_weight", None) is not None
        and (getattr(h, "xirr", None) is not None or getattr(h, "xirr_local", None) is not None)
    ]
    if not pts:
        return None
    x_vals = [_pct(getattr(h, "isin_weight", 0.0)) for h in pts]
    y_vals = [
        _pct(
            getattr(h, "xirr", None)
            if getattr(h, "xirr", None) is not None
            else getattr(h, "xirr_local", 0.0)
        )
        for h in pts
    ]
    mkt_vals = [max(float(getattr(h, "market_value", 0.0)), 1.0) for h in pts]
    max_mv = max(mkt_vals)
    sizes = [max(10.0, min(38.0, (mv / max_mv) * 38.0)) for mv in mkt_vals]
    names = [str(getattr(h, "instrument_name", "") or getattr(h, "isin", ""))[:28] for h in pts]

    layout = studio_plotly_layout(
        height=340,
        y_ticks=numeric_ticks(y_vals, suffix="%"),
        x_currency_ticks=numeric_ticks(x_vals, suffix="%"),
        x_axis_type="linear",
    )
    layout["showlegend"] = False
    layout["shapes"] = [
        {
            "type": "line",
            "x0": min(x_vals),
            "x1": max(x_vals),
            "y0": 0,
            "y1": 0,
            "line": {"color": "rgba(148, 163, 184, 0.4)", "dash": "dot", "width": 1},
        }
    ]
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "markers",
                "x": x_vals,
                "y": y_vals,
                "marker": {
                    "size": sizes,
                    "color": y_vals,
                    "colorscale": [[0.0, "#F87171"], [0.5, "#FBBF24"], [1.0, "#34D399"]],
                    "opacity": 0.85,
                    "line": {"color": "#0F172A", "width": 1},
                },
                "hovertemplate": "%{customdata[0]}<br>Weight: %{x:.2f}% | XIRR: %{y:.2f}%<br>Value: %{customdata[1]}<extra></extra>",
                "customdata": [
                    [n, format_currency(mv, currency_id)]
                    for n, mv in zip(names, mkt_vals, strict=True)
                ],
            }
        ],
        "layout": layout,
    }


def build_inv_class_target_drift_figure(
    holdings: Sequence[Any],
) -> dict[str, Any] | None:
    """Build horizontal dumbbell of Actual vs Target Weight % ordered by absolute drift."""
    by_class: dict[str, tuple[float, float]] = {}
    for h in holdings:
        cls = str(getattr(h, "instrument_class", "Unclassified"))
        cw = getattr(h, "class_weight", None)
        tw = getattr(h, "class_target_weight", None)
        if cw is not None and tw is not None and cls not in by_class:
            by_class[cls] = (_pct(cw), _pct(tw))
    if not by_class:
        return None
    # Order by absolute allocation drift ascending so largest drift renders at top
    ordered_items = sorted(by_class.items(), key=lambda kv: abs(kv[1][0] - kv[1][1]))
    labels = [k for k, _ in ordered_items]
    actual = [v[0] for _, v in ordered_items]
    target = [v[1] for _, v in ordered_items]
    hover_rows = [
        {
            "actual": f"{act:.2f}%",
            "target": f"{tgt:.2f}%",
            "drift": f"{act - tgt:+.2f} pp",
        }
        for act, tgt in zip(actual, target, strict=True)
    ]
    conn_x: list[float | None] = []
    conn_y: list[str | None] = []
    for lbl, tgt, act in zip(labels, target, actual, strict=True):
        conn_x.extend([tgt, act, None])
        conn_y.extend([lbl, lbl, None])
    text_actual = [
        f" {act:.1f}% ({act - tgt:+.1f} pp)" for act, tgt in zip(actual, target, strict=True)
    ]
    all_x = [*actual, *target]
    x_min = min(all_x, default=0.0)
    x_max = max(all_x, default=0.0)
    span = max(x_max - x_min, 1.0)
    x_ticks = numeric_ticks(all_x, suffix="%")
    layout = studio_plotly_layout(
        height=340,
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )
    layout["yaxis"]["showgrid"] = True
    layout["yaxis"]["gridcolor"] = "rgba(148, 163, 184, 0.10)"
    layout["xaxis"]["range"] = [max(0.0, x_min - span * 0.06), x_max + span * 0.25]
    layout["margin"]["r"] = 95
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines",
                "name": "Allocation Drift",
                "x": conn_x,
                "y": conn_y,
                "hoverinfo": "skip",
                "showlegend": False,
                "line": {"color": "rgba(148, 163, 184, 0.70)", "width": 4},
            },
            {
                "type": "scatter",
                "mode": "markers",
                "y": labels,
                "x": target,
                "name": "Target Weight %",
                "customdata": hover_rows,
                "marker": {
                    "color": "#0F172A",
                    "size": 10,
                    "symbol": "circle",
                    "line": {"color": "#94A3B8", "width": 2},
                },
                "hovertemplate": (
                    "%{y}<br>Target Weight: <b>%{customdata.target}</b>"
                    "<br>Actual Weight: %{customdata.actual}"
                    "<br>Drift: %{customdata.drift}<extra></extra>"
                ),
            },
            {
                "type": "scatter",
                "mode": "markers+text",
                "y": labels,
                "x": actual,
                "name": "Actual Weight %",
                "text": text_actual,
                "textposition": "middle right",
                "textfont": {"size": 10, "color": "#CBD5E1"},
                "cliponaxis": False,
                "customdata": hover_rows,
                "marker": {
                    "color": "#38BDF8",
                    "size": 12,
                    "symbol": "circle",
                    "line": {"color": "#0F172A", "width": 1.2},
                },
                "hovertemplate": (
                    "%{y}<br>Actual Weight: <b>%{customdata.actual}</b>"
                    "<br>Target Weight: %{customdata.target}"
                    "<br>Drift: %{customdata.drift}<extra></extra>"
                ),
            },
        ],
        "layout": layout,
    }


def build_inv_tax_harvest_figure(
    holdings: Sequence[Any],
    currency_id: str,
    *,
    limit: int = 10,
) -> dict[str, Any] | None:
    """Build horizontal bar chart of top tax-loss harvesting candidates."""
    candidates = [
        h
        for h in holdings
        if getattr(h, "harvestable_loss", None) is not None
        and float(getattr(h, "harvestable_loss", 0.0) or 0.0) != 0
    ]
    if not candidates:
        return None
    candidates.sort(
        key=lambda h: float(
            getattr(h, "harvest_priority_score", None)
            or abs(float(getattr(h, "harvestable_loss", 0.0) or 0.0))
        ),
        reverse=True,
    )
    top = candidates[:limit]
    top.reverse()
    labels = [str(getattr(h, "instrument_name", "") or getattr(h, "isin", ""))[:28] for h in top]
    losses = [abs(float(getattr(h, "harvestable_loss", 0.0) or 0.0)) for h in top]
    x_ticks = currency_ticks(losses, currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": losses,
                "orientation": "h",
                "marker": {"color": "#F87171"},
                "hovertemplate": "%{y}<br>Harvestable Loss: %{customdata}<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in losses],
            }
        ],
        "layout": layout,
    }


def build_inv_isin_history_figure(
    history: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build monthly Book Value vs Market Value line chart for the ISIN Detail Modal."""
    if not history:
        return None
    dates = [str(getattr(h, "closing_date", "")) for h in history]
    book = [float(getattr(h, "book_value", 0.0)) for h in history]
    mkt = [float(getattr(h, "market_value", 0.0)) for h in history]
    y_ticks = currency_ticks([*book, *mkt], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=240,
        y_ticks=y_ticks,
        x_axis_type="date",
    )
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": dates,
                "y": book,
                "name": "Book Value",
                "line": {"color": "#94A3B8", "width": 2, "dash": "dot"},
            },
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": dates,
                "y": mkt,
                "name": "Market Value",
                "line": {"color": "#38BDF8", "width": 2.5},
            },
        ],
        "layout": layout,
    }


def build_inv_gainers_losers_figure(
    holdings: Sequence[Any],
    currency_id: str,
    *,
    limit: int = 5,
) -> dict[str, Any] | None:
    """Build a diverging horizontal bar chart of top Unrealized Gainers vs Losers."""
    if not holdings:
        return None
    sorted_h = sorted(holdings, key=lambda h: float(getattr(h, "unrealized_pnl", 0.0)))
    losers = [h for h in sorted_h[:limit] if float(getattr(h, "unrealized_pnl", 0.0)) < 0]
    gainers = [h for h in sorted_h[-limit:] if float(getattr(h, "unrealized_pnl", 0.0)) > 0]
    combined = losers + gainers
    if not combined:
        combined = list(sorted_h[-limit:])
    labels = [
        str(getattr(h, "instrument_name", "") or getattr(h, "isin", ""))[:28] for h in combined
    ]
    vals = [float(getattr(h, "unrealized_pnl", 0.0)) for h in combined]
    colors = ["#34D399" if v >= 0 else "#F87171" for v in vals]
    x_ticks = currency_ticks(vals, currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": vals,
                "orientation": "h",
                "marker": {"color": colors},
                "hovertemplate": "%{y}<br>Unrealized P&L: %{customdata}<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in vals],
            }
        ],
        "layout": layout,
    }


def build_inv_active_alpha_figure(
    holdings: Sequence[Any],
    *,
    limit: int = 5,
) -> dict[str, Any] | None:
    """Build a diverging horizontal bar chart of top/bottom ISINs by Active Return."""
    pts = [h for h in holdings if getattr(h, "active_return", None) is not None]
    if not pts:
        return None
    pts.sort(key=lambda h: float(getattr(h, "active_return", 0.0) or 0.0))
    losers = [h for h in pts[:limit] if float(getattr(h, "active_return", 0.0) or 0.0) < 0]
    winners = [h for h in pts[-limit:] if float(getattr(h, "active_return", 0.0) or 0.0) > 0]
    combined = losers + winners
    if not combined:
        combined = pts[-limit:]
    labels = [
        str(getattr(h, "instrument_name", "") or getattr(h, "isin", ""))[:28] for h in combined
    ]
    vals = [_pct(getattr(h, "active_return", 0.0)) for h in combined]
    colors = ["#34D399" if v >= 0 else "#F87171" for v in vals]
    x_ticks = numeric_ticks(vals, suffix="%")
    layout = studio_plotly_layout(
        height=340,
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": vals,
                "orientation": "h",
                "marker": {"color": colors},
                "hovertemplate": "%{y}<br>Active Return: %{x:.2f} pp<extra></extra>",
            }
        ],
        "layout": layout,
    }


def _pct(val: Any) -> float:
    """Convert decimal ratio (e.g. 0.061) to percentage points (6.1)."""
    if val is None:
        return 0.0
    v = float(val)
    return v * 100.0 if abs(v) <= 1.5 else v


def _pct_opt(val: Any) -> float | None:
    """Convert decimal ratio to percentage points while preserving None."""
    if val is None:
        return None
    v = float(val)
    return v * 100.0 if abs(v) <= 1.5 else v


def build_inv_perf_xirr_vs_bm_figure(
    history: Sequence[Any],
) -> dict[str, Any] | None:
    """Build Portfolio XIRR vs Benchmark XIRR (trend if multi-date, grouped bar if single-date)."""
    if not history:
        return None
    if len(history) == 1:
        pt = history[0]
        labels = ["Portfolio XIRR", "Liquidation-Adj XIRR", "Benchmark XIRR"]
        vals: list[float | None] = [
            _pct_opt(getattr(pt, "xirr", None)),
            _pct_opt(getattr(pt, "after_tax_xirr", None)),
            _pct_opt(getattr(pt, "bm_xirr", None)),
        ]
        formatted = [f"{v:.2f}%" if v is not None else "N/A" for v in vals]
        y_ticks = numeric_ticks([v for v in vals if v is not None], suffix="%")
        layout = studio_plotly_layout(height=340, y_ticks=y_ticks, x_axis_type="category")
        layout["showlegend"] = False
        return {
            "data": [
                {
                    "type": "bar",
                    "x": labels,
                    "y": vals,
                    "text": formatted,
                    "textposition": "outside",
                    "customdata": formatted,
                    "marker": {"color": ["#38BDF8", "#34D399", "#94A3B8"]},
                    "hovertemplate": "%{x}: %{customdata}<extra></extra>",
                }
            ],
            "layout": layout,
        }
    dates = [str(getattr(p, "closing_date", "")) for p in history]
    xirr = [_pct(v) if (v := getattr(p, "xirr", None)) is not None else None for p in history]
    bm = [_pct(v) if (v := getattr(p, "bm_xirr", None)) is not None else None for p in history]
    y_ticks = numeric_ticks([v for v in (*xirr, *bm) if v is not None], suffix="%")
    layout = studio_plotly_layout(
        height=340,
        y_ticks=y_ticks,
        x_axis_type="date",
        date_tick_format="%d %b",
    )
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": dates,
                "y": bm,
                "name": "Benchmark XIRR",
                "line": {"color": "#94A3B8", "width": 2, "dash": "dot"},
                "hovertemplate": "%{x}<br>Benchmark: <b>%{y:.2f}%</b><extra></extra>",
            },
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": dates,
                "y": xirr,
                "name": "Portfolio XIRR",
                "fill": "tonexty",
                "fillcolor": "rgba(56, 189, 248, 0.14)",
                "line": {"color": "#38BDF8", "width": 2.5},
                "hovertemplate": "%{x}<br>Portfolio: <b>%{y:.2f}%</b><extra></extra>",
            },
        ],
        "layout": layout,
    }


def build_inv_perf_asset_vs_fx_pnl_figure(
    history: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Asset P&L vs Forex P&L chart."""
    if not history:
        return None
    dates = [str(getattr(p, "closing_date", "")) for p in history]
    asset_p = [float(getattr(p, "asset_pnl", 0.0) or 0.0) for p in history]
    forex_p = [float(getattr(p, "forex_pnl", 0.0) or 0.0) for p in history]
    y_ticks = currency_ticks([*asset_p, *forex_p], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        barmode="relative",
        y_ticks=y_ticks,
        x_axis_type="date" if len(history) > 1 else "category",
        date_tick_format="%d %b",
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": dates,
                "y": asset_p,
                "name": "Asset P&L",
                "marker": {"color": "#38BDF8"},
                "hovertemplate": "%{x}<br>Asset P&L: %{customdata}<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in asset_p],
            },
            {
                "type": "bar",
                "x": dates,
                "y": forex_p,
                "name": "Forex P&L",
                "marker": {"color": "#FBBF24"},
                "hovertemplate": "%{x}<br>Forex P&L: %{customdata}<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in forex_p],
            },
        ],
        "layout": layout,
    }


def build_inv_perf_drawdown_figure(
    history: Sequence[Any],
) -> dict[str, Any] | None:
    """Build historical Max Drawdown curve."""
    pts = [p for p in history if getattr(p, "max_drawdown", None) is not None]
    if not pts:
        return None
    dates = [str(getattr(p, "closing_date", "")) for p in pts]
    dd = [_pct(getattr(p, "max_drawdown", 0.0)) for p in pts]
    y_ticks = numeric_ticks(dd, suffix="%")
    layout = studio_plotly_layout(
        height=340,
        y_ticks=y_ticks,
        x_axis_type="date" if len(pts) > 1 else "category",
        date_tick_format="%d %b",
    )
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "scatter" if len(pts) > 1 else "bar",
                "mode": "lines+markers" if len(pts) > 1 else None,
                "fill": "tozeroy" if len(pts) > 1 else None,
                "x": dates,
                "y": dd,
                "line": {"color": "#F87171", "width": 2},
                "marker": {"color": "#F87171"},
                "hovertemplate": "%{x}<br>Drawdown: %{y:.2f}%<extra></extra>",
            }
        ],
        "layout": layout,
    }


def build_inv_perf_segment_alpha_figure(
    rows: Sequence[Any],
    *,
    dimension_label: str = "Asset Class",
) -> dict[str, Any] | None:
    """Build Segment XIRR vs Benchmark XIRR grouped bars."""
    top = list(rows[:10])
    if not top:
        return None
    top.reverse()
    labels = [str(getattr(r, "label", "")) for r in top]
    xirr = [_pct(getattr(r, "xirr", 0.0)) for r in top]
    bm = [_pct(getattr(r, "bm_xirr", 0.0)) for r in top]
    _ = dimension_label
    x_ticks = numeric_ticks([*xirr, *bm], suffix="%")
    layout = studio_plotly_layout(
        height=340,
        barmode="group",
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )
    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": xirr,
                "name": "Segment XIRR %",
                "orientation": "h",
                "marker": {"color": "#38BDF8"},
                "hovertemplate": "%{y}<br>XIRR: %{x:.2f}%<extra></extra>",
            },
            {
                "type": "bar",
                "y": labels,
                "x": bm,
                "name": "Benchmark XIRR %",
                "orientation": "h",
                "marker": {"color": "#94A3B8"},
                "hovertemplate": "%{y}<br>BM XIRR: %{x:.2f}%<extra></extra>",
            },
        ],
        "layout": layout,
    }


def build_inv_perf_fx_impact_figure(
    fx_rows: Sequence[Any],
) -> dict[str, Any] | None:
    """Build Local XIRR vs Base XIRR & FX XIRR Impact by Country/Currency."""
    top = list(fx_rows[:10])
    if not top:
        return None
    top.reverse()
    labels = [str(getattr(r, "bucket", "")) for r in top]
    local_x = [_pct(getattr(r, "local_xirr", 0.0)) for r in top]
    base_x = [_pct(getattr(r, "base_xirr", 0.0)) for r in top]
    fx_imp = [_pct(getattr(r, "fx_xirr_impact", 0.0)) for r in top]
    x_ticks = numeric_ticks([*local_x, *base_x, *fx_imp], suffix="%")
    layout = studio_plotly_layout(
        height=340,
        barmode="group",
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )
    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": local_x,
                "name": "Local XIRR %",
                "orientation": "h",
                "marker": {"color": "#A78BFA"},
            },
            {
                "type": "bar",
                "y": labels,
                "x": base_x,
                "name": "Base XIRR %",
                "orientation": "h",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "bar",
                "y": labels,
                "x": fx_imp,
                "name": "FX Impact %",
                "orientation": "h",
                "marker": {"color": "#FBBF24"},
            },
        ],
        "layout": layout,
    }


def build_inv_perf_concentration_figure(
    concentration: Any,
) -> dict[str, Any] | None:
    """Build Top 1 / Top 5 / Top 10 Concentration Ladder bar chart."""
    t1 = getattr(concentration, "top1_weight", None)
    t5 = getattr(concentration, "top5_weight", None)
    t10 = getattr(concentration, "top10_weight", None)
    if t1 is None and t5 is None and t10 is None:
        return None
    labels = ["Top 1 Holding", "Top 5 Holdings", "Top 10 Holdings"]
    vals = [_pct(t1), _pct(t5), _pct(t10)]
    y_ticks = numeric_ticks(vals, suffix="%")
    layout = studio_plotly_layout(height=340, y_ticks=y_ticks, x_axis_type="category")
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "bar",
                "x": labels,
                "y": vals,
                "marker": {"color": ["#38BDF8", "#A78BFA", "#34D399"]},
                "hovertemplate": "%{x}: %{y:.2f}%<extra></extra>",
            }
        ],
        "layout": layout,
    }


def build_inv_perf_alpha_trend_figure(
    history: Sequence[Any],
) -> dict[str, Any] | None:
    """Build Active Return (Portfolio XIRR - Benchmark XIRR) zero-baseline area chart."""
    pts = [p for p in history if getattr(p, "active_return", None) is not None]
    if not pts:
        return None
    dates = [str(getattr(p, "closing_date", "")) for p in pts]
    alpha = [_pct(getattr(p, "active_return", 0.0)) for p in pts]
    y_ticks = numeric_ticks(alpha, suffix="%")
    layout = studio_plotly_layout(
        height=340,
        y_ticks=y_ticks,
        x_axis_type="date" if len(pts) > 1 else "category",
        date_tick_format="%d %b",
    )
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "scatter" if len(pts) > 1 else "bar",
                "mode": "lines+markers" if len(pts) > 1 else None,
                "fill": "tozeroy" if len(pts) > 1 else None,
                "x": dates,
                "y": alpha,
                "line": {"color": "#34D399", "width": 2.5},
                "marker": {"color": ["#34D399" if v >= 0 else "#F87171" for v in alpha]},
                "hovertemplate": "%{x}<br>Active Return: %{y:.2f} pp<extra></extra>",
            }
        ],
        "layout": layout,
    }


def build_inv_perf_risk_return_quadrant_figure(
    isin_rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build XIRR % vs Max Drawdown % bubble chart across ISINs."""
    pts = [
        r
        for r in isin_rows
        if getattr(r, "xirr", None) is not None and getattr(r, "max_drawdown", None) is not None
    ]
    if not pts:
        return None
    x_vals = [_pct(getattr(r, "max_drawdown", 0.0)) for r in pts]
    y_vals = [_pct(getattr(r, "xirr", 0.0)) for r in pts]
    cur_vals = [max(float(getattr(r, "current_value", 0.0)), 1.0) for r in pts]
    max_cv = max(cur_vals)
    sizes = [max(10.0, min(36.0, (cv / max_cv) * 36.0)) for cv in cur_vals]
    labels = [str(getattr(r, "label", ""))[:28] for r in pts]
    layout = studio_plotly_layout(
        height=340,
        y_ticks=numeric_ticks(y_vals, suffix="%"),
        x_currency_ticks=numeric_ticks(x_vals, suffix="%"),
        x_axis_type="linear",
    )
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "markers",
                "x": x_vals,
                "y": y_vals,
                "marker": {
                    "size": sizes,
                    "color": y_vals,
                    "colorscale": [[0.0, "#F87171"], [0.5, "#FBBF24"], [1.0, "#34D399"]],
                    "opacity": 0.85,
                    "line": {"color": "#0F172A", "width": 1},
                },
                "hovertemplate": "%{customdata[0]}<br>Max DD: %{x:.2f}% | XIRR: %{y:.2f}%<br>Value: %{customdata[1]}<extra></extra>",
                "customdata": [
                    [lbl, format_currency(cv, currency_id)]
                    for lbl, cv in zip(labels, cur_vals, strict=True)
                ],
            }
        ],
        "layout": layout,
    }


def build_lot_holding_type_split_figure(
    summary: Any,
    currency_id: str,
) -> dict[str, Any] | None:
    """Build LTCG vs STCG Market Value bar chart."""
    ltcg = float(getattr(summary, "ltcg_value", 0.0) or 0.0)
    stcg = float(getattr(summary, "stcg_value", 0.0) or 0.0)
    if ltcg == 0.0 and stcg == 0.0:
        return None
    labels = ["LTCG", "STCG"]
    vals = [ltcg, stcg]
    counts = [int(getattr(summary, "ltcg_lots", 0)), int(getattr(summary, "stcg_lots", 0))]
    y_ticks = currency_ticks(vals, currency_id, include_zero=True)
    layout = studio_plotly_layout(height=340, y_ticks=y_ticks, x_axis_type="category")
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "bar",
                "x": labels,
                "y": vals,
                "marker": {"color": ["#34D399", "#38BDF8"]},
                "hovertemplate": "%{x}<br>Market Value: %{customdata[0]} (%{customdata[1]} lots)<extra></extra>",
                "customdata": [
                    [format_currency(v, currency_id), str(c)]
                    for v, c in zip(vals, counts, strict=True)
                ],
            }
        ],
        "layout": layout,
    }


def build_lot_harvest_rec_figure(
    chart_rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Market Value grouped by Harvest_Recommendation."""
    if not chart_rows:
        return None
    buckets: dict[str, float] = {}
    for r in chart_rows:
        rec = str(getattr(r, "harvest_recommendation", "HOLD") or "HOLD")
        buckets[rec] = buckets.get(rec, 0.0) + float(getattr(r, "close_value", 0.0) or 0.0)
    labels = list(buckets.keys())
    vals = [buckets[k] for k in labels]
    x_ticks = currency_ticks(vals, currency_id, include_zero=True)
    layout = studio_plotly_layout(height=340, horizontal_bars=True, x_currency_ticks=x_ticks)
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": vals,
                "orientation": "h",
                "marker": {"color": ["#38BDF8", "#F87171", "#FBBF24", "#34D399"][: len(labels)]},
                "hovertemplate": "%{y}<br>Market Value: %{customdata}<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in vals],
            }
        ],
        "layout": layout,
    }


def build_lot_days_to_ltcg_figure(
    chart_rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build horizontal timeline/lollipop showing when soonest STCG lots mature into LTCG."""
    stcg = [
        r
        for r in chart_rows
        if str(getattr(r, "holding_type", "")) == "STCG"
        and getattr(r, "days_to_ltcg", None) is not None
    ]
    if not stcg:
        return None
    stcg.sort(key=lambda r: int(getattr(r, "days_to_ltcg", 0) or 0))
    # Cap to 15 soonest-maturing lots so labels stay legible; reverse so soonest sits at top
    top = list(reversed(stcg[:15]))
    labels: list[str] = []
    days: list[int] = []
    vals: list[float] = []
    hover_rows: list[dict[str, str]] = []
    for idx, r in enumerate(top):
        name = str(getattr(r, "instrument_name", "") or getattr(r, "isin", "") or f"Lot {idx + 1}")
        isin = str(getattr(r, "isin", "") or "")
        short = f"{name[:22]}…" if len(name) > 23 else name
        d = int(getattr(r, "days_to_ltcg", 0) or 0)
        val = float(getattr(r, "close_value", 0.0) or 0.0)
        upl = getattr(r, "unrealized_pl", None)
        labels.append(f"{short} ({d}d)")
        days.append(d)
        vals.append(val)
        hover_rows.append(
            {
                "name": name,
                "isin": isin or "—",
                "days": f"{d}d",
                "value": format_currency(val, currency_id, compact=True),
                "upl": (
                    format_currency(float(upl), currency_id, compact=True, signed=True)
                    if upl is not None
                    else "—"
                ),
                "cls": str(getattr(r, "holding_type", "STCG")),
            }
        )
    max_val = max(vals, default=1.0) or 1.0
    sizes = [round(8.0 + (max(0.0, v) / max_val) * 10.0, 1) for v in vals]
    stem_x: list[int | None] = []
    stem_y: list[str | None] = []
    for lbl, d in zip(labels, days, strict=True):
        stem_x.extend([0, d, None])
        stem_y.extend([lbl, lbl, None])
    x_ticks = numeric_ticks([0.0, *[float(d) for d in days]], suffix="d")
    layout = studio_plotly_layout(height=360, horizontal_bars=True, x_currency_ticks=x_ticks)
    layout["yaxis"]["showgrid"] = True
    layout["yaxis"]["gridcolor"] = "rgba(148, 163, 184, 0.10)"
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines",
                "name": "Days Remaining",
                "x": stem_x,
                "y": stem_y,
                "hoverinfo": "skip",
                "showlegend": False,
                "line": {"color": "rgba(167, 139, 250, 0.55)", "width": 2.5},
            },
            {
                "type": "scatter",
                "mode": "markers",
                "name": "STCG Lot",
                "x": days,
                "y": labels,
                "customdata": hover_rows,
                "marker": {
                    "color": "#A78BFA",
                    "size": sizes,
                    "symbol": "circle",
                    "line": {"color": "#0F172A", "width": 1.2},
                },
                "hovertemplate": (
                    "<b>%{customdata.name}</b> (%{customdata.isin})<br>"
                    "Days to LTCG: <b>%{customdata.days}</b><br>"
                    "Market Value: %{customdata.value}<br>"
                    "Unrealized P&L: %{customdata.upl}<br>"
                    "Tax Class: %{customdata.cls}<extra></extra>"
                ),
            },
        ],
        "layout": layout,
    }


def build_lot_alpha_scatter_figure(
    chart_rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Lot Age_Days vs Lot_Alpha bubble chart."""
    pts = [
        r
        for r in chart_rows
        if getattr(r, "age_days", None) is not None
        and (getattr(r, "lot_alpha", None) is not None or getattr(r, "xirr", None) is not None)
    ]
    if not pts:
        return None
    x_vals = [float(getattr(r, "age_days", 0) or 0) for r in pts]
    y_vals = [
        _pct(
            getattr(r, "lot_alpha", None)
            if getattr(r, "lot_alpha", None) is not None
            else getattr(r, "xirr", 0.0)
        )
        for r in pts
    ]
    vals = [max(float(getattr(r, "close_value", 0.0) or 0.0), 1.0) for r in pts]
    max_v = max(vals)
    sizes = [max(8.0, min(30.0, (v / max_v) * 30.0)) for v in vals]
    colors = [
        "#34D399" if str(getattr(r, "holding_type", "")) == "LTCG" else "#38BDF8" for r in pts
    ]
    names = [str(getattr(r, "instrument_name", "") or getattr(r, "lot_id", ""))[:26] for r in pts]
    layout = studio_plotly_layout(
        height=340,
        y_ticks=numeric_ticks(y_vals, suffix="%"),
        x_currency_ticks=numeric_ticks(x_vals, suffix="d"),
        x_axis_type="linear",
    )
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "markers",
                "x": x_vals,
                "y": y_vals,
                "marker": {"size": sizes, "color": colors, "opacity": 0.8},
                "hovertemplate": "%{customdata[0]}<br>Age: %{x:.0f}d | Lot Alpha: %{y:+.2f}%<br>Value: %{customdata[1]}<extra></extra>",
                "customdata": [
                    [n, format_currency(v, currency_id)] for n, v in zip(names, vals, strict=True)
                ],
            }
        ],
        "layout": layout,
    }


def build_lot_pre_vs_after_tax_figure(
    chart_rows: Sequence[Any],
    currency_id: str,
    *,
    limit: int = 10,
) -> dict[str, Any] | None:
    """Build grouped bars comparing Pre-Tax P/L vs After-Tax P/L on top lots."""
    pts = [r for r in chart_rows if getattr(r, "after_tax_pl", None) is not None][:limit]
    if not pts:
        return None
    pts = list(reversed(pts))
    labels = [str(getattr(r, "instrument_name", "") or getattr(r, "lot_id", ""))[:26] for r in pts]
    pre = [float(getattr(r, "unrealized_pl", 0.0) or 0.0) for r in pts]
    post = [float(getattr(r, "after_tax_pl", 0.0) or 0.0) for r in pts]
    x_ticks = currency_ticks([*pre, *post], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, barmode="group", horizontal_bars=True, x_currency_ticks=x_ticks
    )
    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": pre,
                "name": "Pre-Tax P/L",
                "orientation": "h",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "bar",
                "y": labels,
                "x": post,
                "name": "After-Tax P/L",
                "orientation": "h",
                "marker": {"color": "#34D399"},
            },
        ],
        "layout": layout,
    }


def build_lot_gain_loss_by_class_figure(
    chart_rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Gain vs Loss P/L grouped by Instrument Class."""
    if not chart_rows:
        return None
    gains: dict[str, float] = {}
    losses: dict[str, float] = {}
    for r in chart_rows:
        cls = str(getattr(r, "instrument_class", "Unclassified") or "Unclassified")
        pl = float(getattr(r, "unrealized_pl", 0.0) or 0.0)
        if pl >= 0:
            gains[cls] = gains.get(cls, 0.0) + pl
        else:
            losses[cls] = losses.get(cls, 0.0) + pl
    classes = sorted(set(gains.keys()) | set(losses.keys()))
    g_vals = [gains.get(c, 0.0) for c in classes]
    l_vals = [losses.get(c, 0.0) for c in classes]
    y_ticks = currency_ticks([*g_vals, *l_vals], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, barmode="relative", y_ticks=y_ticks, x_axis_type="category"
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": classes,
                "y": g_vals,
                "name": "Unrealized Gain",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "x": classes,
                "y": l_vals,
                "name": "Unrealized Loss",
                "marker": {"color": "#F87171"},
            },
        ],
        "layout": layout,
    }


def build_inv_ltcg_maturity_ladder_figure(
    snapshot: Any,
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Portfolio LTCG Maturity Ladder (30D / 90D / 180D / 365D / Mature)."""
    buckets = ["0–30 Days", "31–90 Days", "91–180 Days", "181–365 Days", "LTCG Mature"]
    raw = [
        float(getattr(snapshot, "ltcg_maturing_30d", None) or 0.0),
        float(getattr(snapshot, "ltcg_maturing_90d", None) or 0.0),
        float(getattr(snapshot, "ltcg_maturing_180d", None) or 0.0),
        float(getattr(snapshot, "ltcg_maturing_365d", None) or 0.0),
        float(getattr(snapshot, "ltcg_mature_value", None) or 0.0),
    ]
    if not any(v > 0 for v in raw):
        return None
    colors = ["#FBBF24", "#F59E0B", "#60A5FA", "#38BDF8", "#10B981"]
    return {
        "data": [
            {
                "type": "bar",
                "x": buckets,
                "y": raw,
                "marker": {"color": colors},
                "customdata": [format_currency(v, currency_id, compact=True) for v in raw],
                "hovertemplate": "%{x}<br>Value: <b>%{customdata}</b><extra></extra>",
            }
        ],
        "layout": studio_plotly_layout(
            height=340,
            y_ticks=currency_ticks(raw, currency_id, include_zero=True),
            x_axis_type="category",
        ),
    }


def build_inv_tax_if_sold_figure(
    snapshot: Any,
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Portfolio-wide Estimated Liquidation Tax breakdown (LTCG vs STCG vs Total)."""
    ltcg = getattr(snapshot, "ltcg_tax_if_sold", None)
    stcg = getattr(snapshot, "stcg_tax_if_sold", None)
    total = getattr(snapshot, "total_tax_if_sold", None)
    if ltcg is None and stcg is None and total is None:
        return None
    if total is None and ltcg is not None and stcg is not None:
        total = float(ltcg) + float(stcg)
    pairs: list[tuple[str, float, str]] = []
    if ltcg is not None:
        pairs.append(("LTCG Tax If Sold", float(ltcg), "#38BDF8"))
    if stcg is not None:
        pairs.append(("STCG Tax If Sold", float(stcg), "#F59E0B"))
    if total is not None:
        pairs.append(("Indicative Total Tax", float(total), "#EF4444"))
    if not pairs or all(v == 0.0 for _, v, _ in pairs):
        return None
    labels = [p[0] for p in pairs]
    vals = [p[1] for p in pairs]
    colors = [p[2] for p in pairs]
    return {
        "data": [
            {
                "type": "bar",
                "x": labels,
                "y": vals,
                "marker": {"color": colors},
                "customdata": [format_currency(v, currency_id, compact=True) for v in vals],
                "hovertemplate": "%{x}<br>Est. Tax: <b>%{customdata}</b><extra></extra>",
            }
        ],
        "layout": studio_plotly_layout(
            height=340,
            y_ticks=currency_ticks(vals, currency_id, include_zero=True),
            x_axis_type="category",
        ),
    }


def build_inv_currency_sector_sunburst_figure(
    holdings: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build multi-ring Sunburst: Portfolio -> Currency (INR/USD) -> Class -> Sector."""
    pos = [h for h in holdings if float(getattr(h, "market_value", 0.0) or 0.0) > 0]
    if not pos:
        return None
    total = sum(float(getattr(h, "market_value", 0.0) or 0.0) for h in pos)
    if total <= 0:
        return None
    curr_map: dict[str, float] = {}
    cls_map: dict[tuple[str, str], float] = {}
    sec_map: dict[tuple[str, str, str], float] = {}
    for h in pos:
        mv = float(getattr(h, "market_value", 0.0) or 0.0)
        curr = str(getattr(h, "currency_id", None) or currency_id)
        cls = str(getattr(h, "instrument_class", None) or "Unclassified")
        sec = str(getattr(h, "sector", None) or "General")
        curr_map[curr] = curr_map.get(curr, 0.0) + mv
        cls_map[(curr, cls)] = cls_map.get((curr, cls), 0.0) + mv
        sec_map[(curr, cls, sec)] = sec_map.get((curr, cls, sec), 0.0) + mv

    nodes: list[SunburstNode] = [
        SunburstNode("root", "Portfolio", "", total, share_pct=1.0, color="#1E293B")
    ]
    for curr, cval in sorted(curr_map.items(), key=lambda x: x[1], reverse=True):
        c_col = "#2DD4BF" if "USD" in curr else "#38BDF8"
        nodes.append(
            SunburstNode(f"c:{curr}", curr, "root", cval, share_pct=cval / total, color=c_col)
        )
    for (curr, cls), kval in cls_map.items():
        nodes.append(
            SunburstNode(f"k:{curr}:{cls}", cls, f"c:{curr}", kval, share_pct=kval / total)
        )
    for (curr, cls, sec), sval in sec_map.items():
        nodes.append(
            SunburstNode(
                f"s:{curr}:{cls}:{sec}",
                sec,
                f"k:{curr}:{cls}",
                sval,
                share_pct=sval / total,
            )
        )
    return build_sunburst_figure(nodes, currency_id=currency_id, height=360)


def build_lot_harvest_priority_quadrant_figure(
    chart_rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Tax Harvesting Priority Quadrant: Days to LTCG vs Unrealized P/L %."""
    pts: list[QuadrantPoint] = []
    for r in chart_rows:
        mv = float(getattr(r, "close_value", 0.0) or 0.0)
        cost = float(getattr(r, "buy_value", 0.0) or 0.0)
        pl = float(getattr(r, "unrealized_pl", 0.0) or 0.0)
        if mv <= 0 or cost <= 0:
            continue
        pl_pct = max(-100.0, min(250.0, (pl / cost) * 100.0))
        d_ltcg = float(getattr(r, "days_to_ltcg", 0) or 0)
        ht = str(getattr(r, "holding_type", "STCG") or "STCG")
        tax = float(getattr(r, "tax_if_sold", 0.0) or 0.0)
        name = str(getattr(r, "instrument_name", "") or getattr(r, "lot_id", ""))[:28]
        pts.append(
            QuadrantPoint(
                label=name,
                x=d_ltcg,
                y=pl_pct,
                size_value=mv,
                group=ht,
                color="#34D399" if ht == "LTCG" else "#38BDF8",
                hover_detail=(
                    f"Value: {format_currency(mv, currency_id, compact=True)} | "
                    f"P/L: {format_currency(pl, currency_id, compact=True, signed=True)} ({pl_pct:+.1f}%) | "
                    f"Tax If Sold: {format_currency(tax, currency_id, compact=True)}"
                ),
                key=str(getattr(r, "lot_id", name)),
            )
        )
    if not pts:
        return None
    return build_quadrant_scatter_figure(
        pts,
        x_title="Days to LTCG (0 = Mature)",
        y_title="Unrealized P/L (%)",
        x_ref=90.0,
        y_ref=0.0,
        x_suffix="d",
        y_suffix="%",
        height=350,
    )


def build_inv_alpha_gauge_figure(snapshot: Any) -> dict[str, Any] | None:
    """Build Portfolio XIRR % vs Benchmark XIRR % radial gauge."""
    xirr = getattr(snapshot, "portfolio_xirr", None)
    bm = getattr(snapshot, "benchmark_xirr", None)
    if xirr is None or bm is None:
        for kpi in getattr(snapshot, "kpis", ()):
            kid = str(getattr(kpi, "kpi_id", "")).lower()
            if "xirr" in kid:
                if xirr is None and getattr(kpi, "value", None) is not None:
                    xirr = kpi.value
                if bm is None:
                    for br in getattr(kpi, "breakups", ()):
                        lbl = str(getattr(br, "label", "")).lower()
                        if ("bm" in lbl or "bench" in lbl) and br.value is not None:
                            bm = br.value
                            break
                break
    if xirr is None or bm is None:
        rows = getattr(snapshot, "holdings", ()) or getattr(snapshot, "class_allocation", ())
        wx_sum, wx_wt = 0.0, 0.0
        wb_sum, wb_wt = 0.0, 0.0
        for r in rows:
            mv = max(
                0.0, float(getattr(r, "market_value", getattr(r, "current_value", 0.0)) or 0.0)
            )
            rx = getattr(r, "xirr", None)
            rb = getattr(r, "bm_xirr", None)
            if mv > 0 and rx is not None:
                wx_sum += mv * float(rx)
                wx_wt += mv
            if mv > 0 and rb is not None:
                wb_sum += mv * float(rb)
                wb_wt += mv
        if xirr is None and wx_wt > 0:
            xirr = wx_sum / wx_wt
        if bm is None and wb_wt > 0:
            bm = wb_sum / wb_wt
    if xirr is None:
        return None
    x_pct = _pct(xirr)
    bm_pct = _pct(bm) if bm is not None else None
    ref_max = max(abs(x_pct), abs(bm_pct)) if bm_pct is not None else abs(x_pct)
    max_v = max(25.0, round(ref_max * 1.3, 0))
    if bm_pct is not None:
        steps = (
            (0.0, max(0.0, bm_pct * 0.7), "rgba(248, 113, 113, 0.20)"),
            (max(0.0, bm_pct * 0.7), bm_pct, "rgba(251, 191, 36, 0.20)"),
            (bm_pct, max_v, "rgba(52, 211, 153, 0.22)"),
        )
        title_txt = f"Portfolio XIRR vs Benchmark ({bm_pct:.1f}%)"
        hover_txt = (
            f"Portfolio XIRR ({x_pct:.1f}%) vs Benchmark XIRR ({bm_pct:.1f}%) "
            f"= Alpha {x_pct - bm_pct:+.1f}%"
        )
        bar_col = "#34D399" if x_pct >= bm_pct else "#FBBF24"
    else:
        steps = (
            (0.0, max_v * 0.4, "rgba(248, 113, 113, 0.20)"),
            (max_v * 0.4, max_v * 0.7, "rgba(251, 191, 36, 0.20)"),
            (max_v * 0.7, max_v, "rgba(52, 211, 153, 0.22)"),
        )
        title_txt = "Portfolio XIRR (No Benchmark)"
        hover_txt = f"Portfolio XIRR: {x_pct:.1f}% (Benchmark XIRR unavailable for this slice)"
        bar_col = "#38BDF8"
    return build_gauge_bullet_figure(
        x_pct,
        title=title_txt,
        max_value=max_v,
        target_value=bm_pct,
        suffix="%",
        steps=steps,
        bar_color=bar_col,
        hover_summary=hover_txt,
        height=320,
    )


def build_lot_ltcg_gauge_figure(summary: Any) -> dict[str, Any] | None:
    """Build % of Lot Market Value in LTCG-Mature status radial gauge."""
    if summary is None:
        return None
    ltcg = float(getattr(summary, "ltcg_value", 0.0) or 0.0)
    stcg = float(getattr(summary, "stcg_value", 0.0) or 0.0)
    tot = ltcg + stcg
    if tot <= 0:
        return None
    ltcg_pct = (ltcg / tot) * 100.0
    return build_gauge_bullet_figure(
        ltcg_pct,
        title="LTCG-Mature Portfolio Share %",
        max_value=100.0,
        target_value=70.0,
        suffix="%",
        bar_color="#34D399",
        hover_summary="Share of open lot market value that has crossed LTCG holding maturity (>=365d / >=730d).",
        height=320,
    )
