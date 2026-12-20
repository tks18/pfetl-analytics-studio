"""Dark-mode Plotly chart builders for Household Budget & Cashflow Analytics.

Owns
----
- Target vs Actual grouped bars, monthly budget variance trend, emergency runway trajectory,
  cashflow statement waterfall bridge, monthly activity stack, and health flag matrix.

Does not own
------------
- DuckDB queries or `analytics/` services.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from pfetl_analytics_studio.ui.charts import (
    WaterfallStep,
    build_heatmap_figure,
    build_waterfall_figure,
    chart_config,
    currency_ticks,
    numeric_ticks,
    studio_plotly_layout,
)
from pfetl_analytics_studio.ui.charts_diagrams import SankeyLink, SankeyNode, build_sankey_figure
from pfetl_analytics_studio.ui.formatting import format_currency
from pfetl_analytics_studio.ui.theme import StudioColor


def build_budget_target_vs_actual_figure(
    snapshot: Any,
) -> dict[str, Any] | None:
    """Build horizontal dumbbell chart comparing Budget Target vs Actual across buckets."""
    if getattr(snapshot, "state", "") != "ready" or not getattr(snapshot, "monthly_series", ()):
        return None
    buckets = ["Income", "Core Expense", "Non-Core Expense", "Investment", "Surplus Buffer"]
    targets = [
        float(snapshot.total_budget_income),
        float(snapshot.total_budget_core),
        float(snapshot.total_budget_non_core),
        float(snapshot.total_budget_investment),
        float(getattr(snapshot, "total_budget_buffer", 0.0)),
    ]
    actuals = [
        float(snapshot.total_actual_income),
        float(snapshot.total_actual_core),
        float(snapshot.total_actual_non_core),
        float(snapshot.total_actual_investment),
        float(getattr(snapshot, "total_actual_savings", 0.0)),
    ]
    if not any(abs(v) > 0 for v in (*targets, *actuals)):
        return None

    cid = str(snapshot.currency_id)
    higher_is_good = (True, False, False, True, True)
    # Reverse for top-down reading order matching the original bucket list
    ord_buckets = list(reversed(buckets))
    ord_targets = list(reversed(targets))
    ord_actuals = list(reversed(actuals))
    ord_good_up = list(reversed(higher_is_good))
    actual_colors = [
        (
            StudioColor.SUCCESS.value
            if (act >= tgt if good_up else act <= tgt)
            else StudioColor.WARNING.value
        )
        for act, tgt, good_up in zip(ord_actuals, ord_targets, ord_good_up, strict=True)
    ]
    actual_hovers = [
        (
            f"{format_currency(act, cid, compact=True)} "
            f"({format_currency(act - tgt, cid, compact=True, signed=True)} vs Target)"
        )
        for act, tgt in zip(ord_actuals, ord_targets, strict=True)
    ]
    conn_x: list[float | None] = []
    conn_y: list[str | None] = []
    for lbl, tgt, act in zip(ord_buckets, ord_targets, ord_actuals, strict=True):
        conn_x.extend([tgt, act, None])
        conn_y.extend([lbl, lbl, None])
    text_actual = [
        (
            f" {format_currency(act, cid, compact=True)}"
            f" ({format_currency(act - tgt, cid, compact=True, signed=True)})"
        )
        for tgt, act in zip(ord_targets, ord_actuals, strict=True)
    ]
    all_x = [*ord_targets, *ord_actuals]
    x_min = min(all_x, default=0.0)
    x_max = max(all_x, default=0.0)
    span = max(x_max - x_min, 1.0)
    layout = studio_plotly_layout(
        height=340,
        horizontal_bars=True,
        x_currency_ticks=currency_ticks(all_x, cid, include_zero=True),
    )
    layout["yaxis"]["showgrid"] = True
    layout["yaxis"]["gridcolor"] = "rgba(148, 163, 184, 0.10)"
    layout["xaxis"]["zeroline"] = True
    layout["xaxis"]["zerolinecolor"] = "rgba(148, 163, 184, 0.45)"
    layout["xaxis"]["range"] = [min(0.0, x_min) - span * 0.04, x_max + span * 0.28]
    layout["margin"]["r"] = 100
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines",
                "name": "Variance",
                "x": conn_x,
                "y": conn_y,
                "hoverinfo": "skip",
                "showlegend": False,
                "line": {"color": "rgba(148, 163, 184, 0.70)", "width": 4},
            },
            {
                "type": "scatter",
                "mode": "markers",
                "name": "Budget Target",
                "x": ord_targets,
                "y": ord_buckets,
                "customdata": [format_currency(v, cid, compact=True) for v in ord_targets],
                "hovertemplate": "%{y}<br>Target: <b>%{customdata}</b><extra></extra>",
                "marker": {
                    "color": "#0F172A",
                    "size": 10,
                    "symbol": "circle",
                    "line": {"color": StudioColor.DIM.value, "width": 2},
                },
            },
            {
                "type": "scatter",
                "mode": "markers+text",
                "name": "Actual (Green = On Target)",
                "x": ord_actuals,
                "y": ord_buckets,
                "text": text_actual,
                "textposition": "middle right",
                "textfont": {"size": 10, "color": "#CBD5E1"},
                "cliponaxis": False,
                "customdata": actual_hovers,
                "hovertemplate": "%{y}<br>Actual: <b>%{customdata}</b><extra></extra>",
                "marker": {
                    "color": actual_colors,
                    "size": 12,
                    "symbol": "circle",
                    "line": {"color": "#0F172A", "width": 1.2},
                },
            },
        ],
        "layout": layout,
        "config": chart_config("cockpit"),
    }


def build_budget_allocation_trend_figure(
    series: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build monthly Core, Non-Core, and Investment actuals vs budget target lines."""
    if not series:
        return None
    dates = [p.month_end.isoformat() for p in series]
    act_core = [round(float(p.actual_core or 0.0), 2) for p in series]
    act_nc = [round(float(p.actual_non_core or 0.0), 2) for p in series]
    act_inv = [round(float(p.actual_investment or 0.0), 2) for p in series]
    bud_core = [
        round(float(p.budget_core), 2) if p.budget_core is not None else None for p in series
    ]
    bud_inv = [
        round(float(p.budget_investment), 2) if p.budget_investment is not None else None
        for p in series
    ]

    all_vals: list[float] = [
        c + nc + inv for c, nc, inv in zip(act_core, act_nc, act_inv, strict=True)
    ]
    all_vals.extend(v for v in bud_core if v is not None)
    all_vals.extend(v for v in bud_inv if v is not None)

    traces: list[dict[str, Any]] = [
        {
            "type": "bar",
            "name": "Actual Core",
            "x": dates,
            "y": act_core,
            "customdata": [format_currency(v, currency_id, compact=True) for v in act_core],
            "hovertemplate": "Core: <b>%{customdata}</b><extra></extra>",
            "marker": {"color": "#60A5FA"},
        },
        {
            "type": "bar",
            "name": "Actual Non-Core",
            "x": dates,
            "y": act_nc,
            "customdata": [format_currency(v, currency_id, compact=True) for v in act_nc],
            "hovertemplate": "Non-Core: <b>%{customdata}</b><extra></extra>",
            "marker": {"color": "#FBBF24"},
        },
        {
            "type": "bar",
            "name": "Actual Investment",
            "x": dates,
            "y": act_inv,
            "customdata": [format_currency(v, currency_id, compact=True) for v in act_inv],
            "hovertemplate": "Investment: <b>%{customdata}</b><extra></extra>",
            "marker": {"color": "#34D399"},
        },
    ]
    if any(v is not None for v in bud_core):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Core Target",
                "x": dates,
                "y": bud_core,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in bud_core
                ],
                "hovertemplate": "Core Target: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#F87171", "width": 2, "dash": "dash"},
            }
        )
    if any(v is not None for v in bud_inv):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Investment Target",
                "x": dates,
                "y": bud_inv,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in bud_inv
                ],
                "hovertemplate": "Investment Target: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#2DD4BF", "width": 2, "dash": "dot"},
            }
        )
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(all_vals, currency_id, include_zero=True),
            barmode="stack",
        ),
        "config": chart_config("cockpit"),
    }


