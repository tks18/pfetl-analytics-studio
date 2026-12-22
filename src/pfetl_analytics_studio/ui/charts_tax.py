"""Plotly chart builders for the Tax Analytics workspace."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from pfetl_analytics_studio.ui.charts import (
    currency_ticks,
    numeric_ticks,
    studio_plotly_layout,
)
from pfetl_analytics_studio.ui.charts_diagrams import (
    QuadrantPoint,
    SankeyLink,
    SankeyNode,
    build_quadrant_scatter_figure,
    build_sankey_figure,
)
from pfetl_analytics_studio.ui.formatting import format_currency

_TAX_PALETTE = ["#38BDF8", "#A78BFA", "#34D399", "#FBBF24", "#F472B6", "#60A5FA"]


def build_tax_fy_trend_figure(
    all_fy_rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build multi-FY grouped bars of Ledger Income, Realized Gain/Loss, Liability & Credits."""
    if not all_fy_rows:
        return None
    fys = [str(r.get("FY", "")) for r in all_fy_rows]
    led_inc = [float(r.get("Total_Ledger_Income") or 0.0) for r in all_fy_rows]
    inv_gl = [float(r.get("Total_Investment_Gain_Loss") or 0.0) for r in all_fy_rows]
    est_tax: list[float | None] = [
        float(v) if (v := r.get("Total_Indicative_Tax_Liability")) is not None else None
        for r in all_fy_rows
    ]
    tax_credits = [float(r.get("Total_Tax_Credits") or 0.0) for r in all_fy_rows]
    tick_vals = [
        *led_inc,
        *inv_gl,
        *(v for v in est_tax if v is not None),
        *tax_credits,
    ]
    y_ticks = currency_ticks(tick_vals, currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        barmode="group",
        y_ticks=y_ticks,
        x_axis_type="category",
        x_categories=fys,
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": fys,
                "y": led_inc,
                "name": "Ledger Income",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "bar",
                "x": fys,
                "y": inv_gl,
                "name": "Inv. Gain/Loss",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "x": fys,
                "y": est_tax,
                "name": "Indicative Realised Liability",
                "marker": {"color": "#F87171"},
                "customdata": [
                    format_currency(v, currency_id) if v is not None else "Unavailable"
                    for v in est_tax
                ],
                "hovertemplate": "%{x}<br>%{customdata}<extra>Indicative Realised Liability</extra>",
            },
            {
                "type": "bar",
                "x": fys,
                "y": tax_credits,
                "name": "Tax Credits (Signed)",
                "marker": {"color": "#FBBF24"},
            },
        ],
        "layout": layout,
    }


