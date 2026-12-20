"""Dark-mode Plotly chart builders for Wealth: Net Worth, Liquidity & Attribution.

Owns
----
- Book vs Market Net Worth, Net Worth Attribution Waterfall, Asset Group Treemap,
  Unrealized P&L & FX P&L Trend, Liquidity Runway vs Debt/Asset, and Asset Drawdown bars.

Does not own
------------
- DuckDB queries or `analytics/` services.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from pfetl_analytics_studio.ui.charts import (
    TreemapNode,
    WaterfallStep,
    build_treemap_figure,
    build_waterfall_figure,
    chart_config,
    currency_ticks,
    numeric_ticks,
    studio_plotly_layout,
)
from pfetl_analytics_studio.ui.charts_diagrams import (
    QuadrantPoint,
    SunburstNode,
    build_quadrant_scatter_figure,
    build_sunburst_figure,
)
from pfetl_analytics_studio.ui.formatting import format_currency
from pfetl_analytics_studio.ui.theme import StudioColor


def build_wealth_nw_comparison_figure(
    series: Sequence[Any],
    currency_id: str,
    *,
    comp_series: Sequence[Any] = (),
    comp_label: str = "Prior",
) -> dict[str, Any] | None:
    """Build Book vs Market Net Worth dual-line trajectory (with optional comparison overlay)."""
    pts = [p for p in series if p.book_net_worth is not None or p.market_net_worth is not None]
    if not pts:
        return None
    dates = [p.month_end.isoformat() for p in pts]
    book_vals = [
        round(float(p.book_net_worth), 2) if p.book_net_worth is not None else None for p in pts
    ]
    mkt_vals = [
        round(float(p.market_net_worth), 2) if p.market_net_worth is not None else None for p in pts
    ]
    comp_pts = [p for p in comp_series if p.market_net_worth is not None]
    comp_mkt: list[float | None] = []
    if comp_pts:
        offset = max(0, len(pts) - len(comp_pts))
        comp_mkt = [None] * offset + [
            round(float(p.market_net_worth), 2) for p in comp_pts[-len(pts) :]
        ]
    all_vals = [v for v in (*book_vals, *mkt_vals, *comp_mkt) if v is not None]
    traces: list[dict[str, Any]] = []
    if any(v is not None for v in mkt_vals):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Market Net Worth",
                "x": dates,
                "y": mkt_vals,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in mkt_vals
                ],
                "hovertemplate": "Market Net Worth: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#38BDF8", "width": 2.6},
            }
        )
    if any(v is not None for v in book_vals):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Book Net Worth",
                "x": dates,
                "y": book_vals,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in book_vals
                ],
                "hovertemplate": "Book Net Worth: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#CBD5E1", "width": 2.0, "dash": "dash"},
            }
        )
    if comp_mkt and any(v is not None for v in comp_mkt):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "name": f"Market NW ({comp_label})",
                "x": dates,
                "y": comp_mkt,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in comp_mkt
                ],
                "hovertemplate": f"Market NW ({comp_label}): <b>%{{customdata}}</b><extra></extra>",
                "line": {"color": "#F59E0B", "width": 1.8, "dash": "dot"},
            }
        )
    return {
        "data": traces,
        "layout": studio_plotly_layout(y_ticks=currency_ticks(all_vals, currency_id)),
        "config": chart_config("cockpit"),
    }


def build_wealth_currency_sunburst_figure(
    assets: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build multi-ring Sunburst: Gross Wealth -> Currency -> Liquid/Illiquid -> Asset Group."""
    pos = [
        a
        for a in assets
        if float(
            a.closing_balance_market if a.closing_balance_market is not None else a.closing_balance
        )
        > 0
    ]
    if not pos:
        return None
    total = sum(
        float(
            a.closing_balance_market if a.closing_balance_market is not None else a.closing_balance
        )
        for a in pos
    )
    if total <= 0:
        return None

    curr_totals: dict[str, float] = {}
    liq_totals: dict[tuple[str, str], float] = {}
    grp_totals: dict[tuple[str, str, str], float] = {}
    for a in pos:
        val = float(
            a.closing_balance_market if a.closing_balance_market is not None else a.closing_balance
        )
        curr = str(getattr(a, "currency_id", None) or currency_id)
        liq = "Liquid" if bool(getattr(a, "is_liquid", False)) else "Illiquid"
        grp = str(getattr(a, "asset_group", "Other"))
        curr_totals[curr] = curr_totals.get(curr, 0.0) + val
        liq_totals[(curr, liq)] = liq_totals.get((curr, liq), 0.0) + val
        grp_totals[(curr, liq, grp)] = grp_totals.get((curr, liq, grp), 0.0) + val

    nodes: list[SunburstNode] = [
        SunburstNode("root", "Gross Wealth", "", total, share_pct=1.0, color="#1E293B")
    ]
    for curr, cval in sorted(curr_totals.items(), key=lambda x: x[1], reverse=True):
        c_col = "#2DD4BF" if "USD" in curr else "#38BDF8"
        nodes.append(
            SunburstNode(f"c:{curr}", curr, "root", cval, share_pct=cval / total, color=c_col)
        )
    for (curr, liq), lval in liq_totals.items():
        l_col = "#34D399" if liq == "Liquid" else "#64748B"
        nodes.append(
            SunburstNode(
                f"l:{curr}:{liq}",
                liq,
                f"c:{curr}",
                lval,
                share_pct=lval / total,
                color=l_col,
            )
        )
    for (curr, liq, grp), gval in grp_totals.items():
        nodes.append(
            SunburstNode(
                f"g:{curr}:{liq}:{grp}",
                grp,
                f"l:{curr}:{liq}",
                gval,
                share_pct=gval / total,
            )
        )
    return build_sunburst_figure(nodes, currency_id=currency_id, height=360)