def build_emergency_runway_figure(
    series: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Emergency Fund Reserve vs Target chart with Runway Months secondary axis."""
    pts = [
        p
        for p in series
        if p.emergency_actual is not None
        or p.emergency_gap is not None
        or p.emergency_target is not None
        or p.runway_months is not None
    ]
    if not pts:
        return None
    dates = [p.month_end.isoformat() for p in pts]
    has_actual = any(p.emergency_actual is not None for p in pts)
    bar_vals = [
        round(float(p.emergency_actual if has_actual else (p.emergency_gap or 0.0)), 2) for p in pts
    ]
    bar_name = "Emergency Actual" if has_actual else "Emergency Fund Gap"
    targets = [
        round(float(p.emergency_target), 2) if p.emergency_target is not None else None for p in pts
    ]
    runways = [
        round(float(p.runway_months), 2) if p.runway_months is not None else None for p in pts
    ]

    all_curr: list[float] = [*bar_vals, *(v for v in targets if v is not None)]
    traces: list[dict[str, Any]] = [
        {
            "type": "bar",
            "name": bar_name,
            "x": dates,
            "y": bar_vals,
            "customdata": [format_currency(v, currency_id, compact=True) for v in bar_vals],
            "hovertemplate": f"{bar_name}: <b>%{{customdata}}</b><extra></extra>",
            "marker": {"color": "#38BDF8" if has_actual else "#F59E0B"},
        }
    ]
    if any(v is not None for v in targets):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "name": "Emergency Target",
                "x": dates,
                "y": targets,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in targets
                ],
                "hovertemplate": "Emergency Target: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#FBBF24", "width": 2, "dash": "dash"},
            }
        )
    if any(v is not None for v in runways):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Runway (Months)",
                "x": dates,
                "y": runways,
                "yaxis": "y2",
                "customdata": [f"{v:.1f} mos" if v is not None else "—" for v in runways],
                "hovertemplate": "Runway: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#34D399", "width": 2.4},
            }
        )
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(all_curr, currency_id, include_zero=True),
            y2_ticks=numeric_ticks(runways, suffix=" mos")
            if any(v is not None for v in runways)
            else None,
        ),
        "config": chart_config("cockpit"),
    }


def build_cashflow_waterfall_figure(snapshot: Any) -> dict[str, Any] | None:
    """Build Opening Cash → Operating/Investing/Financing/Unreconciled → Closing Cash bridge."""
    if getattr(snapshot, "state", "") != "ready" or not getattr(snapshot, "monthly_series", ()):
        return None
    steps = [
        WaterfallStep("Opening Cash", float(snapshot.opening_cash), measure="absolute"),
        WaterfallStep("Operating", float(snapshot.net_operating), measure="relative"),
        WaterfallStep("Investing", float(snapshot.net_investing), measure="relative"),
        WaterfallStep("Financing", float(snapshot.net_financing), measure="relative"),
        WaterfallStep("Transfers", float(snapshot.net_transfers), measure="relative"),
        WaterfallStep("Unreconciled", float(snapshot.unreconciled_difference), measure="relative"),
        WaterfallStep("Closing Cash", float(snapshot.closing_cash), measure="total"),
    ]
    return build_waterfall_figure(steps, currency_id=str(snapshot.currency_id))


def build_cashflow_activity_trend_figure(
    series: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build monthly Operating, Investing, Financing, and Internal Transfers grouped bars."""
    if not series:
        return None
    dates = [p.month_end.isoformat() for p in series]
    op_vals = [round(float(p.net_operating), 2) for p in series]
    inv_vals = [round(float(p.net_investing), 2) for p in series]
    fin_vals = [round(float(p.net_financing), 2) for p in series]
    tr_vals = [round(float(p.net_transfers), 2) for p in series]

    all_vals = [*op_vals, *inv_vals, *fin_vals, *tr_vals]
    return {
        "data": [
            {
                "type": "bar",
                "name": "Operating",
                "x": dates,
                "y": op_vals,
                "customdata": [
                    {
                        "key": "Operating",
                        "disp": format_currency(v, currency_id, compact=True, signed=True),
                    }
                    for v in op_vals
                ],
                "hovertemplate": "Operating: <b>%{customdata.disp}</b><extra></extra>",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "name": "Investing",
                "x": dates,
                "y": inv_vals,
                "customdata": [
                    {
                        "key": "Investing",
                        "disp": format_currency(v, currency_id, compact=True, signed=True),
                    }
                    for v in inv_vals
                ],
                "hovertemplate": "Investing (Click to drill): <b>%{customdata.disp}</b><extra></extra>",
                "marker": {"color": "#60A5FA"},
            },
            {
                "type": "bar",
                "name": "Financing",
                "x": dates,
                "y": fin_vals,
                "customdata": [
                    {
                        "key": "Financing",
                        "disp": format_currency(v, currency_id, compact=True, signed=True),
                    }
                    for v in fin_vals
                ],
                "hovertemplate": "Financing (Click to drill): <b>%{customdata.disp}</b><extra></extra>",
                "marker": {"color": "#FBBF24"},
            },
            {
                "type": "bar",
                "name": "Internal Transfers",
                "x": dates,
                "y": tr_vals,
                "customdata": [
                    {
                        "key": "Internal Transfers",
                        "disp": format_currency(v, currency_id, compact=True, signed=True),
                    }
                    for v in tr_vals
                ],
                "hovertemplate": "Transfers (Click to drill): <b>%{customdata.disp}</b><extra></extra>",
                "marker": {"color": "#C084FC"},
            },
        ],
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(all_vals, currency_id, include_zero=True),
            barmode="group",
        ),
        "config": chart_config("cockpit"),
    }


