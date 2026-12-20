"""Dark-theme Plotly figure builders for Household Expense Analytics.

Owns
----
- High-contrast Plotly traces for Core vs Non-Core Trend, Nominal vs Inflation-Adjusted Core,
  Cash vs Non-Cash Spend, Expense Group Treemap, Month × Group Spend Heatmap, Category Bars,
  and Payment Account Mix.

Does not own
------------
- DuckDB queries or `analytics/` services.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from typing import Any, Protocol

from pfetl_analytics_studio.ui.charts import (
    TreemapNode,
    build_heatmap_figure,
    build_treemap_figure,
    chart_config,
    currency_ticks,
    numeric_ticks,
    studio_plotly_layout,
)
from pfetl_analytics_studio.ui.charts_diagrams import (
    SunburstNode,
    build_gauge_bullet_figure,
    build_sunburst_figure,
)
from pfetl_analytics_studio.ui.formatting import format_currency, format_percent
from pfetl_analytics_studio.ui.theme import CHART_ROLE_COLORS, ChartColorRole


class ExpenseMonthlyProto(Protocol):
    """Structural protocol for monthly expense composition & real core rows."""

    @property
    def month_end(self) -> date:
        """Month-end date."""
        ...

    @property
    def total_expense(self) -> float:
        """Total monthly expense."""
        ...

    @property
    def core_expense(self) -> float | None:
        """Core essential expense."""
        ...

    @property
    def non_core_expense(self) -> float | None:
        """Non-core lifestyle expense."""
        ...

    @property
    def cash_expense(self) -> float | None:
        """Cash/card settled expense."""
        ...

    @property
    def non_cash_expense(self) -> float | None:
        """Non-cash amortization/depreciation expense."""
        ...

    @property
    def inflation_adjusted_core(self) -> float | None:
        """Inflation-adjusted core expense."""
        ...

    @property
    def real_core_growth_pct(self) -> float | None:
        """Real core expense growth fraction."""
        ...

    @property
    def trailing_3m_avg(self) -> float | None:
        """Trailing 3-month average spend."""
        ...


class ExpenseCategoryProto(Protocol):
    """Structural protocol for category-level expense breakdown rows."""

    @property
    def category_id(self) -> str:
        """Category ID."""
        ...

    @property
    def category_name(self) -> str:
        """Category name."""
        ...

    @property
    def category_group(self) -> str:
        """Expense group name."""
        ...

    @property
    def spend_type(self) -> str:
        """Fixed or Variable."""
        ...

    @property
    def is_core(self) -> bool:
        """Core flag."""
        ...

    @property
    def is_discretionary(self) -> bool:
        """Discretionary flag."""
        ...

    @property
    def amount(self) -> float:
        """Period spend total."""
        ...

    @property
    def share_pct(self) -> float | None:
        """Share of gross positive spend."""
        ...


class ExpenseAccountProto(Protocol):
    """Structural protocol for payment/funding account mix rows."""

    @property
    def account_name(self) -> str:
        """Funding account name."""
        ...

    @property
    def amount(self) -> float:
        """Total spend amount."""
        ...

    @property
    def share_pct(self) -> float | None:
        """Share of total Silver expense."""
        ...

    @property
    def tx_count(self) -> int:
        """Transaction count."""
        ...


class ExpenseHeatmapProto(Protocol):
    """Structural protocol for Month × Expense Group heatmap matrix."""

    @property
    def months(self) -> tuple[str, ...]:
        """Ordered year-month labels."""
        ...

    @property
    def groups(self) -> tuple[str, ...]:
        """Ordered expense group labels."""
        ...

    @property
    def matrix(self) -> tuple[tuple[float | None, ...], ...]:
        """2D spend matrix."""
        ...


def build_expense_core_trend_figure(
    points: Sequence[ExpenseMonthlyProto],
    *,
    currency_id: str = "INR_INR",
) -> dict[str, Any] | None:
    """Build stacked Core vs Non-Core Expense bars with Trailing 3M Avg trend line."""
    if not points:
        return None
    dates = [pt.month_end.isoformat() for pt in points]
    core_vals = [round(pt.core_expense or 0.0, 2) for pt in points]
    nc_vals = [round(pt.non_core_expense or 0.0, 2) for pt in points]
    t3m_vals = [
        round(pt.trailing_3m_avg, 2) if pt.trailing_3m_avg is not None else None for pt in points
    ]
    tot_vals = [round(pt.total_expense, 2) for pt in points]

    traces: list[dict[str, Any]] = [
        {
            "type": "bar",
            "name": "Core Essentials",
            "x": dates,
            "y": core_vals,
            "customdata": [format_currency(v, currency_id, compact=True) for v in core_vals],
            "hovertemplate": "Core: <b>%{customdata}</b><extra></extra>",
            "marker": {"color": "rgba(59, 130, 246, 0.80)"},
        },
        {
            "type": "bar",
            "name": "Non-Core & Lifestyle",
            "x": dates,
            "y": nc_vals,
            "customdata": [format_currency(v, currency_id, compact=True) for v in nc_vals],
            "hovertemplate": "Non-Core: <b>%{customdata}</b><extra></extra>",
            "marker": {"color": "rgba(251, 191, 36, 0.82)"},
        },
    ]
    all_y = [*tot_vals, *core_vals]
    if any(v is not None for v in t3m_vals):
        all_y.extend(v for v in t3m_vals if v is not None)
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Trailing 3M Avg",
                "x": dates,
                "y": t3m_vals,
                "customdata": [
                    format_currency(v, currency_id, compact=True) if v is not None else "—"
                    for v in t3m_vals
                ],
                "hovertemplate": "3M Avg: <b>%{customdata}</b><extra></extra>",
                "line": {"color": CHART_ROLE_COLORS[ChartColorRole.NEGATIVE], "width": 2.4},
                "marker": {"size": 5},
            }
        )
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(all_y, currency_id, include_zero=True),
            barmode="stack",
        ),
        "config": chart_config("cockpit"),
    }


def build_expense_real_vs_nominal_figure(
    points: Sequence[ExpenseMonthlyProto],
    *,
    currency_id: str = "INR_INR",
) -> dict[str, Any] | None:
    """Build Nominal vs Inflation-Adjusted Core Expense lines with Real Growth % overlay."""
    real_pts = [pt for pt in points if pt.inflation_adjusted_core is not None]
    if not real_pts:
        return None
    dates = [pt.month_end.isoformat() for pt in real_pts]
    nom_vals = [round(pt.core_expense or 0.0, 2) for pt in real_pts]
    real_vals = [round(float(pt.inflation_adjusted_core or 0.0), 2) for pt in real_pts]
    growth_vals = [
        round(pt.real_core_growth_pct * 100.0, 2) if pt.real_core_growth_pct is not None else None
        for pt in real_pts
    ]

    traces: list[dict[str, Any]] = [
        {
            "type": "scatter",
            "mode": "lines+markers",
            "name": "Nominal Core",
            "x": dates,
            "y": nom_vals,
            "customdata": [format_currency(v, currency_id, compact=True) for v in nom_vals],
            "hovertemplate": "Nominal Core: <b>%{customdata}</b><extra></extra>",
            "line": {"color": CHART_ROLE_COLORS[ChartColorRole.ACTUAL], "width": 2.6},
            "marker": {"size": 5},
        },
        {
            "type": "scatter",
            "mode": "lines+markers",
            "name": "Inflation-Adjusted Core",
            "x": dates,
            "y": real_vals,
            "customdata": [format_currency(v, currency_id, compact=True) for v in real_vals],
            "hovertemplate": "Real Core: <b>%{customdata}</b><extra></extra>",
            "line": {
                "color": CHART_ROLE_COLORS[ChartColorRole.POSITIVE],
                "width": 2.4,
                "dash": "dot",
            },
            "marker": {"size": 5},
        },
    ]
    y2_ticks = (
        numeric_ticks(growth_vals, suffix="%") if any(v is not None for v in growth_vals) else None
    )
    if y2_ticks is not None:
        traces.append(
            {
                "type": "scatter",
                "mode": "lines",
                "name": "Real Core Growth %",
                "x": dates,
                "y": growth_vals,
                "yaxis": "y2",
                "customdata": [
                    format_percent(pt.real_core_growth_pct, decimals=1, signed=True)
                    for pt in real_pts
                ],
                "hovertemplate": "Real Growth: <b>%{customdata}</b><extra></extra>",
                "line": {"color": CHART_ROLE_COLORS[ChartColorRole.TARGET], "width": 2.0},
            }
        )
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks([*nom_vals, *real_vals], currency_id),
            y2_ticks=y2_ticks,
        ),
        "config": chart_config("cockpit"),
    }


def build_expense_cash_vs_noncash_figure(
    points: Sequence[ExpenseMonthlyProto],
    *,
    currency_id: str = "INR_INR",
) -> dict[str, Any] | None:
    """Build monthly Cash Spend vs Non-Cash Amortization/Depreciation stacked bars."""
    if not points:
        return None
    dates = [pt.month_end.isoformat() for pt in points]
    cash_vals = [
        round(pt.cash_expense if pt.cash_expense is not None else pt.total_expense, 2)
        for pt in points
    ]
    nc_vals = [round(pt.non_cash_expense or 0.0, 2) for pt in points]
    traces: list[dict[str, Any]] = [
        {
            "type": "bar",
            "name": "Cash / Card Spend",
            "x": dates,
            "y": cash_vals,
            "customdata": [format_currency(v, currency_id, compact=True) for v in cash_vals],
            "hovertemplate": "Cash Spend: <b>%{customdata}</b><extra></extra>",
            "marker": {"color": "rgba(56, 189, 248, 0.80)"},
        },
        {
            "type": "bar",
            "name": "Non-Cash (Amort / Dep)",
            "x": dates,
            "y": nc_vals,
            "customdata": [format_currency(v, currency_id, compact=True) for v in nc_vals],
            "hovertemplate": "Non-Cash: <b>%{customdata}</b><extra></extra>",
            "marker": {"color": "rgba(192, 132, 252, 0.78)"},
        },
    ]
    totals = [c + n for c, n in zip(cash_vals, nc_vals, strict=True)]
    return {
        "data": traces,
        "layout": studio_plotly_layout(
            y_ticks=currency_ticks(totals, currency_id, include_zero=True),
            barmode="stack",
        ),
        "config": chart_config("cockpit"),
    }


def build_expense_treemap_figure(
    category_rows: Sequence[ExpenseCategoryProto],
    *,
    currency_id: str = "INR_INR",
) -> dict[str, Any] | None:
    """Build Expense Group → Category hierarchy treemap for positive period spend."""
    pos_rows = [r for r in category_rows if r.amount > 0]
    if not pos_rows:
        return None
    total_pos = sum(r.amount for r in pos_rows)
    grp_sums: dict[str, float] = {}
    for r in pos_rows:
        grp_sums[r.category_group] = grp_sums.get(r.category_group, 0.0) + r.amount

    nodes: list[TreemapNode] = [
        TreemapNode(
            node_id="exp_root",
            label="Total Spend",
            parent_id="",
            value=total_pos,
            share_pct=1.0,
            key="ALL",
        )
    ]
    for grp, gval in sorted(grp_sums.items(), key=lambda kv: kv[1], reverse=True):
        nodes.append(
            TreemapNode(
                node_id=f"grp:{grp}",
                label=grp,
                parent_id="exp_root",
                value=gval,
                share_pct=(gval / total_pos) if total_pos > 0 else None,
                key=grp,
            )
        )
    for r in pos_rows:
        nodes.append(
            TreemapNode(
                node_id=f"cat:{r.category_group}:{r.category_id}",
                label=r.category_name,
                parent_id=f"grp:{r.category_group}",
                value=r.amount,
                share_pct=r.share_pct,
                key=r.category_name,
            )
        )
    return build_treemap_figure(nodes, currency_id=currency_id, height=340)


def build_expense_heatmap_figure(
    heatmap: ExpenseHeatmapProto,
    *,
    currency_id: str = "INR_INR",
) -> dict[str, Any] | None:
    """Build Month × Expense Group spend intensity heatmap."""
    if not heatmap.months or not heatmap.groups or not heatmap.matrix:
        return None
    return build_heatmap_figure(
        heatmap.months,
        heatmap.groups,
        heatmap.matrix,
        currency_id=currency_id,
        is_currency=True,
        height=340,
        interaction_mode="analytical",
    )


def build_expense_category_bars_figure(
    rows: Sequence[ExpenseCategoryProto],
    *,
    currency_id: str = "INR_INR",
) -> dict[str, Any] | None:
    """Build Pareto horizontal Expense Category bars + cumulative % line with drill keys."""
    if not rows:
        return None
    pos = [r for r in rows if r.amount > 0][:10]
    neg = [r for r in rows if r.amount < 0][-2:]
    ordered = list(reversed([*pos, *neg]))
    labels = [r.category_name for r in ordered]
    amounts = [round(r.amount, 2) for r in ordered]
    colors = [
        "rgba(52, 211, 153, 0.80)"
        if r.amount < 0
        else ("rgba(59, 130, 246, 0.82)" if r.is_core else "rgba(251, 191, 36, 0.82)")
        for r in ordered
    ]
    customdata = [
        {
            "key": r.category_name,
            "group": r.category_group,
            "display": (
                f"{format_currency(r.amount, currency_id, compact=True, signed=r.amount < 0)} | "
                f"{r.category_group} · {'Core' if r.is_core else 'Non-Core'} · {r.spend_type}"
                + (
                    f" ({format_percent(r.share_pct, decimals=1)})"
                    if r.share_pct is not None
                    else ""
                )
            ),
        }
        for r in ordered
    ]
    traces: list[dict[str, Any]] = [
        {
            "type": "bar",
            "orientation": "h",
            "name": "Spend",
            "y": labels,
            "x": amounts,
            "customdata": customdata,
            "hovertemplate": "<b>%{y}</b>: %{customdata.display}<extra></extra>",
            "marker": {"color": colors},
        }
    ]
    layout = studio_plotly_layout(
        height=360,
        horizontal_bars=True,
        x_currency_ticks=currency_ticks(amounts, currency_id, include_zero=True),
    )
    # Cumulative % Pareto line derived strictly from positive displayed rows (largest -> smallest)
    total_pos = sum(r.amount for r in pos)
    if total_pos > 0.0:
        cum_labels: list[str] = []
        cum_pcts: list[float] = []
        running = 0.0
        for r in pos:
            running += r.amount
            cum_labels.append(r.category_name)
            cum_pcts.append(round((running / total_pos) * 100.0, 2))
        traces.append(
            {
                "type": "scatter",
                "mode": "lines+markers",
                "name": "Cumulative Share %",
                "xaxis": "x2",
                "y": cum_labels,
                "x": cum_pcts,
                "line": {"color": "#F59E0B", "width": 2.2},
                "marker": {"color": "#F59E0B", "size": 6},
                "hovertemplate": "<b>%{y}</b><br>Cumulative Share: <b>%{x:.1f}%</b><extra></extra>",
            }
        )
        layout["xaxis2"] = {
            "overlaying": "x",
            "side": "top",
            "range": [0, 105],
            "ticksuffix": "%",
            "showgrid": False,
            "tickfont": {"size": 10, "color": "#F59E0B"},
            "linecolor": "rgba(245, 158, 11, 0.30)",
        }
        layout["margin"]["t"] = 44
    return {
        "data": traces,
        "layout": layout,
        "config": chart_config("cockpit"),
    }


def build_expense_account_mix_figure(
    points: Sequence[ExpenseAccountProto],
    *,
    currency_id: str = "INR_INR",
) -> dict[str, Any] | None:
    """Build Payment Source / Funding Account Donut chart from Silver expenses."""
    if not points:
        return None
    ordered = sorted(points[:8], key=lambda pt: pt.amount, reverse=True)
    labels = [pt.account_name for pt in ordered]
    amounts = [max(0.0, round(pt.amount, 2)) for pt in ordered]
    total_amt = sum(pt.amount for pt in ordered)
    hovers = [
        (
            f"{format_currency(pt.amount, currency_id, compact=True)} | "
            f"{pt.tx_count} txns"
            + (f" ({format_percent(pt.share_pct, decimals=1)})" if pt.share_pct is not None else "")
        )
        for pt in ordered
    ]
    traces: list[dict[str, Any]] = [
        {
            "type": "pie",
            "hole": 0.56,
            "labels": labels,
            "values": amounts,
            "customdata": hovers,
            "textinfo": "percent",
            "textposition": "inside",
            "insidetextorientation": "horizontal",
            "automargin": True,
            "hovertemplate": "<b>%{label}</b><br>%{customdata}<extra></extra>",
            "marker": {
                "colors": [
                    "#F87171",
                    "#FB923C",
                    "#FBBF24",
                    "#C084FC",
                    "#60A5FA",
                    "#38BDF8",
                    "#F472B6",
                    "#94A3B8",
                ],
                "line": {"color": "#111827", "width": 2},
            },
        }
    ]
    layout = studio_plotly_layout()
    layout["margin"] = {"l": 16, "r": 24, "t": 24, "b": 24}
    layout["showlegend"] = True
    layout["legend"] = {
        "orientation": "v",
        "x": 1.02,
        "y": 0.5,
        "yanchor": "middle",
        "font": {"size": 11, "color": "#CBD5E1"},
    }
    layout["annotations"] = [
        {
            "text": (
                f"<b>{format_currency(total_amt, currency_id, compact=True)}</b>"
                "<br><span style='font-size:11px;color:#94A3B8'>Outflows</span>"
            ),
            "x": 0.5,
            "y": 0.5,
            "font": {"size": 13, "color": "#F8FAFC"},
            "showarrow": False,
        }
    ]
    return {
        "data": traces,
        "layout": layout,
        "config": chart_config("cockpit"),
    }


def build_expense_sunburst_figure(
    points: Sequence[Any],
    *,
    currency_id: str = "INR_INR",
) -> dict[str, Any] | None:
    """Build Lifestyle Spend Sunburst: Total -> Core/Non-Core -> Fixed/Variable -> Group."""
    pos = [pt for pt in points if pt.amount > 0]
    if not pos:
        return None
    total = sum(pt.amount for pt in pos)
    if total <= 0:
        return None
    core_map: dict[str, float] = {}
    type_map: dict[tuple[str, str], float] = {}
    grp_map: dict[tuple[str, str, str], float] = {}
    for pt in pos:
        core_lbl = "Core Essentials" if pt.is_core else "Non-Core Lifestyle"
        stype = pt.spend_type or "Variable"
        grp = pt.category_group or "General"
        core_map[core_lbl] = core_map.get(core_lbl, 0.0) + pt.amount
        type_map[(core_lbl, stype)] = type_map.get((core_lbl, stype), 0.0) + pt.amount
        grp_map[(core_lbl, stype, grp)] = grp_map.get((core_lbl, stype, grp), 0.0) + pt.amount

    nodes: list[SunburstNode] = [
        SunburstNode("root", "Total Spend", "", total, share_pct=1.0, color="#1E293B")
    ]
    for core_lbl, cval in sorted(core_map.items(), key=lambda x: x[1], reverse=True):
        c_col = "#38BDF8" if core_lbl == "Core Essentials" else "#F472B6"
        nodes.append(
            SunburstNode(
                f"core:{core_lbl}", core_lbl, "root", cval, share_pct=cval / total, color=c_col
            )
        )
    for (core_lbl, stype), tval in type_map.items():
        t_col = "#FBBF24" if stype.lower() == "fixed" else "#34D399"
        nodes.append(
            SunburstNode(
                f"t:{core_lbl}:{stype}",
                stype,
                f"core:{core_lbl}",
                tval,
                share_pct=tval / total,
                color=t_col,
            )
        )
    for (core_lbl, stype, grp), gval in grp_map.items():
        nodes.append(
            SunburstNode(
                f"g:{core_lbl}:{stype}:{grp}",
                grp,
                f"t:{core_lbl}:{stype}",
                gval,
                share_pct=gval / total,
            )
        )
    return build_sunburst_figure(nodes, currency_id=currency_id, height=350)


def build_expense_core_gauge_figure(points: Sequence[Any]) -> dict[str, Any] | None:
    """Build Core Essentials Share % gauge against 60% structural budget guideline."""
    if not points:
        return None
    tot_core = sum(float(getattr(p, "core_expense", 0.0) or 0.0) for p in points)
    tot_nc = sum(float(getattr(p, "non_core_expense", 0.0) or 0.0) for p in points)
    tot = tot_core + tot_nc
    if tot <= 0:
        return None
    core_pct = (tot_core / tot) * 100.0
    return build_gauge_bullet_figure(
        core_pct,
        title="Core Essentials Share (60% Guideline)",
        max_value=100.0,
        target_value=60.0,
        suffix="%",
        steps=(
            (0.0, 60.0, "rgba(52, 211, 153, 0.22)"),
            (60.0, 80.0, "rgba(251, 191, 36, 0.22)"),
            (80.0, 100.0, "rgba(248, 113, 113, 0.22)"),
        ),
        bar_color="#38BDF8",
        hover_summary="Core Essentials as % of Total Spend (Core + Non-Core). Green <= 60%, Amber 60-80%, Red > 80%.",
        height=320,
    )