def build_wealth_organic_yield_quadrant_figure(
    assets: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Drawdown from Peak % vs Organic Yield % quadrant bubble chart."""
    pts: list[QuadrantPoint] = []
    for a in assets:
        oy = getattr(a, "organic_yield_pct", None)
        if oy is None:
            continue
        bal = abs(
            float(
                a.closing_balance_market
                if a.closing_balance_market is not None
                else a.closing_balance
            )
        )
        if bal <= 0.01:
            continue
        dd_pct = max(-100.0, min(0.0, float(getattr(a, "drawdown_from_peak", 0.0) or 0.0) * 100.0))
        oy_pct = max(-100.0, min(200.0, float(oy) * 100.0))
        is_liq = bool(getattr(a, "is_liquid", False))
        pts.append(
            QuadrantPoint(
                label=str(a.asset_name),
                x=dd_pct,
                y=oy_pct,
                size_value=bal,
                group="Liquid" if is_liq else "Illiquid",
                color="#38BDF8" if is_liq else "#A78BFA",
                hover_detail=(
                    f"Balance: {format_currency(bal, currency_id, compact=True)} | "
                    f"Drawdown: {dd_pct:.1f}% | Organic Yield: {oy_pct:+.1f}%"
                ),
                key=str(a.asset_id),
            )
        )
    if not pts:
        return None
    return build_quadrant_scatter_figure(
        pts,
        x_title="Drawdown from Peak (%)",
        y_title="Organic Yield (%)",
        x_ref=-5.0,
        y_ref=0.0,
        height=350,
    )


def build_wealth_attribution_waterfall_figure(attribution: Any) -> dict[str, Any] | None:
    """Build Opening Market → Net Savings → Market Return → Residual → Closing Market bridge."""
    if attribution is None or getattr(attribution, "state", "") != "ready":
        return None
    steps = [
        WaterfallStep(
            "Opening Market", float(attribution.opening_market_assets), measure="absolute"
        ),
        WaterfallStep("Net Savings", float(attribution.net_savings_flow), measure="relative"),
        WaterfallStep("Market Return", float(attribution.market_return_flow), measure="relative"),
        WaterfallStep("Residual", float(attribution.attribution_residual), measure="relative"),
        WaterfallStep("Closing Market", float(attribution.closing_market_assets), measure="total"),
    ]
    return build_waterfall_figure(steps, currency_id=str(attribution.currency_id))


def build_wealth_group_treemap_figure(
    assets: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Asset Group → Asset Subcategory treemap."""
    pos_assets = [
        a
        for a in assets
        if (a.closing_balance_market if a.closing_balance_market is not None else a.closing_balance)
        > 0
    ]
    if not pos_assets:
        return None
    tot = sum(
        float(
            a.closing_balance_market if a.closing_balance_market is not None else a.closing_balance
        )
        for a in pos_assets
    )
    grp_totals: dict[str, float] = {}
    for a in pos_assets:
        val = float(
            a.closing_balance_market if a.closing_balance_market is not None else a.closing_balance
        )
        grp_totals[a.asset_group] = grp_totals.get(a.asset_group, 0.0) + val

    nodes: list[TreemapNode] = [
        TreemapNode(node_id="root", label="Gross Wealth", parent_id="", value=tot, key="root")
    ]
    for grp, gval in grp_totals.items():
        nodes.append(
            TreemapNode(
                node_id=f"grp:{grp}",
                label=grp,
                parent_id="root",
                value=gval,
                share_pct=(gval / tot) if tot > 0 else None,
                key=grp,
            )
        )
    for a in pos_assets:
        val = float(
            a.closing_balance_market if a.closing_balance_market is not None else a.closing_balance
        )
        nodes.append(
            TreemapNode(
                node_id=f"ast:{a.asset_id}",
                label=a.asset_name,
                parent_id=f"grp:{a.asset_group}",
                value=val,
                share_pct=(val / tot) if tot > 0 else None,
                key=a.asset_id,
            )
        )
    return build_treemap_figure(nodes, currency_id=currency_id)


def build_wealth_pnl_fx_figure(
    series: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Unrealized P&L, Asset P&L, and Forex P&L trajectory."""
    pts = [
        p
        for p in series
        if p.closing_unrealized_pl is not None
        or p.closing_asset_pnl is not None
        or p.closing_forex_pnl is not None
    ]
    if not pts:
        return None
    dates = [p.month_end.isoformat() for p in pts]
    unr = [
        round(float(p.closing_unrealized_pl), 2) if p.closing_unrealized_pl is not None else None
        for p in pts
    ]
    ast_p = [
        round(float(p.closing_asset_pnl), 2) if p.closing_asset_pnl is not None else None
        for p in pts
    ]
    fx_p = [
        round(float(p.closing_forex_pnl), 2) if p.closing_forex_pnl is not None else None
        for p in pts
    ]
    all_vals = [v for v in (*unr, *ast_p, *fx_p) if v is not None]
    traces: list[dict[str, Any]] = []
    if any(v is not None for v in unr):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Total Unrealized P&L",
                "x": dates,
                "y": unr,
                "customdata": [
                    format_currency(v, currency_id, compact=True, signed=True)
                    if v is not None
                    else "—"
                    for v in unr
                ],
                "hovertemplate": "Total Unrealized P&L: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#34D399", "width": 2.4},
            }
        )
    if any(v is not None for v in ast_p):
        traces.append(
            {
                "type": "bar",
                "name": "Asset P&L",
                "x": dates,
                "y": ast_p,
                "customdata": [
                    format_currency(v, currency_id, compact=True, signed=True)
                    if v is not None
                    else "—"
                    for v in ast_p
                ],
                "hovertemplate": "Asset P&L: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#60A5FA", "opacity": 0.75},
            }
        )
    if any(v is not None for v in fx_p):
        traces.append(
            {
                "type": "bar",
                "name": "Forex P&L",
                "x": dates,
                "y": fx_p,
                "customdata": [
                    format_currency(v, currency_id, compact=True, signed=True)
                    if v is not None
                    else "—"
                    for v in fx_p
                ],
                "hovertemplate": "Forex P&L: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#2DD4BF", "opacity": 0.85},
            }
        )
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(all_vals, currency_id, include_zero=True),
            barmode="relative",
        ),
        "config": chart_config("cockpit"),
    }


def build_wealth_liquidity_debt_figure(series: Sequence[Any]) -> dict[str, Any] | None:
    """Build Liquidity Runway (Months) vs Debt/Asset % and YoY Real NW Growth %."""
    pts = [
        p
        for p in series
        if p.liquidity_ratio_months is not None
        or p.debt_to_asset_pct is not None
        or p.yoy_nw_growth_real_pct is not None
    ]
    if not pts:
        return None
    dates = [p.month_end.isoformat() for p in pts]
    liq = [
        round(float(p.liquidity_ratio_months), 2) if p.liquidity_ratio_months is not None else None
        for p in pts
    ]
    yoy_real = [
        round(float(p.yoy_nw_growth_real_pct) * 100.0, 2)
        if p.yoy_nw_growth_real_pct is not None
        else None
        for p in pts
    ]
    debt_pct = [
        round(float(p.debt_to_asset_pct) * 100.0, 2) if p.debt_to_asset_pct is not None else None
        for p in pts
    ]
    traces: list[dict[str, Any]] = []
    if any(v is not None for v in liq):
        traces.append(
            {
                "type": "bar",
                "name": "Liquidity (Mos)",
                "x": dates,
                "y": liq,
                "customdata": [f"{v:.1f} mos" if v is not None else "—" for v in liq],
                "hovertemplate": "Liquidity: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#38BDF8", "opacity": 0.78},
            }
        )
    if any(v is not None for v in yoy_real):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "YoY Real NW Growth %",
                "x": dates,
                "y": yoy_real,
                "yaxis": "y2",
                "customdata": [f"{v:+.1f}%" if v is not None else "—" for v in yoy_real],
                "hovertemplate": "YoY Real NW Growth: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#34D399", "width": 2.4},
            }
        )
    if any(v is not None for v in debt_pct):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "name": "Debt / Asset %",
                "x": dates,
                "y": debt_pct,
                "yaxis": "y2",
                "customdata": [f"{v:.2f}%" if v is not None else "—" for v in debt_pct],
                "hovertemplate": "Debt / Asset: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#F87171", "width": 1.9, "dash": "dot"},
            }
        )
    y2_vals = [v for v in (*yoy_real, *debt_pct) if v is not None]
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            y_ticks=numeric_ticks(liq, suffix=" mos") if any(v is not None for v in liq) else None,
            y2_ticks=numeric_ticks(y2_vals, suffix="%") if y2_vals else None,
        ),
        "config": chart_config("cockpit"),
    }


def build_wealth_drawdown_figure(
    assets: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build horizontal bar chart of Top 12 assets by market balance & drawdown from peak."""
    ranked = sorted(
        [
            a
            for a in assets
            if abs(
                float(
                    a.closing_balance_market
                    if a.closing_balance_market is not None
                    else a.closing_balance
                )
            )
            > 0.01
        ],
        key=lambda a: float(
            a.closing_balance_market if a.closing_balance_market is not None else a.closing_balance
        ),
        reverse=True,
    )[:12]
    if not ranked:
        return None
    ranked_rev = list(reversed(ranked))
    names = [a.asset_name for a in ranked_rev]
    vals = [
        round(
            float(
                a.closing_balance_market
                if a.closing_balance_market is not None
                else a.closing_balance
            ),
            2,
        )
        for a in ranked_rev
    ]
    dd_colors = [
        "#34D399"
        if (a.drawdown_from_peak or 0.0) >= -0.02
        else ("#FBBF24" if (a.drawdown_from_peak or 0.0) >= -0.15 else "#F87171")
        for a in ranked_rev
    ]
    return {
        "data": [
            {
                "type": "bar",
                "orientation": "h",
                "x": vals,
                "y": names,
                "text": [f"{(a.drawdown_from_peak or 0.0) * 100.0:.1f}%" for a in ranked_rev],
                "textposition": "auto",
                "customdata": [
                    {
                        "key": a.asset_id,
                        "display": format_currency(v, currency_id, compact=True),
                        "dd": (
                            f"{a.drawdown_from_peak * 100.0:.1f}%"
                            if a.drawdown_from_peak is not None
                            else "0.0%"
                        ),
                    }
                    for a, v in zip(ranked_rev, vals, strict=True)
                ],
                "hovertemplate": (
                    "<b>%{y}</b><br>Balance: %{customdata.display}<br>"
                    "Drawdown from Peak: %{customdata.dd}<extra></extra>"
                ),
                "marker": {"color": dd_colors},
            }
        ],
        "layout": studio_plotly_layout(
            x_currency_ticks=currency_ticks(vals, currency_id, include_zero=True),
            horizontal_bars=True,
        ),
        "config": chart_config("cockpit"),
    }


def build_wealth_currency_donut_figure(
    currency_mix: Sequence[Any],
    base_currency_id: str,
) -> dict[str, Any] | None:
    """Build Donut chart of Base vs Foreign Currency wealth exposure."""
    pos = [c for c in currency_mix if float(c.market_value) > 0]
    if not pos:
        return None
    labels = [
        f"{c.currency_id} (Foreign)" if c.is_foreign else f"{c.currency_id} (Base)" for c in pos
    ]
    values = [round(float(c.market_value), 2) for c in pos]
    custom = [
        f"{format_currency(v, base_currency_id, compact=True)} | FX P&L: "
        f"{format_currency(float(c.forex_pnl), base_currency_id, compact=True, signed=True)}"
        for c, v in zip(pos, values, strict=True)
    ]
    return {
        "data": [
            {
                "type": "pie",
                "labels": labels,
                "values": values,
                "hole": 0.58,
                "customdata": custom,
                "hovertemplate": "<b>%{label}</b><br>%{customdata}<br>%{percent}<extra></extra>",
                "textinfo": "percent",
                "textposition": "inside",
                "insidetextorientation": "horizontal",
                "automargin": True,
            }
        ],
        "layout": {
            "height": 320,
            "margin": {"l": 16, "r": 24, "t": 24, "b": 24},
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(0,0,0,0)",
            "font": {"color": "#F8FAFC", "size": 11},
            "showlegend": True,
            "legend": {
                "orientation": "v",
                "x": 1.02,
                "y": 0.5,
                "yanchor": "middle",
                "font": {"size": 11, "color": "#CBD5E1"},
            },
        },
        "config": chart_config("cockpit"),
    }


def build_wealth_foreign_exposure_trend_figure(
    series: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build dual-axis Foreign Currency Exposure amount vs % share trend."""
    pts = [
        p for p in series if p.foreign_exposure is not None or p.foreign_exposure_pct is not None
    ]
    if not pts:
        return None
    dates = [p.month_end.isoformat() for p in pts]
    amt = [
        round(float(p.foreign_exposure), 2) if p.foreign_exposure is not None else None for p in pts
    ]
    pct = [
        round(float(p.foreign_exposure_pct) * 100.0, 2)
        if p.foreign_exposure_pct is not None
        else None
        for p in pts
    ]
    traces: list[dict[str, Any]] = []
    if any(v is not None for v in amt):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "fill": "tozeroy",
                "name": "Foreign Exposure",
                "x": dates,
                "y": amt,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in amt
                ],
                "hovertemplate": "Foreign Exposure: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#2DD4BF", "width": 2.0},
                "fillcolor": "rgba(45, 212, 191, 0.18)",
            }
        )
    if any(v is not None for v in pct):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "FX Share %",
                "x": dates,
                "y": pct,
                "yaxis": "y2",
                "customdata": [f"{v:.2f}%" if v is not None else "—" for v in pct],
                "hovertemplate": "FX Share: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#FBBF24", "width": 2.2},
            }
        )
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(
                [v for v in amt if v is not None], currency_id, include_zero=True
            )
            if any(v is not None for v in amt)
            else None,
            y2_ticks=numeric_ticks(pct, suffix="%") if any(v is not None for v in pct) else None,
        ),
        "config": chart_config("cockpit"),
    }


def build_wealth_investment_book_vs_market_figure(
    series: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Investment Book vs Market Value dual-line with Closing XIRR % overlay."""
    pts = [
        p
        for p in series
        if p.closing_investment_book is not None or p.closing_investment_market is not None
    ]
    if not pts:
        return None
    dates = [p.month_end.isoformat() for p in pts]
    book = [
        round(float(p.closing_investment_book), 2)
        if p.closing_investment_book is not None
        else None
        for p in pts
    ]
    mkt = [
        round(float(p.closing_investment_market), 2)
        if p.closing_investment_market is not None
        else None
        for p in pts
    ]
    xirr = [
        round(float(p.closing_investment_xirr) * 100.0, 2)
        if p.closing_investment_xirr is not None
        else None
        for p in pts
    ]
    all_v = [v for v in (*book, *mkt) if v is not None]
    traces: list[dict[str, Any]] = []
    if any(v is not None for v in mkt):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Investment Market",
                "x": dates,
                "y": mkt,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in mkt
                ],
                "hovertemplate": "Investment Market: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#34D399", "width": 2.4},
            }
        )
    if any(v is not None for v in book):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "name": "Investment Book",
                "x": dates,
                "y": book,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in book
                ],
                "hovertemplate": "Investment Book: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#CBD5E1", "width": 2.0, "dash": "dash"},
            }
        )
    if any(v is not None for v in xirr):
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "name": "Inv XIRR %",
                "x": dates,
                "y": xirr,
                "yaxis": "y2",
                "customdata": [f"{v:.2f}%" if v is not None else "—" for v in xirr],
                "hovertemplate": "Inv XIRR: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#FBBF24", "width": 1.8, "dash": "dot"},
            }
        )
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(all_v, currency_id),
            y2_ticks=numeric_ticks(xirr, suffix="%") if any(v is not None for v in xirr) else None,
        ),
        "config": chart_config("cockpit"),
    }