def build_budget_health_heatmap_figure(
    budget_series: Sequence[Any],
    cashflow_series: Sequence[Any],
) -> dict[str, Any] | None:
    """Build Month × Health Flag matrix visualizing overspend, underfunding, and reconciliation."""
    if not budget_series and not cashflow_series:
        return None
    cf_by_ym = {c.year_month: c for c in cashflow_series}
    b_by_ym = {b.year_month: b for b in budget_series}
    months = sorted(set(b_by_ym) | set(cf_by_ym))
    if not months:
        return None

    flag_labels = [
        "Budget Healthy",
        "Core Overspent",
        "Non-Core Overspent",
        "Inv Underfunded",
        "Income Volatile",
        "Unreconciled Cash",
    ]
    z_matrix: list[list[float]] = []
    custom_text: list[list[str]] = []
    for label in flag_labels:
        row_vals: list[float] = []
        row_txt: list[str] = []
        for ym in months:
            b = b_by_ym.get(ym)
            c = cf_by_ym.get(ym)
            if label == "Budget Healthy":
                is_yes = bool(b and b.flags.is_budget_healthy)
                row_vals.append(1.0 if is_yes else 0.0)
                row_txt.append("Yes (Healthy)" if is_yes else "No (Flagged)")
            elif label == "Core Overspent":
                is_yes = bool(b and b.flags.is_core_overspent)
                row_vals.append(0.0 if is_yes else 1.0)
                row_txt.append("Yes (Overspent)" if is_yes else "No (Within Budget)")
            elif label == "Non-Core Overspent":
                is_yes = bool(b and b.flags.is_non_core_overspent)
                row_vals.append(0.0 if is_yes else 1.0)
                row_txt.append("Yes (Overspent)" if is_yes else "No (Within Budget)")
            elif label == "Inv Underfunded":
                is_yes = bool(b and b.flags.is_investment_underfunded)
                row_vals.append(0.0 if is_yes else 1.0)
                row_txt.append("Yes (Underfunded)" if is_yes else "No (Funded)")
            elif label == "Income Volatile":
                is_yes = bool(b and b.flags.is_income_volatile)
                row_vals.append(0.0 if is_yes else 1.0)
                row_txt.append("Yes (Volatile)" if is_yes else "No (Stable)")
            else:
                is_yes = bool(c and not c.is_reconciled)
                row_vals.append(0.0 if is_yes else 1.0)
                row_txt.append("Yes (Unreconciled)" if is_yes else "No (Reconciled)")
        z_matrix.append(row_vals)
        custom_text.append(row_txt)

    fig = build_heatmap_figure(
        months,
        flag_labels,
        z_matrix,
        is_currency=False,
    )
    if fig and fig.get("data"):
        fig["data"][0]["customdata"] = custom_text
        fig["data"][0]["colorscale"] = [
            [0.0, "rgba(248, 113, 113, 0.78)"],
            [1.0, "rgba(52, 211, 153, 0.78)"],
        ]
        fig["data"][0]["showscale"] = False
    return fig