def build_tax_composition_donut_figure(
    summary: Any,
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Donut of Est. Ledger Tax vs Modelled Investment Tax (excludes signed credits)."""
    led_raw = getattr(summary, "total_estimated_ledger_tax", None)
    inv_raw = getattr(summary, "total_estimated_investment_tax", None)
    if led_raw is None or inv_raw is None:
        return None
    led = max(0.0, float(led_raw))
    inv = max(0.0, float(inv_raw))
    if led + inv <= 0:
        return None
    labels = ["Est. Ledger Tax", "Modelled Inv. Tax"]
    vals = [led, inv]
    layout = studio_plotly_layout(height=340)
    layout["margin"] = {"l": 16, "r": 24, "t": 24, "b": 24}
    layout["showlegend"] = True
    layout["legend"] = {
        "orientation": "v",
        "x": 1.02,
        "y": 0.5,
        "yanchor": "middle",
        "font": {"size": 11, "color": "#CBD5E1"},
    }
    return {
        "data": [
            {
                "type": "pie",
                "labels": labels,
                "values": vals,
                "hole": 0.55,
                "textinfo": "percent",
                "textposition": "inside",
                "insidetextorientation": "horizontal",
                "automargin": True,
                "marker": {"colors": ["#38BDF8", "#A78BFA"]},
                "hovertemplate": "%{label}<br>Amount: %{customdata} (%{percent})<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in vals],
            }
        ],
        "layout": layout,
    }


def build_tax_indicative_exposure_figure(
    summary: Any,
    currency_id: str,
) -> dict[str, Any] | None:
    """Build bar comparison of dated portfolio LTCG, STCG, and Total liquidation tax if sold."""
    raw_ltcg = getattr(summary, "liquidation_ltcg_tax", None)
    raw_stcg = getattr(summary, "liquidation_stcg_tax", None)
    raw_total = getattr(summary, "liquidation_total_tax", None)
    if raw_ltcg is None and raw_stcg is None and raw_total is None:
        return None
    ltcg = float(raw_ltcg) if raw_ltcg is not None else 0.0
    stcg = float(raw_stcg) if raw_stcg is not None else 0.0
    total = float(raw_total) if raw_total is not None else (ltcg + stcg)
    labels = ["LTCG If Sold", "STCG If Sold", "Total Liquidation Tax"]
    vals = [ltcg, stcg, total]
    y_ticks = currency_ticks(vals, currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, y_ticks=y_ticks, x_axis_type="category", x_categories=labels
    )
    layout["showlegend"] = False
    as_of = getattr(summary, "liquidation_as_of_date", None)
    as_of_suffix = f" (as of {as_of.isoformat()})" if as_of is not None else ""
    return {
        "data": [
            {
                "type": "bar",
                "x": labels,
                "y": vals,
                "marker": {"color": ["#38BDF8", "#F87171", "#FBBF24"]},
                "hovertemplate": f"%{{x}}{as_of_suffix}<br>%{{customdata}}<extra></extra>",
                "customdata": [format_currency(v, currency_id) for v in vals],
            }
        ],
        "layout": layout,
    }


def build_tax_head_breakdown_figure(
    rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build horizontal grouped bars of Event Amount vs Estimated Tax by Tax Sub-Head."""
    top = list(rows[:10])
    if not top:
        return None
    top.reverse()
    labels = [
        f"{getattr(r, 'tax_sub_head', '')} ({getattr(r, 'source_type', '')})"[:32] for r in top
    ]
    amt = [float(getattr(r, "event_amount_inr", 0.0) or 0.0) for r in top]
    tax = [float(getattr(r, "estimated_tax_inr", 0.0) or 0.0) for r in top]
    x_ticks = currency_ticks([*amt, *tax], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, barmode="group", horizontal_bars=True, x_currency_ticks=x_ticks
    )
    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": amt,
                "name": "Event Amount",
                "orientation": "h",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "bar",
                "y": labels,
                "x": tax,
                "name": "Estimated Tax",
                "orientation": "h",
                "marker": {"color": "#F87171"},
            },
        ],
        "layout": layout,
    }