def build_wealth_attribution_trend_figure(
    series: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build monthly stacked Net Savings, Market Return & Residual bars + Asset Delta line."""
    if not series:
        return None
    dates = [p.month_end.isoformat() for p in series]
    sav = [round(float(p.net_savings_flow), 2) for p in series]
    mkt = [round(float(p.market_return_flow), 2) for p in series]
    res = [round(float(p.attribution_residual), 2) for p in series]
    delta = [round(float(p.asset_market_delta), 2) for p in series]
    all_v = [*sav, *mkt, *res, *delta]
    return {
        "data": [
            {
                "type": "bar",
                "name": "Net Savings",
                "x": dates,
                "y": sav,
                "customdata": [
                    format_currency(v, currency_id, compact=True, signed=True) for v in sav
                ],
                "hovertemplate": "Net Savings: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#60A5FA"},
            },
            {
                "type": "bar",
                "name": "Market Return",
                "x": dates,
                "y": mkt,
                "customdata": [
                    format_currency(v, currency_id, compact=True, signed=True) for v in mkt
                ],
                "hovertemplate": "Market Return: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "name": "Residual",
                "x": dates,
                "y": res,
                "customdata": [
                    format_currency(v, currency_id, compact=True, signed=True) for v in res
                ],
                "hovertemplate": "Residual: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#C084FC"},
            },
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Asset Market Δ",
                "x": dates,
                "y": delta,
                "customdata": [
                    format_currency(v, currency_id, compact=True, signed=True) for v in delta
                ],
                "hovertemplate": "Asset Market Δ: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#FBBF24", "width": 2.0},
            },
        ],
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(all_v, currency_id, include_zero=True),
            barmode="relative",
        ),
        "config": chart_config("cockpit"),
    }


def build_wealth_liquid_vs_illiquid_figure(
    series: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build stacked bar chart of Liquid vs Illiquid Market Assets over time."""
    pts = [
        p
        for p in series
        if p.liquid_assets_market is not None and p.total_assets_market is not None
    ]
    if not pts:
        return None
    dates = [p.month_end.isoformat() for p in pts]
    liq = [round(float(p.liquid_assets_market or 0.0), 2) for p in pts]
    illiq = [
        round(
            max(0.0, float(p.total_assets_market or 0.0) - float(p.liquid_assets_market or 0.0)), 2
        )
        for p in pts
    ]
    tot = [l_v + i_v for l_v, i_v in zip(liq, illiq, strict=True)]
    return {
        "data": [
            {
                "type": "bar",
                "name": "Liquid Market",
                "x": dates,
                "y": liq,
                "customdata": [format_currency(v, currency_id, compact=True) for v in liq],
                "hovertemplate": "Liquid Market: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "bar",
                "name": "Illiquid Market",
                "x": dates,
                "y": illiq,
                "customdata": [format_currency(v, currency_id, compact=True) for v in illiq],
                "hovertemplate": "Illiquid Market: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#64748B"},
            },
        ],
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(tot, currency_id, include_zero=True),
            barmode="stack",
        ),
        "config": chart_config("cockpit"),
    }