def build_budget_flow_sankey_figure(snapshot: Any) -> dict[str, Any] | None:
    """Build Budget Allocation Sankey: Actual Income -> Core / Non-Core / Invested / Surplus."""
    if getattr(snapshot, "state", "") != "ready":
        return None
    inc = float(getattr(snapshot, "actual_income", 0.0) or 0.0)
    core = max(0.0, float(getattr(snapshot, "actual_core_expense", 0.0) or 0.0))
    noncore = max(0.0, float(getattr(snapshot, "actual_non_core_expense", 0.0) or 0.0))
    inv = max(0.0, float(getattr(snapshot, "actual_investment", 0.0) or 0.0))
    if inc <= 0 and (core + noncore + inv) <= 0:
        return None
    surplus = max(0.0, inc - core - noncore - inv)
    nodes = [
        SankeyNode("Actual Income", "#34D399"),
        SankeyNode("Core Essentials", "#F59E0B"),
        SankeyNode("Non-Core Lifestyle", "#F472B6"),
        SankeyNode("Net Investments", "#38BDF8"),
        SankeyNode("Unallocated Surplus", "#A78BFA"),
    ]
    links = [
        SankeyLink(0, 1, core, "rgba(245, 158, 11, 0.30)"),
        SankeyLink(0, 2, noncore, "rgba(244, 114, 182, 0.30)"),
        SankeyLink(0, 3, inv, "rgba(56, 189, 248, 0.30)"),
        SankeyLink(0, 4, surplus, "rgba(167, 139, 250, 0.30)"),
    ]
    return build_sankey_figure(
        nodes, links, currency_id=str(getattr(snapshot, "currency_id", "INR_INR")), height=320
    )