def build_tax_source_type_figure(
    rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build bar chart of Event Amount & Estimated Tax grouped by Source_Type."""
    if not rows:
        return None
    by_src: dict[str, tuple[float, float]] = {}
    for r in rows:
        st = str(getattr(r, "source_type", "") or "OTHER")
        prev_a, prev_t = by_src.get(st, (0.0, 0.0))
        by_src[st] = (
            prev_a + float(getattr(r, "event_amount_inr", 0.0) or 0.0),
            prev_t + float(getattr(r, "estimated_tax_inr", 0.0) or 0.0),
        )
    labels = list(by_src.keys())
    amts = [by_src[k][0] for k in labels]
    taxes = [by_src[k][1] for k in labels]
    y_ticks = currency_ticks([*amts, *taxes], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        barmode="group",
        y_ticks=y_ticks,
        x_axis_type="category",
        x_categories=labels,
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": labels,
                "y": amts,
                "name": "Event Amount",
                "marker": {"color": "#A78BFA"},
            },
            {
                "type": "bar",
                "x": labels,
                "y": taxes,
                "name": "Estimated Tax",
                "marker": {"color": "#FBBF24"},
            },
        ],
        "layout": layout,
    }


def build_tax_recon_bridge_figure(
    rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build grouped horizontal bars comparing Ledger Tax Event vs Quant Realized Gain/Loss."""
    top = list(rows[:10])
    if not top:
        return None
    top.reverse()
    labels = [str(getattr(r, "tax_sub_head", ""))[:28] for r in top]
    led = [float(getattr(r, "ledger_tax_event_amount", 0.0) or 0.0) for r in top]
    qnt = [float(getattr(r, "quant_realized_gain_loss", 0.0) or 0.0) for r in top]
    diff = [float(getattr(r, "investment_source_difference_inr", 0.0) or 0.0) for r in top]
    x_ticks = currency_ticks([*led, *qnt, *diff], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, barmode="group", horizontal_bars=True, x_currency_ticks=x_ticks
    )
    return {
        "data": [
            {
                "type": "bar",
                "y": labels,
                "x": led,
                "name": "Ledger Amount",
                "orientation": "h",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "bar",
                "y": labels,
                "x": qnt,
                "name": "Quant Realized P&L",
                "orientation": "h",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "y": labels,
                "x": diff,
                "name": "Source Diff",
                "orientation": "h",
                "marker": {"color": "#F87171"},
            },
        ],
        "layout": layout,
    }


def build_tax_completeness_figure(
    rows: Sequence[Any],
) -> dict[str, Any] | None:
    """Build horizontal stacked bar of Ready vs Check Required event counts across Tax Sub-Heads."""
    ordered = sorted(
        rows,
        key=lambda r: (
            float(getattr(r, "ready_count", 0) or 0)
            + float(getattr(r, "check_required_count", 0) or 0)
        ),
        reverse=True,
    )[:10]
    if not ordered:
        return None
    ordered.reverse()
    labels = [
        (
            f"{str(getattr(r, 'tax_sub_head', ''))[:26]}…"
            if len(str(getattr(r, "tax_sub_head", ""))) > 26
            else str(getattr(r, "tax_sub_head", ""))
        )
        for r in ordered
    ]
    ready = [float(getattr(r, "ready_count", 0) or 0) for r in ordered]
    check = [float(getattr(r, "check_required_count", 0) or 0) for r in ordered]
    x_ticks = numeric_ticks([0.0, *(r + c for r, c in zip(ready, check, strict=True))], suffix="")
    layout = studio_plotly_layout(
        height=340,
        barmode="stack",
        horizontal_bars=True,
        x_currency_ticks=x_ticks,
    )
    return {
        "data": [
            {
                "type": "bar",
                "orientation": "h",
                "y": labels,
                "x": ready,
                "name": "Ready",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "orientation": "h",
                "y": labels,
                "x": check,
                "name": "Check Required",
                "marker": {"color": "#FBBF24"},
            },
        ],
        "layout": layout,
    }


def build_tax_events_timeline_figure(
    events: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build monthly bar chart of Event Amount & Estimated Tax across `silver.fact_tax_events`."""
    if not events:
        return None
    by_ym: dict[str, tuple[float, float]] = {}
    for ev in events:
        dt = getattr(ev, "event_date", None)
        ym = dt.strftime("%Y-%m") if dt else "Unknown"
        pa, pt = by_ym.get(ym, (0.0, 0.0))
        by_ym[ym] = (
            pa + float(getattr(ev, "amount_inr", 0.0) or 0.0),
            pt + float(getattr(ev, "estimated_tax", 0.0) or 0.0),
        )
    yms = sorted(by_ym.keys())
    amts = [by_ym[k][0] for k in yms]
    taxes = [by_ym[k][1] for k in yms]
    y_ticks = currency_ticks([*amts, *taxes], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        barmode="group",
        y_ticks=y_ticks,
        x_axis_type="category",
        x_categories=yms,
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": yms,
                "y": amts,
                "name": "Event Amount",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "bar",
                "x": yms,
                "y": taxes,
                "name": "Estimated Tax",
                "marker": {"color": "#F87171"},
            },
        ],
        "layout": layout,
    }


def build_tax_fy_readiness_figure(
    all_fy_rows: Sequence[Any],
) -> dict[str, Any] | None:
    """Build stacked bar of Ready vs Check Required tax events across all FYs."""
    if not all_fy_rows:
        return None
    fys = [str(r.get("FY", "")) for r in all_fy_rows]
    ready = [float(r.get("Ready_Count") or 0) for r in all_fy_rows]
    check = [float(r.get("Check_Required_Count") or 0) for r in all_fy_rows]
    y_ticks = numeric_ticks([r + c for r, c in zip(ready, check, strict=True)], suffix="")
    layout = studio_plotly_layout(
        height=340, barmode="stack", y_ticks=y_ticks, x_axis_type="category", x_categories=fys
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": fys,
                "y": ready,
                "name": "Ready Events",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "x": fys,
                "y": check,
                "name": "Check Required",
                "marker": {"color": "#FBBF24"},
            },
        ],
        "layout": layout,
    }


def build_tax_events_status_source_figure(
    events: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build stacked bar of Ready vs Check Required amounts grouped by Source Type."""
    if not events:
        return None
    by_src: dict[str, tuple[float, float]] = {}
    for ev in events:
        src = str(getattr(ev, "source_type", "") or "Unknown")
        amt = abs(float(getattr(ev, "amount_inr", 0.0) or 0.0))
        st = str(getattr(ev, "tax_status", "")).upper()
        r_amt, c_amt = by_src.get(src, (0.0, 0.0))
        if "READY" in st:
            by_src[src] = (r_amt + amt, c_amt)
        else:
            by_src[src] = (r_amt, c_amt + amt)
    srcs = sorted(by_src.keys())
    ready_vals = [by_src[s][0] for s in srcs]
    check_vals = [by_src[s][1] for s in srcs]
    y_ticks = currency_ticks(
        [r + c for r, c in zip(ready_vals, check_vals, strict=True)],
        currency_id,
        include_zero=True,
    )
    layout = studio_plotly_layout(
        height=340, barmode="stack", y_ticks=y_ticks, x_axis_type="category", x_categories=srcs
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": srcs,
                "y": ready_vals,
                "name": "Ready",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "x": srcs,
                "y": check_vals,
                "name": "Check Required / Other",
                "marker": {"color": "#FBBF24"},
            },
        ],
        "layout": layout,
    }