def build_wealth_growth_drawdown_bubble_figure(
    assets: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Asset YoY Growth vs Drawdown from Peak bubble chart (size = Market Balance)."""
    pts = [
        a
        for a in assets
        if abs(
            float(
                a.closing_balance_market
                if a.closing_balance_market is not None
                else a.closing_balance
            )
        )
        >= 1000.0
    ]
    if not pts:
        pts = [
            a
            for a in assets
            if abs(
                float(
                    a.closing_balance_market
                    if a.closing_balance_market is not None
                    else a.closing_balance
                )
            )
            > 0.01
        ]
    if not pts:
        return None
    max_bal = max(
        abs(
            float(
                a.closing_balance_market
                if a.closing_balance_market is not None
                else a.closing_balance
            )
        )
        for a in pts
    )
    traces: list[dict[str, Any]] = []
    for is_liq, label, color in (
        (True, "Liquid", "#38BDF8"),
        (False, "Illiquid", "#94A3B8"),
    ):
        group = [a for a in pts if bool(a.is_liquid) is is_liq]
        if not group:
            continue
        x_vals = [
            max(-100.0, min(0.0, round(float(a.drawdown_from_peak or 0.0) * 100.0, 2)))
            for a in group
        ]
        y_vals = [
            max(
                -100.0,
                min(
                    250.0,
                    round(
                        float(
                            a.yoy_growth_pct
                            if a.yoy_growth_pct is not None
                            else (a.mom_growth_pct or 0.0)
                        )
                        * 100.0,
                        2,
                    ),
                ),
            )
            for a in group
        ]
        sizes = [
            max(
                10.0,
                min(
                    42.0,
                    (
                        abs(
                            float(
                                a.closing_balance_market
                                if a.closing_balance_market is not None
                                else a.closing_balance
                            )
                        )
                        / max_bal
                    )
                    * 42.0,
                ),
            )
            for a in group
        ]
        custom = [
            {
                "key": a.asset_id,
                "name": a.asset_name,
                "bal": format_currency(
                    float(
                        a.closing_balance_market
                        if a.closing_balance_market is not None
                        else a.closing_balance
                    ),
                    currency_id,
                    compact=True,
                ),
            }
            for a in group
        ]
        traces.append(
            {
                "type": "scatter",
                "mode": "markers",
                "name": label,
                "x": x_vals,
                "y": y_vals,
                "customdata": custom,
                "marker": {
                    "size": sizes,
                    "color": color,
                    "opacity": 0.8,
                    "line": {"width": 1.2, "color": "#0F172A"},
                },
                "hovertemplate": (
                    "<b>%{customdata.name}</b><br>"
                    "Balance: %{customdata.bal}<br>"
                    "Drawdown: %{x:.1f}%<br>"
                    "Growth: %{y:.1f}%<extra></extra>"
                ),
            }
        )
    all_y = [
        max(
            -100.0,
            min(
                250.0,
                round(
                    float(
                        a.yoy_growth_pct
                        if a.yoy_growth_pct is not None
                        else (a.mom_growth_pct or 0.0)
                    )
                    * 100.0,
                    2,
                ),
            ),
        )
        for a in pts
    ]
    layout = studio_plotly_layout(
        y_ticks=numeric_ticks(all_y, suffix="%"),
        x_axis_type="linear",
    )
    layout["hovermode"] = "closest"
    layout["xaxis"]["title"] = {
        "text": "Drawdown from Peak (%)",
        "font": {"size": 11, "color": StudioColor.MUTED.value},
    }
    layout["yaxis"]["title"] = {
        "text": "Growth (%)",
        "font": {"size": 11, "color": StudioColor.MUTED.value},
    }
    return {
        "data": traces,
        "layout": layout,
        "config": chart_config("cockpit"),
    }


def build_wealth_savings_vs_market_figure(
    assets: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build horizontal dumbbell comparing Cumulative Net Savings vs Market Balance."""
    ranked = sorted(
        [
            a
            for a in assets
            if (a.cumulative_net_savings is not None or a.closing_balance_market is not None)
            and abs(
                float(
                    a.closing_balance_market
                    if a.closing_balance_market is not None
                    else a.closing_balance
                )
            )
            > 0.01
        ],
        key=lambda a: float(
            a.closing_balance_market if a.closing_balance_market is not None else a.closing_balance
        ),
        reverse=True,
    )[:10]
    if not ranked:
        return None
    ordered = list(reversed(ranked))
    names = [f"{a.asset_name[:17]}…" if len(a.asset_name) > 18 else a.asset_name for a in ordered]
    full_names = [a.asset_name for a in ordered]
    sav_vals = [round(float(a.cumulative_net_savings or 0.0), 2) for a in ordered]
    mkt_vals = [
        round(
            float(
                a.closing_balance_market
                if a.closing_balance_market is not None
                else a.closing_balance
            ),
            2,
        )
        for a in ordered
    ]
    conn_x: list[float | None] = []
    conn_y: list[str | None] = []
    for lbl, s_val, m_val in zip(names, sav_vals, mkt_vals, strict=True):
        conn_x.extend([s_val, m_val, None])
        conn_y.extend([lbl, lbl, None])
    text_mkt = [
        (
            f" {format_currency(m, currency_id, compact=True)}"
            f" ({format_currency(m - s, currency_id, compact=True, signed=True)})"
            if abs(m - s) > 1.0
            else f" {format_currency(m, currency_id, compact=True)}"
        )
        for s, m in zip(sav_vals, mkt_vals, strict=True)
    ]
    all_x = [*sav_vals, *mkt_vals]
    x_min = min(all_x, default=0.0)
    x_max = max(all_x, default=0.0)
    span = max(x_max - x_min, 1.0)
    layout = studio_plotly_layout(
        height=360,
        horizontal_bars=True,
        x_currency_ticks=currency_ticks(all_x, currency_id, include_zero=True),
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
                "name": "Valuation Gap",
                "x": conn_x,
                "y": conn_y,
                "hoverinfo": "skip",
                "showlegend": False,
                "line": {"color": "rgba(148, 163, 184, 0.70)", "width": 4},
            },
            {
                "type": "scatter",
                "mode": "markers",
                "name": "Cumulative Net Savings",
                "x": sav_vals,
                "y": names,
                "customdata": [
                    {
                        "key": a.asset_id,
                        "full_name": fn,
                        "val": format_currency(v, currency_id, compact=True),
                    }
                    for a, fn, v in zip(ordered, full_names, sav_vals, strict=True)
                ],
                "hovertemplate": (
                    "%{customdata.full_name}<br>Cum. Savings: <b>%{customdata.val}</b><extra></extra>"
                ),
                "marker": {
                    "color": "#0F172A",
                    "size": 10,
                    "symbol": "circle",
                    "line": {"color": "#94A3B8", "width": 2},
                },
            },
            {
                "type": "scatter",
                "mode": "markers+text",
                "name": "Market Balance",
                "x": mkt_vals,
                "y": names,
                "text": text_mkt,
                "textposition": "middle right",
                "textfont": {"size": 10, "color": "#CBD5E1"},
                "cliponaxis": False,
                "customdata": [
                    {
                        "key": a.asset_id,
                        "full_name": fn,
                        "val": format_currency(v, currency_id, compact=True),
                        "diff": format_currency(v - s, currency_id, compact=True, signed=True),
                    }
                    for a, fn, v, s in zip(ordered, full_names, mkt_vals, sav_vals, strict=True)
                ],
                "hovertemplate": (
                    "%{customdata.full_name}<br>Market Bal: <b>%{customdata.val}</b>"
                    "<br>Diff vs Savings: %{customdata.diff}<extra></extra>"
                ),
                "marker": {
                    "color": "#38BDF8",
                    "size": 12,
                    "symbol": "circle",
                    "line": {"color": "#0F172A", "width": 1.2},
                },
            },
        ],
        "layout": layout,
        "config": chart_config("cockpit"),
    }