def build_tax_harvesting_exposure_figure(
    harvest_lots: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build horizontal bar of unrealised losses across top harvest candidate lots."""
    top = sorted(
        harvest_lots,
        key=lambda r: float(getattr(r, "unrealized_pl", 0.0) or 0.0),
    )[:10]
    if not top:
        return None
    ordered = list(reversed(top))
    labels = [
        f"{str(getattr(r, 'instrument_name', '') or getattr(r, 'isin', ''))[:20]} ({str(getattr(r, 'lot_id', ''))[-5:]})"
        for r in ordered
    ]
    losses = [abs(float(getattr(r, "unrealized_pl", 0.0) or 0.0)) for r in ordered]
    x_ticks = currency_ticks([0.0, *losses], currency_id, include_zero=True)
    layout = {
        **studio_plotly_layout(
            height=360,
            horizontal_bars=True,
            x_currency_ticks=x_ticks,
            x_axis_type="linear",
        ),
        "margin": {"l": 195, "r": 24, "t": 34, "b": 42},
    }
    return {
        "data": [
            {
                "type": "bar",
                "orientation": "h",
                "y": labels,
                "x": losses,
                "name": "Unrealized Loss (Tax savings not modelled)",
                "marker": {"color": "#F87171"},
                "hovertemplate": "%{y}<br>%{customdata}<extra>Tax savings not modelled</extra>",
                "customdata": [format_currency(v, currency_id) for v in losses],
            },
        ],
        "layout": layout,
    }


def build_tax_harvesting_holding_figure(
    harvest_lots: Sequence[Any],
    maturing_lots: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build stacked bar of Harvestable Loss & Market Value by Holding Type & LTCG Maturity."""
    buckets: dict[str, tuple[float, float]] = {}
    maturing_ids = {
        str(getattr(m, "lot_id", "") or "") for m in maturing_lots if getattr(m, "lot_id", None)
    }
    for lot in harvest_lots:
        lot_id = str(getattr(lot, "lot_id", "") or "")
        if maturing_lots and lot_id and lot_id in maturing_ids:
            continue
        ht = str(getattr(lot, "holding_type", "") or "Unknown")
        mv, loss = buckets.get(ht, (0.0, 0.0))
        buckets[ht] = (
            mv + abs(float(getattr(lot, "close_value", 0.0) or 0.0)),
            loss + abs(float(getattr(lot, "unrealized_pl", 0.0) or 0.0)),
        )
    if maturing_lots:
        m_mv = sum(abs(float(getattr(m, "close_value", 0.0) or 0.0)) for m in maturing_lots)
        m_pl = sum(abs(float(getattr(m, "unrealized_pl", 0.0) or 0.0)) for m in maturing_lots)
        buckets["Maturing ≤90d"] = (m_mv, m_pl)

    if not buckets:
        return None
    cats = list(buckets.keys())
    mvs = [buckets[c][0] for c in cats]
    losses = [buckets[c][1] for c in cats]
    y_ticks = currency_ticks([0.0, *mvs, *losses], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=360, barmode="group", y_ticks=y_ticks, x_axis_type="category", x_categories=cats
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": cats,
                "y": mvs,
                "name": "Market Value",
                "customdata": [format_currency(v, currency_id, compact=True) for v in mvs],
                "hovertemplate": "%{x} Market Value: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#60A5FA"},
            },
            {
                "type": "bar",
                "x": cats,
                "y": losses,
                "name": "Unrealized Loss / Gain",
                "customdata": [format_currency(v, currency_id, compact=True) for v in losses],
                "hovertemplate": "%{x} Unrealized P/L: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "#FBBF24"},
            },
        ],
        "layout": layout,
    }