def build_wealth_foreign_pnl_figure(
    series: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Foreign Portfolio Cost vs Market & Asset/Forex P&L decomposition chart."""
    pts = [
        p
        for p in series
        if p.foreign_exposure is not None
        or p.foreign_currency_invested is not None
        or p.foreign_currency_asset_pnl is not None
        or p.foreign_currency_forex_pnl is not None
    ]
    if not pts:
        return None
    x = [p.month_end.isoformat() for p in pts]
    mkt_vals = [round(float(p.foreign_exposure or 0.0), 2) for p in pts]
    cost_vals = [round(float(p.foreign_currency_invested or 0.0), 2) for p in pts]
    ast_pnl = [round(float(p.foreign_currency_asset_pnl or 0.0), 2) for p in pts]
    fx_pnl = [round(float(p.foreign_currency_forex_pnl or 0.0), 2) for p in pts]
    traces: list[dict[str, Any]] = [
        {
            "type": "bar",
            "name": "FX Asset P&L",
            "x": x,
            "y": ast_pnl,
            "marker": {"color": "rgba(16, 185, 129, 0.78)"},
            "customdata": [
                format_currency(v, currency_id, compact=True, signed=True) for v in ast_pnl
            ],
            "hovertemplate": "FX Asset P&L: <b>%{customdata}</b><extra></extra>",
        },
        {
            "type": "bar",
            "name": "FX Rate P&L",
            "x": x,
            "y": fx_pnl,
            "marker": {"color": "rgba(245, 158, 11, 0.80)"},
            "customdata": [
                format_currency(v, currency_id, compact=True, signed=True) for v in fx_pnl
            ],
            "hovertemplate": "FX Rate P&L: <b>%{customdata}</b><extra></extra>",
        },
        {
            "type": "scatter",
            "mode": "lines+markers",
            "name": "Foreign Market",
            "x": x,
            "y": mkt_vals,
            "line": {"color": "#38BDF8", "width": 2.4},
            "marker": {"size": 5},
            "customdata": [format_currency(v, currency_id, compact=True) for v in mkt_vals],
            "hovertemplate": "Foreign Market: <b>%{customdata}</b><extra></extra>",
        },
        {
            "type": "scatter",
            "mode": "lines",
            "name": "Foreign Cost",
            "x": x,
            "y": cost_vals,
            "line": {"color": "#94A3B8", "width": 1.8, "dash": "dot"},
            "customdata": [format_currency(v, currency_id, compact=True) for v in cost_vals],
            "hovertemplate": "Foreign Cost: <b>%{customdata}</b><extra></extra>",
        },
    ]
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            height=340,
            y_ticks=currency_ticks(
                [*mkt_vals, *cost_vals, *ast_pnl, *fx_pnl],
                currency_id,
                include_zero=True,
            ),
            barmode="relative",
        ),
        "config": chart_config("cockpit"),
    }