def build_tax_waterfall_figure(
    summary: Any,
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Waterfall bridging canonical Ledger + Inv. Tax -> Liability -> Credits -> Net Payable.

    Returns None when any canonical component or total is unavailable so incomplete estimates
    are never reconstructed visually.
    """
    led_raw = getattr(summary, "total_estimated_ledger_tax", None)
    inv_raw = getattr(summary, "total_estimated_investment_tax", None)
    tot_raw = getattr(summary, "total_indicative_tax_liability", None)
    net_raw = getattr(summary, "indicative_net_tax_payable", None)
    if led_raw is None or inv_raw is None or tot_raw is None or net_raw is None:
        return None
    led = float(led_raw)
    inv = float(inv_raw)
    total_liab = float(tot_raw)
    cred_raw = getattr(summary, "total_tax_credits", None)
    tax_credits = float(cred_raw) if cred_raw is not None else 0.0
    net_pay = float(net_raw)
    if led == 0 and inv == 0 and tax_credits == 0 and net_pay == 0:
        return None
    labels = ["Ledger Tax", "Inv. Tax", "Total Liability", "Tax Credits (TDS)", "Net Payable"]
    y_vals = [led, inv, total_liab, tax_credits, net_pay]
    measures = ["relative", "relative", "total", "relative", "total"]
    y_ticks = currency_ticks([0.0, led, total_liab, net_pay], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, y_ticks=y_ticks, x_axis_type="category", x_categories=labels
    )
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "waterfall",
                "x": labels,
                "y": y_vals,
                "measure": measures,
                "connector": {"line": {"color": "rgba(148, 163, 184, 0.35)"}},
                "increasing": {"marker": {"color": "#F87171"}},
                "decreasing": {"marker": {"color": "#34D399"}},
                "totals": {"marker": {"color": "#38BDF8"}},
                "customdata": [format_currency(v, currency_id) for v in y_vals],
                "hovertemplate": "%{x}<br>%{customdata}<extra></extra>",
            }
        ],
        "layout": layout,
    }


def build_tax_multi_fy_liability_figure(
    all_fy_rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build multi-FY canonical Liability vs Credits vs Net Payable & Effective Tax Rate %."""
    if not all_fy_rows:
        return None
    fys = [str(r.get("FY", "")) for r in all_fy_rows]
    gross: list[float | None] = [
        float(v) if (v := r.get("Total_Indicative_Tax_Liability")) is not None else None
        for r in all_fy_rows
    ]
    credits_abs = [abs(float(r.get("Total_Tax_Credits") or 0.0)) for r in all_fy_rows]
    net_pay: list[float | None] = [
        float(v) if (v := r.get("Indicative_Net_Tax_Payable")) is not None else None
        for r in all_fy_rows
    ]
    eff_rates: list[float | None] = []
    for g, r in zip(gross, all_fy_rows, strict=True):
        base = max(
            0.0,
            float(r.get("Total_Ledger_Income") or 0.0)
            + float(r.get("Total_Investment_Gain_Loss") or 0.0),
        )
        eff_rates.append(round((g / base) * 100.0, 2) if (g is not None and base > 0) else None)

    y_vals = [
        0.0,
        *(v for v in gross if v is not None),
        *credits_abs,
        *(v for v in net_pay if v is not None),
    ]
    y_ticks = currency_ticks(y_vals, currency_id, include_zero=True)
    y2_vals = [0.0, *(v for v in eff_rates if v is not None), 10.0]
    y2_ticks = numeric_ticks(y2_vals, suffix="%")
    layout = studio_plotly_layout(
        height=340,
        barmode="group",
        y_ticks=y_ticks,
        y2_suffix="%",
        y2_ticks=y2_ticks,
        x_axis_type="category",
        x_categories=fys,
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": fys,
                "y": gross,
                "name": "Gross Tax Liability",
                "marker": {"color": "#F87171"},
            },
            {
                "type": "bar",
                "x": fys,
                "y": credits_abs,
                "name": "Tax Credits (TDS)",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "x": fys,
                "y": net_pay,
                "name": "Net Tax Payable",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": fys,
                "y": eff_rates,
                "name": "Effective Rate %",
                "yaxis": "y2",
                "line": {"color": "#FBBF24", "width": 2.5},
                "marker": {"size": 7},
            },
        ],
        "layout": layout,
    }


def build_tax_breakdown_yoy_figure(
    rows: Sequence[Any],
    prior_rows: Sequence[Any],
    fy: str,
    prior_fy: str | None,
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Selected FY vs Prior FY comparison grouped by Income Head."""
    if not rows:
        return None
    cur_map: dict[str, float] = {}
    for r in rows:
        ih = str(getattr(r, "income_head", "") or "Other")
        cur_map[ih] = cur_map.get(ih, 0.0) + float(getattr(r, "event_amount_inr", 0.0) or 0.0)
    prev_map: dict[str, float] = {}
    for r in prior_rows:
        ih = str(getattr(r, "income_head", "") or "Other")
        prev_map[ih] = prev_map.get(ih, 0.0) + float(getattr(r, "event_amount_inr", 0.0) or 0.0)

    heads = sorted(
        set(cur_map.keys()) | set(prev_map.keys()),
        key=lambda k: abs(cur_map.get(k, 0.0)),
        reverse=True,
    )
    cur_vals = [cur_map.get(h, 0.0) for h in heads]
    prev_vals = [prev_map.get(h, 0.0) for h in heads]
    y_ticks = currency_ticks([0.0, *cur_vals, *prev_vals], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340,
        barmode="group",
        y_ticks=y_ticks,
        x_axis_type="category",
        x_categories=heads,
    )
    traces: list[dict[str, Any]] = [
        {
            "type": "bar",
            "x": heads,
            "y": cur_vals,
            "name": f"FY {fy}",
            "marker": {"color": "#38BDF8"},
        }
    ]
    if prior_fy and prior_rows:
        traces.append(
            {
                "type": "bar",
                "x": heads,
                "y": prev_vals,
                "name": f"FY {prior_fy} (Prior)",
                "marker": {"color": "#64748B"},
            }
        )
    return {"data": traces, "layout": layout}


def build_tax_effective_rate_figure(
    rows: Sequence[Any],
) -> dict[str, Any] | None:
    """Build horizontal dot plot of effective tax rate % across top Tax Sub-Heads."""
    rates: list[tuple[str, float]] = []
    for r in rows:
        amt = float(getattr(r, "event_amount_inr", 0.0) or 0.0)
        tax = float(getattr(r, "estimated_tax_inr", 0.0) or 0.0)
        if amt > 0.0 and tax != 0.0:
            lbl = f"{getattr(r, 'tax_sub_head', '')} ({getattr(r, 'source_type', '')})"[:30]
            rates.append((lbl, round((tax / amt) * 100.0, 2)))
    if not rates:
        return None
    rates.sort(key=lambda x: x[1], reverse=True)
    top = list(reversed(rates[:10]))
    labels = [x[0] for x in top]
    vals = [x[1] for x in top]
    stem_x: list[float | None] = []
    stem_y: list[str | None] = []
    for lbl, val in zip(labels, vals, strict=True):
        stem_x.extend([0.0, val, None])
        stem_y.extend([lbl, lbl, None])
    x_ticks = numeric_ticks([0.0, *vals], suffix="%")
    layout = studio_plotly_layout(height=340, horizontal_bars=True)
    if x_ticks is not None:
        layout["xaxis"]["tickmode"] = "array"
        layout["xaxis"]["tickvals"] = x_ticks[0]
        layout["xaxis"]["ticktext"] = x_ticks[1]
    layout["showlegend"] = False
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines",
                "name": "Rate Stem",
                "x": stem_x,
                "y": stem_y,
                "hoverinfo": "skip",
                "showlegend": False,
                "line": {"color": "rgba(167, 139, 250, 0.45)", "width": 2},
            },
            {
                "type": "scatter",
                "mode": "markers",
                "name": "Effective Rate",
                "y": labels,
                "x": vals,
                "marker": {"color": "#A78BFA", "size": 10, "symbol": "circle"},
                "hovertemplate": "%{y}<br>Eff. Rate: <b>%{x:.2f}%</b><extra></extra>",
            },
        ],
        "layout": layout,
    }


def build_tax_recon_liability_figure(
    rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build horizontal grouped bars of Total Liability, Tax Credits & Net Payable by Sub-Head."""
    top = [
        r
        for r in rows
        if abs(float(getattr(r, "total_indicative_tax_liability", 0.0) or 0.0)) > 0
        or abs(float(getattr(r, "tax_credit_amount", 0.0) or 0.0)) > 0
    ][:10]
    if not top:
        return None
    top.reverse()
    labels = [str(getattr(r, "tax_sub_head", ""))[:28] for r in top]
    liab = [float(getattr(r, "total_indicative_tax_liability", 0.0) or 0.0) for r in top]
    cred = [float(getattr(r, "tax_credit_amount", 0.0) or 0.0) for r in top]
    net_p = [float(getattr(r, "indicative_net_tax_payable", 0.0) or 0.0) for r in top]
    x_ticks = currency_ticks([0.0, *liab, *cred, *net_p], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, barmode="group", horizontal_bars=True, x_currency_ticks=x_ticks
    )
    return {
        "data": [
            {
                "type": "bar",
                "orientation": "h",
                "y": labels,
                "x": liab,
                "name": "Total Tax Liability",
                "marker": {"color": "#F87171"},
            },
            {
                "type": "bar",
                "orientation": "h",
                "y": labels,
                "x": cred,
                "name": "Tax Credits (TDS)",
                "marker": {"color": "#34D399"},
            },
            {
                "type": "bar",
                "orientation": "h",
                "y": labels,
                "x": net_p,
                "name": "Net Payable",
                "marker": {"color": "#38BDF8"},
            },
        ],
        "layout": layout,
    }


def build_tax_recon_yoy_figure(
    rows: Sequence[Any],
    prior_rows: Sequence[Any],
    fy: str,
    prior_fy: str | None,
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Selected FY vs Prior FY Total Tax Liability comparison by Tax Sub-Head."""
    if not rows or not prior_fy or not prior_rows:
        return None
    cur_map = {
        str(getattr(r, "tax_sub_head", "")): float(
            getattr(r, "total_indicative_tax_liability", 0.0) or 0.0
        )
        for r in rows
    }
    prev_map = {
        str(getattr(r, "tax_sub_head", "")): float(
            getattr(r, "total_indicative_tax_liability", 0.0) or 0.0
        )
        for r in prior_rows
    }
    subs = sorted(
        set(cur_map.keys()) | set(prev_map.keys()),
        key=lambda k: max(abs(cur_map.get(k, 0.0)), abs(prev_map.get(k, 0.0))),
        reverse=True,
    )[:8]
    if not subs:
        return None
    disp = [f"{s[:18]}…" if len(s) > 19 else s for s in subs]
    cur_v = [cur_map.get(s, 0.0) for s in subs]
    prev_v = [prev_map.get(s, 0.0) for s in subs]
    y_ticks = currency_ticks([0.0, *cur_v, *prev_v], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, barmode="group", y_ticks=y_ticks, x_axis_type="category", x_categories=disp
    )
    return {
        "data": [
            {
                "type": "bar",
                "x": disp,
                "y": cur_v,
                "name": f"FY {fy}",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "bar",
                "x": disp,
                "y": prev_v,
                "name": f"FY {prior_fy} (Prior)",
                "marker": {"color": "#64748B"},
            },
        ],
        "layout": layout,
    }


def build_tax_events_subhead_figure(
    events: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build horizontal bars of Top 10 Tax Sub-Heads by Event Amount & Estimated Tax."""
    if not events:
        return None
    agg: dict[str, tuple[float, float]] = {}
    for ev in events:
        sub = str(getattr(ev, "tax_sub_head", "") or "Unknown")
        a0, t0 = agg.get(sub, (0.0, 0.0))
        agg[sub] = (
            a0 + float(getattr(ev, "amount_inr", 0.0) or 0.0),
            t0 + float(getattr(ev, "estimated_tax", 0.0) or 0.0),
        )
    ranked = sorted(agg.items(), key=lambda kv: abs(kv[1][0]), reverse=True)[:10]
    ranked.reverse()
    labels = [k[:26] for k, _ in ranked]
    amts = [v[0] for _, v in ranked]
    taxes = [v[1] for _, v in ranked]
    x_ticks = currency_ticks([0.0, *amts, *taxes], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, barmode="group", horizontal_bars=True, x_currency_ticks=x_ticks
    )
    return {
        "data": [
            {
                "type": "bar",
                "orientation": "h",
                "y": labels,
                "x": amts,
                "name": "Event Amount",
                "marker": {"color": "#38BDF8"},
            },
            {
                "type": "bar",
                "orientation": "h",
                "y": labels,
                "x": taxes,
                "name": "Estimated Tax",
                "marker": {"color": "#F87171"},
            },
        ],
        "layout": layout,
    }


def build_tax_events_cumulative_figure(
    events: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build monthly cumulative Estimated Tax vs Tax Credits trajectory."""
    if not events:
        return None
    monthly: dict[str, tuple[float, float]] = {}
    for ev in events:
        dt = getattr(ev, "event_date", None)
        if dt is None:
            continue
        m_key = dt.strftime("%Y-%m")
        t_cur, c_cur = monthly.get(m_key, (0.0, 0.0))
        src = str(getattr(ev, "source_type", "") or "").upper()
        amt = float(getattr(ev, "amount_inr", 0.0) or 0.0)
        est = float(getattr(ev, "estimated_tax", 0.0) or 0.0)
        if src == "TAX_CREDIT":
            c_cur += abs(amt)
        else:
            t_cur += est
        monthly[m_key] = (t_cur, c_cur)
    if not monthly:
        return None
    months = sorted(monthly.keys())
    cum_tax: list[float] = []
    cum_cred: list[float] = []
    run_t = 0.0
    run_c = 0.0
    for m in months:
        t_m, c_m = monthly[m]
        run_t += t_m
        run_c += c_m
        cum_tax.append(round(run_t, 2))
        cum_cred.append(round(run_c, 2))
    y_ticks = currency_ticks([0.0, *cum_tax, *cum_cred], currency_id, include_zero=True)
    layout = studio_plotly_layout(
        height=340, y_ticks=y_ticks, x_axis_type="category", x_categories=months
    )
    return {
        "data": [
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": months,
                "y": cum_tax,
                "name": "Cumulative Est. Tax",
                "customdata": [format_currency(v, currency_id, compact=True) for v in cum_tax],
                "hovertemplate": "Cumulative Tax: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#F87171", "width": 2.5},
                "fill": "tozeroy",
                "fillcolor": "rgba(248, 113, 113, 0.12)",
            },
            {
                "type": "scatter",
                "mode": "lines+markers",
                "x": months,
                "y": cum_cred,
                "name": "Cumulative Credits (TDS)",
                "customdata": [format_currency(v, currency_id, compact=True) for v in cum_cred],
                "hovertemplate": "Cumulative Credits: <b>%{customdata}</b><extra></extra>",
                "line": {"color": "#34D399", "width": 2.5},
                "fill": "tozeroy",
                "fillcolor": "rgba(52, 211, 153, 0.12)",
            },
        ],
        "layout": layout,
    }


def build_tax_head_rate_quadrant_figure(
    rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Effective Tax Rate % vs Event Amount Share quadrant bubble chart."""
    clean = [
        r
        for r in rows
        if float(getattr(r, "event_amount_inr", 0.0) or 0.0) > 0
        and float(getattr(r, "estimated_tax_inr", 0.0) or 0.0) >= 0
    ]
    if not clean:
        return None
    total_amt = sum(float(getattr(r, "event_amount_inr", 0.0) or 0.0) for r in clean) or 1.0
    pts: list[QuadrantPoint] = []
    for r in clean:
        amt = float(getattr(r, "event_amount_inr", 0.0) or 0.0)
        tax = float(getattr(r, "estimated_tax_inr", 0.0) or 0.0)
        eff_rate = min(100.0, (tax / amt) * 100.0) if amt > 0 else 0.0
        share_pct = (amt / total_amt) * 100.0
        src = str(getattr(r, "source_type", "Ledger") or "Ledger")
        sub = str(getattr(r, "tax_sub_head", "") or getattr(r, "income_head", ""))
        pts.append(
            QuadrantPoint(
                label=f"{sub} ({src})",
                x=share_pct,
                y=eff_rate,
                size_value=max(tax, amt * 0.01),
                group=src,
                hover_detail=(
                    f"Amount: {format_currency(amt, currency_id, compact=True)} ({share_pct:.1f}%) | "
                    f"Est. Tax: {format_currency(tax, currency_id, compact=True)} | "
                    f"Eff. Rate: {eff_rate:.1f}%"
                ),
            )
        )
    return build_quadrant_scatter_figure(
        pts,
        x_title="Share of FY Income (%)",
        y_title="Effective Tax Rate (%)",
        x_ref=10.0,
        y_ref=15.0,
        height=350,
    )


def build_tax_head_sankey_figure(
    rows: Sequence[Any],
    currency_id: str,
) -> dict[str, Any] | None:
    """Build Tax Flow Sankey: Source Type -> Income Head -> Estimated Tax."""
    clean = [r for r in rows if float(getattr(r, "estimated_tax_inr", 0.0) or 0.0) > 0]
    if not clean:
        return None
    src_idx: dict[str, int] = {}
    head_idx: dict[str, int] = {}
    nodes: list[SankeyNode] = []
    links: list[SankeyLink] = []
    for r in clean:
        src = str(getattr(r, "source_type", "Ledger") or "Ledger")
        head = str(getattr(r, "income_head", "Income") or "Income")
        tax = float(getattr(r, "estimated_tax_inr", 0.0) or 0.0)
        if src not in src_idx:
            src_idx[src] = len(nodes)
            nodes.append(SankeyNode(src, "#38BDF8"))
        if head not in head_idx:
            head_idx[head] = len(nodes)
            nodes.append(SankeyNode(head, "#A78BFA"))
        links.append(SankeyLink(src_idx[src], head_idx[head], tax, "rgba(56, 189, 248, 0.28)"))
    tax_pool_idx = len(nodes)
    nodes.append(SankeyNode("Total Est. Tax", "#F87171"))
    head_totals: dict[str, float] = {}
    for r in clean:
        head = str(getattr(r, "income_head", "Income") or "Income")
        head_totals[head] = head_totals.get(head, 0.0) + float(
            getattr(r, "estimated_tax_inr", 0.0) or 0.0
        )
    for head, tot in head_totals.items():
        links.append(SankeyLink(head_idx[head], tax_pool_idx, tot, "rgba(248, 113, 113, 0.28)"))
    return build_sankey_figure(nodes, links, currency_id=currency_id, height=340)
