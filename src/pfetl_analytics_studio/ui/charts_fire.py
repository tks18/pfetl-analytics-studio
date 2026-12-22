"""Dark Plotly chart builders for FIRE & Simulation Analytics.

Forbidden: Does not import `pfetl_analytics_studio.analytics` or `data/`.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from typing import Any, Protocol

from pfetl_analytics_studio.ui.charts import (
    chart_config,
    currency_ticks,
    numeric_ticks,
    studio_plotly_layout,
)
from pfetl_analytics_studio.ui.charts_diagrams import (
    build_fan_band_figure,
    build_gauge_bullet_figure,
)
from pfetl_analytics_studio.ui.formatting import format_currency
from pfetl_analytics_studio.ui.theme import CHART_ROLE_COLORS, ChartColorRole, StudioColor


class _FireGaugeTarget(Protocol):
    target_fi_today: float
    fi_gap: float
    lean_fi_today: float
    coast_fi_today: float


class _FirePointLike(Protocol):
    month_start_date: date
    year_month: str
    total_income: float
    total_cash_income: float
    trailing_6m_avg_spend: float
    trailing_12m_avg_spend: float
    trailing_6m_avg_savings: float
    trailing_12m_avg_savings: float
    target_fi_today: float
    coast_fi_today: float
    lean_fi_today: float
    target_fi_total_future_nominal: float
    fi_gap: float
    fi_gap_monthly_trend: float | None
    terminal_wealth_nominal_p50: float
    real_return_assumed_pct: float | None
    wealth_velocity: float | None
    wealth_acceleration: float | None
    real_nw_cagr_3y: float | None
    current_fi_coverage_pct: float | None
    estimated_months_to_fi_linear: float | None
    months_to_fi_conservative_p90: float | None
    months_to_fi_base_p50: float | None
    months_to_fi_aggressive_p10: float | None
    probability_of_success_pct: float | None
    years_to_fi_p50: float | None
    runway_months_linear: float | None
    runway_months_stressed_p10: float | None
    runway_months_base_p50: float | None
    withdrawal_rate_if_retired_now: float | None
    savings_rate_required: float | None
    savings_rate_actual: float | None
    fi_velocity: float | None


def _pct(val: float | None) -> float | None:
    """Convert fractional ratio to percentage points (safe above 150% too)."""
    if val is None:
        return None
    return float(val) * 100.0 if abs(float(val)) <= 5.0 else float(val)


def _months(points: Sequence[_FirePointLike]) -> list[str]:
    return [p.month_start_date.strftime("%b '%y") for p in points]


def _fmt_curr_list(
    vals: Sequence[float | None], currency_id: str, *, signed: bool = False
) -> list[str]:
    return [
        format_currency(v, currency_id, compact=True, signed=signed) if v is not None else "—"
        for v in vals
    ]


def _fmt_pct_list(vals: Sequence[float | None], *, suffix: str = "%") -> list[str]:
    return [f"{v:,.1f}{suffix}" if v is not None else "—" for v in vals]


def build_fire_milestones_gauge_figure(
    latest: _FireGaugeTarget | None, *, currency_id: str = "INR_INR"
) -> dict[str, Any] | None:
    """Build FI Milestones radial gauge showing Lean FI, Coast FI, and Target FI progress."""
    if latest is None or latest.target_fi_today <= 0:
        return None
    current = max(latest.target_fi_today - latest.fi_gap, 0.0)
    target = float(latest.target_fi_today)
    cov_pct = (current / target) * 100.0 if target > 0 else 0.0
    lean_pct = min(100.0, max(0.0, (latest.lean_fi_today / target) * 100.0))
    coast_pct = min(100.0, max(lean_pct, (latest.coast_fi_today / target) * 100.0))
    max_axis = max(100.0, round(cov_pct * 1.15, 0))
    return build_gauge_bullet_figure(
        cov_pct,
        title=(
            f"Current {format_currency(current, currency_id, compact=True)} vs "
            f"Target {format_currency(target, currency_id, compact=True)}"
        ),
        max_value=max_axis,
        target_value=100.0,
        suffix="%",
        steps=(
            (0.0, lean_pct, "rgba(168, 85, 247, 0.24)"),
            (lean_pct, coast_pct, "rgba(56, 189, 248, 0.24)"),
            (coast_pct, max_axis, "rgba(52, 211, 153, 0.22)"),
        ),
        bar_color=StudioColor.SUCCESS.value,
        hover_summary=(
            f"Lean FI: {lean_pct:.1f}% ({format_currency(latest.lean_fi_today, currency_id, compact=True)}) · "
            f"Coast FI: {coast_pct:.1f}% ({format_currency(latest.coast_fi_today, currency_id, compact=True)})"
        ),
        height=250,
    )


def build_fire_corpus_targets_figure(
    points: Sequence[_FirePointLike], *, currency_id: str = "INR_INR"
) -> dict[str, Any]:
    """Build horizontal milestone/bullet progression comparing Current Corpus vs FI targets."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="linear")}
    latest = points[-1]
    current_corpus = max(float(latest.target_fi_today) - float(latest.fi_gap), 0.0)
    lean = float(latest.lean_fi_today)
    coast = float(latest.coast_fi_today)
    target = float(latest.target_fi_today)

    milestones = [
        ("Full Target FI", target, CHART_ROLE_COLORS[ChartColorRole.TARGET]),
        ("Coast FI", coast, StudioColor.ACC_HOV.value),
        ("Lean FI", lean, StudioColor.RECOVERY.value),
    ]
    # Reverse so Lean FI -> Coast FI -> Full Target FI reads bottom-to-top or ascending by size
    milestones.sort(key=lambda item: item[1])
    labels = [m[0] for m in milestones]
    vals = [m[1] for m in milestones]
    colors = [m[2] for m in milestones]
    all_vals = [0.0, current_corpus, *vals]
    x_max = max(all_vals, default=1.0) or 1.0
    text_labels = [
        (
            f" {format_currency(v, currency_id, compact=True)}"
            f" ({(current_corpus / v) * 100.0:.0f}%)"
            if v > 0
            else f" {format_currency(v, currency_id, compact=True)}"
        )
        for v in vals
    ]
    layout = studio_plotly_layout(
        height=340,
        horizontal_bars=True,
        x_currency_ticks=currency_ticks(all_vals, currency_id, include_zero=True),
    )
    layout["yaxis"]["showgrid"] = True
    layout["yaxis"]["gridcolor"] = "rgba(148, 163, 184, 0.10)"
    layout["xaxis"]["range"] = [0.0, x_max * 1.24]
    layout["margin"]["r"] = 90
    layout["shapes"] = [
        {
            "type": "line",
            "x0": current_corpus,
            "x1": current_corpus,
            "y0": -0.5,
            "y1": len(labels) - 0.5,
            "line": {"color": StudioColor.SUCCESS.value, "width": 2.6, "dash": "dash"},
        }
    ]
    layout["annotations"] = [
        {
            "x": current_corpus,
            "y": len(labels) - 0.45,
            "xref": "x",
            "yref": "y",
            "text": f"Current: {format_currency(current_corpus, currency_id, compact=True)}",
            "showarrow": False,
            "yanchor": "bottom",
            "font": {"size": 11, "color": StudioColor.SUCCESS.value},
        }
    ]
    return {
        "data": [
            {
                "type": "bar",
                "orientation": "h",
                "name": "FI Milestone Target",
                "y": labels,
                "x": vals,
                "text": text_labels,
                "textposition": "outside",
                "textfont": {"size": 10, "color": "#CBD5E1"},
                "cliponaxis": False,
                "marker": {"color": colors, "opacity": 0.45},
                "customdata": _fmt_curr_list(vals, currency_id),
                "hovertemplate": "<b>%{y}</b>: %{customdata}<extra></extra>",
            },
            {
                "type": "scatter",
                "mode": "markers",
                "name": "Current Corpus",
                "x": [current_corpus] * len(labels),
                "y": labels,
                "marker": {
                    "color": StudioColor.SUCCESS.value,
                    "size": 12,
                    "symbol": "diamond",
                    "line": {"color": "#0F172A", "width": 1.2},
                },
                "customdata": [format_currency(current_corpus, currency_id, compact=True)]
                * len(labels),
                "hovertemplate": "<b>Current Corpus</b>: %{customdata}<extra></extra>",
            },
        ],
        "layout": layout,
        "config": chart_config("cockpit"),
    }


def build_fire_gap_coverage_figure(
    points: Sequence[_FirePointLike], *, currency_id: str = "INR_INR"
) -> dict[str, Any]:
    """Plot monthly FI Corpus Gap bars with FI Coverage % trend on secondary axis."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    gaps = [p.fi_gap for p in points]
    covs = [_pct(p.current_fi_coverage_pct) for p in points]
    y_t = currency_ticks(gaps, currency_id, include_zero=True)
    return {
        "data": [
            {
                "type": "bar",
                "x": xs,
                "y": gaps,
                "name": "FI Gap",
                "customdata": _fmt_curr_list(gaps, currency_id),
                "hovertemplate": "FI Gap: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "rgba(245, 158, 11, 0.55)"},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": covs,
                "name": "FI Coverage %",
                "mode": "lines+markers",
                "yaxis": "y2",
                "customdata": _fmt_pct_list(covs),
                "hovertemplate": "FI Coverage: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.SUCCESS.value, "width": 2.4},
                "marker": {"size": 5},
            },
        ],
        "layout": studio_plotly_layout(
            height=340,
            y_ticks=y_t,
            y2_ticks=numeric_ticks(covs, suffix="%"),
            x_axis_type="category",
        ),
        "config": chart_config("cockpit"),
    }


def build_fire_monte_carlo_band_figure(points: Sequence[_FirePointLike]) -> dict[str, Any]:
    """Plot Monte Carlo months-to-FI P10/P50/P90 shaded fan cone alongside linear estimate."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    p10 = [p.months_to_fi_aggressive_p10 for p in points]
    p50 = [p.months_to_fi_base_p50 for p in points]
    p90 = [p.months_to_fi_conservative_p90 for p in points]
    lin = [p.estimated_months_to_fi_linear for p in points]
    fig = build_fan_band_figure(
        xs,
        p10,
        p50,
        p90,
        p10_name="Aggressive (P10)",
        p50_name="Base (P50)",
        p90_name="Conservative (P90)",
        extra_traces=[
            {
                "type": "scatter",
                "x": xs,
                "y": lin,
                "name": "Linear Estimate",
                "mode": "lines",
                "customdata": _fmt_pct_list(lin, suffix=" mos"),
                "hovertemplate": "Linear Estimate: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.DIM.value, "width": 1.6, "dash": "dash"},
            }
        ],
        y_suffix=" mos",
        x_axis_type="category",
        height=340,
    )
    if fig is None:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    fig["layout"]["yaxis"]["title"] = {
        "text": "Months to FI",
        "font": {"size": 11, "color": StudioColor.MUTED.value},
    }
    return fig


def build_fire_probability_trend_figure(points: Sequence[_FirePointLike]) -> dict[str, Any]:
    """Plot Monte Carlo probability of success % over time."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    probs = [_pct(p.probability_of_success_pct) for p in points]
    layout = studio_plotly_layout(height=340, y_suffix="%", x_axis_type="category")
    layout["yaxis"]["range"] = [0, 105]
    layout["shapes"] = [
        {
            "type": "line",
            "xref": "paper",
            "x0": 0,
            "x1": 1,
            "y0": 85.0,
            "y1": 85.0,
            "line": {"color": StudioColor.WARNING.value, "width": 1.4, "dash": "dot"},
        }
    ]
    layout["annotations"] = [
        {
            "xref": "paper",
            "x": 0.99,
            "xanchor": "right",
            "yref": "y",
            "y": 85.0,
            "yanchor": "bottom",
            "text": "85% High-Confidence Target",
            "showarrow": False,
            "font": {"color": StudioColor.WARNING.value, "size": 10.5},
        }
    ]
    return {
        "data": [
            {
                "type": "scatter",
                "x": xs,
                "y": probs,
                "name": "Conditional Retirement Success %",
                "mode": "lines+markers",
                "fill": "tozeroy",
                "fillcolor": "rgba(16, 185, 129, 0.16)",
                "customdata": _fmt_pct_list(probs),
                "hovertemplate": "Conditional Retirement Success: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.SUCCESS.value, "width": 2.5},
                "marker": {"size": 5},
            }
        ],
        "layout": layout,
        "config": chart_config("cockpit"),
    }


def build_fire_future_terminal_figure(
    points: Sequence[_FirePointLike], *, currency_id: str = "INR_INR"
) -> dict[str, Any]:
    """Compare Terminal Wealth (P50 Nominal) against Future Nominal FI Target."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    term = [p.terminal_wealth_nominal_p50 for p in points]
    fut = [p.target_fi_total_future_nominal for p in points]
    y_t = currency_ticks(term + fut, currency_id, include_zero=True)
    return {
        "data": [
            {
                "type": "scatter",
                "x": xs,
                "y": term,
                "name": "Terminal Wealth (P50)",
                "mode": "lines+markers",
                "fill": "tozeroy",
                "fillcolor": "rgba(56, 189, 248, 0.12)",
                "customdata": _fmt_curr_list(term, currency_id),
                "hovertemplate": "Terminal Wealth (P50): <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.ACC_HOV.value, "width": 2.4},
                "marker": {"size": 5},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": fut,
                "name": "Future Nominal FI Target",
                "mode": "lines",
                "customdata": _fmt_curr_list(fut, currency_id),
                "hovertemplate": "Future FI Target: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.WARNING.value, "width": 2.2, "dash": "dash"},
            },
        ],
        "layout": studio_plotly_layout(height=340, y_ticks=y_t, x_axis_type="category"),
        "config": chart_config("cockpit"),
    }


def build_fire_horizon_years_figure(
    points: Sequence[_FirePointLike], *, currency_id: str = "INR_INR"
) -> dict[str, Any]:
    """Plot Years to FI (P50) line and Monthly FI Gap Compression bars."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    trends = [p.fi_gap_monthly_trend or 0.0 for p in points]
    yrs = [p.years_to_fi_p50 for p in points]
    y_t = currency_ticks(trends, currency_id, include_zero=True)
    return {
        "data": [
            {
                "type": "bar",
                "x": xs,
                "y": trends,
                "name": "FI Gap Monthly Delta",
                "customdata": _fmt_curr_list(trends, currency_id, signed=True),
                "hovertemplate": "FI Gap Δ: <b>%{customdata}</b><extra></extra>",
                "marker": {
                    "color": [
                        StudioColor.SUCCESS.value if v <= 0 else StudioColor.ERROR.value
                        for v in trends
                    ]
                },
            },
            {
                "type": "scatter",
                "x": xs,
                "y": yrs,
                "name": "Years to FI (P50)",
                "mode": "lines+markers",
                "yaxis": "y2",
                "customdata": _fmt_pct_list(yrs, suffix=" yrs"),
                "hovertemplate": "Years to FI (P50): <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.RECOVERY.value, "width": 2.4},
                "marker": {"size": 5},
            },
        ],
        "layout": studio_plotly_layout(
            height=340,
            y_ticks=y_t,
            y2_ticks=numeric_ticks(yrs, suffix="y"),
            x_axis_type="category",
        ),
        "config": chart_config("cockpit"),
    }


def build_fire_runway_comparison_figure(points: Sequence[_FirePointLike]) -> dict[str, Any]:
    """Plot Linear, Base (P50), and Stressed (P10) portfolio runway months."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    r_lin = [p.runway_months_linear for p in points]
    r_p50 = [p.runway_months_base_p50 for p in points]
    r_p10 = [p.runway_months_stressed_p10 for p in points]
    layout = studio_plotly_layout(
        height=340,
        y_ticks=numeric_ticks([*r_lin, *r_p50, *r_p10], suffix=" mos"),
        x_axis_type="category",
    )
    layout["yaxis"]["title"] = {
        "text": "Runway (Months)",
        "font": {"size": 11, "color": StudioColor.MUTED.value},
    }
    return {
        "data": [
            {
                "type": "scatter",
                "x": xs,
                "y": r_lin,
                "name": "Linear Runway",
                "mode": "lines",
                "customdata": _fmt_pct_list(r_lin, suffix=" mos"),
                "hovertemplate": "Linear Runway: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.ACC_HOV.value, "width": 2.0, "dash": "dash"},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": r_p50,
                "name": "Base Runway (P50)",
                "mode": "lines+markers",
                "customdata": _fmt_pct_list(r_p50, suffix=" mos"),
                "hovertemplate": "Base Runway (P50): <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.SUCCESS.value, "width": 2.5},
                "marker": {"size": 5},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": r_p10,
                "name": "Stressed Runway (P10)",
                "mode": "lines",
                "fill": "tozeroy",
                "fillcolor": "rgba(239, 68, 68, 0.12)",
                "customdata": _fmt_pct_list(r_p10, suffix=" mos"),
                "hovertemplate": "Stressed Runway (P10): <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.ERROR.value, "width": 2.0},
            },
        ],
        "layout": layout,
        "config": chart_config("cockpit"),
    }


def build_fire_savings_rate_figure(points: Sequence[_FirePointLike]) -> dict[str, Any]:
    """Plot Actual vs Required Savings Rate % and implied Withdrawal Rate %."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    s_act = [_pct(p.savings_rate_actual) for p in points]
    s_req = [_pct(p.savings_rate_required) for p in points]
    swr = [_pct(p.withdrawal_rate_if_retired_now) for p in points]
    layout = studio_plotly_layout(
        height=340,
        y_ticks=numeric_ticks([*s_act, *s_req], suffix="%"),
        y2_ticks=numeric_ticks(swr, suffix="%"),
        x_axis_type="category",
    )
    layout["yaxis"]["title"] = {
        "text": "Savings Rate %",
        "font": {"size": 11, "color": StudioColor.MUTED.value},
    }
    if "yaxis2" in layout:
        layout["yaxis2"]["title"] = {
            "text": "SWR %",
            "font": {"size": 11, "color": StudioColor.MUTED.value},
        }
    return {
        "data": [
            {
                "type": "scatter",
                "x": xs,
                "y": s_act,
                "name": "Actual Savings Rate %",
                "mode": "lines+markers",
                "customdata": _fmt_pct_list(s_act),
                "hovertemplate": "Actual Savings Rate: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.SUCCESS.value, "width": 2.4},
                "marker": {"size": 5},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": s_req,
                "name": "Required Savings Rate %",
                "mode": "lines",
                "customdata": _fmt_pct_list(s_req),
                "hovertemplate": "Required Savings Rate: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.WARNING.value, "width": 2.2, "dash": "dash"},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": swr,
                "name": "SWR if Retired Now %",
                "mode": "lines",
                "yaxis": "y2",
                "customdata": _fmt_pct_list(swr),
                "hovertemplate": "SWR if Retired Now: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.RECOVERY.value, "width": 1.8, "dash": "dot"},
            },
        ],
        "layout": layout,
        "config": chart_config("cockpit"),
    }


def build_fire_spend_vs_savings_figure(
    points: Sequence[_FirePointLike], *, currency_id: str = "INR_INR"
) -> dict[str, Any]:
    """Compare trailing 6m/12m average spend against trailing 6m/12m average savings."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    s6 = [p.trailing_6m_avg_spend for p in points]
    sav6 = [p.trailing_6m_avg_savings for p in points]
    s12 = [p.trailing_12m_avg_spend for p in points]
    sav12 = [p.trailing_12m_avg_savings for p in points]
    y_t = currency_ticks(s6 + sav6 + s12 + sav12, currency_id, include_zero=True)
    return {
        "data": [
            {
                "type": "bar",
                "x": xs,
                "y": s6,
                "name": "Trailing 6M Spend",
                "customdata": _fmt_curr_list(s6, currency_id),
                "hovertemplate": "Trailing 6M Spend: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "rgba(239, 68, 68, 0.65)"},
            },
            {
                "type": "bar",
                "x": xs,
                "y": sav6,
                "name": "Trailing 6M Savings",
                "customdata": _fmt_curr_list(sav6, currency_id),
                "hovertemplate": "Trailing 6M Savings: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "rgba(16, 185, 129, 0.72)"},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": s12,
                "name": "Trailing 12M Spend",
                "mode": "lines",
                "customdata": _fmt_curr_list(s12, currency_id),
                "hovertemplate": "Trailing 12M Spend: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.WARNING.value, "width": 2.0, "dash": "dot"},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": sav12,
                "name": "Trailing 12M Savings",
                "mode": "lines",
                "customdata": _fmt_curr_list(sav12, currency_id),
                "hovertemplate": "Trailing 12M Savings: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.ACC_HOV.value, "width": 2.0},
            },
        ],
        "layout": studio_plotly_layout(
            height=340, barmode="group", y_ticks=y_t, x_axis_type="category"
        ),
        "config": chart_config("cockpit"),
    }


def build_fire_velocity_accel_figure(
    points: Sequence[_FirePointLike], *, currency_id: str = "INR_INR"
) -> dict[str, Any]:
    """Plot monthly Wealth Velocity bars alongside FI Velocity & 3Y Real NW CAGR."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    vels = [p.wealth_velocity or 0.0 for p in points]
    f_vels = [_pct(p.fi_velocity) for p in points]
    cagrs = [_pct(p.real_nw_cagr_3y) for p in points]
    y_t = currency_ticks(vels, currency_id, include_zero=True)
    return {
        "data": [
            {
                "type": "bar",
                "x": xs,
                "y": vels,
                "name": "Wealth Velocity",
                "customdata": _fmt_curr_list(vels, currency_id, signed=True),
                "hovertemplate": "Wealth Velocity: <b>%{customdata}</b><extra></extra>",
                "marker": {
                    "color": [
                        StudioColor.SUCCESS.value if v >= 0 else StudioColor.ERROR.value
                        for v in vels
                    ]
                },
            },
            {
                "type": "scatter",
                "x": xs,
                "y": f_vels,
                "name": "FI Velocity %",
                "mode": "lines+markers",
                "yaxis": "y2",
                "customdata": _fmt_pct_list(f_vels),
                "hovertemplate": "FI Velocity: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.ACC_HOV.value, "width": 2.2},
                "marker": {"size": 4},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": cagrs,
                "name": "Real NW CAGR 3Y %",
                "mode": "lines",
                "yaxis": "y2",
                "customdata": _fmt_pct_list(cagrs),
                "hovertemplate": "Real NW CAGR 3Y: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.WARNING.value, "width": 2.0, "dash": "dash"},
            },
        ],
        "layout": studio_plotly_layout(
            height=340,
            y_ticks=y_t,
            y2_ticks=numeric_ticks([*f_vels, *cagrs], suffix="%"),
            x_axis_type="category",
        ),
        "config": chart_config("cockpit"),
    }


def build_fire_income_vs_spend_figure(
    points: Sequence[_FirePointLike], *, currency_id: str = "INR_INR"
) -> dict[str, Any]:
    """Plot Total Income & Cash Income against Trailing 6M/12M Spend."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    inc = [p.total_income for p in points]
    c_inc = [p.total_cash_income for p in points]
    s12 = [p.trailing_12m_avg_spend for p in points]
    y_t = currency_ticks(inc + c_inc + s12, currency_id, include_zero=True)
    return {
        "data": [
            {
                "type": "bar",
                "x": xs,
                "y": inc,
                "name": "Total Income",
                "customdata": _fmt_curr_list(inc, currency_id),
                "hovertemplate": "Total Income: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "rgba(56, 189, 248, 0.72)"},
            },
            {
                "type": "bar",
                "x": xs,
                "y": c_inc,
                "name": "Cash Income",
                "customdata": _fmt_curr_list(c_inc, currency_id),
                "hovertemplate": "Cash Income: <b>%{customdata}</b><extra></extra>",
                "marker": {"color": "rgba(16, 185, 129, 0.72)"},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": s12,
                "name": "Trailing 12M Avg Spend",
                "mode": "lines+markers",
                "customdata": _fmt_curr_list(s12, currency_id),
                "hovertemplate": "Trailing 12M Spend: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.ERROR.value, "width": 2.2},
                "marker": {"size": 4},
            },
        ],
        "layout": studio_plotly_layout(
            height=340, barmode="group", y_ticks=y_t, x_axis_type="category"
        ),
        "config": chart_config("cockpit"),
    }


def build_fire_acceleration_cagr_figure(
    points: Sequence[_FirePointLike], *, currency_id: str = "INR_INR"
) -> dict[str, Any]:
    """Plot Wealth Acceleration bars alongside Assumed Real Return %."""
    if not points:
        return {"data": [], "layout": studio_plotly_layout(height=340, x_axis_type="category")}
    xs = _months(points)
    accels = [p.wealth_acceleration or 0.0 for p in points]
    ret_pcts = [_pct(p.real_return_assumed_pct) for p in points]
    y_t = currency_ticks(accels, currency_id, include_zero=True)
    return {
        "data": [
            {
                "type": "bar",
                "x": xs,
                "y": accels,
                "name": "Wealth Acceleration",
                "customdata": _fmt_curr_list(accels, currency_id, signed=True),
                "hovertemplate": "Wealth Acceleration: <b>%{customdata}</b><extra></extra>",
                "marker": {
                    "color": [
                        StudioColor.ACC_HOV.value if v >= 0 else StudioColor.WARNING.value
                        for v in accels
                    ]
                },
            },
            {
                "type": "scatter",
                "x": xs,
                "y": ret_pcts,
                "name": "Assumed Real Return %",
                "mode": "lines+markers",
                "yaxis": "y2",
                "customdata": _fmt_pct_list(ret_pcts),
                "hovertemplate": "Assumed Real Return: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.SUCCESS.value, "width": 2.2},
                "marker": {"size": 5},
            },
        ],
        "layout": studio_plotly_layout(
            height=340,
            y_ticks=y_t,
            y2_ticks=numeric_ticks(ret_pcts, suffix="%"),
            x_axis_type="category",
        ),
        "config": chart_config("cockpit"),
    }


def build_fire_scenario_projection_figure(
    *,
    base_corpus: float,
    base_target: float,
    base_monthly_savings: float,
    base_real_return_pct: float,
    scenario_target: float,
    scenario_monthly_savings: float,
    scenario_real_return_pct: float,
    currency_id: str = "INR_INR",
    horizon_months: int = 120,
) -> dict[str, Any]:
    """Compare arithmetic Canonical vs Scenario wealth trajectory over horizon."""
    xs = [
        f"Y{m // 12}M{m % 12}" if m % 12 else f"Year {m // 12}"
        for m in range(0, horizon_months + 1, 6)
    ]
    r_base = (1.0 + base_real_return_pct / 100.0) ** (1.0 / 12.0) - 1.0
    r_scen = (1.0 + scenario_real_return_pct / 100.0) ** (1.0 / 12.0) - 1.0

    def _sim(r_m: float, contrib: float) -> list[float]:
        pts: list[float] = []
        w = base_corpus
        for m in range(horizon_months + 1):
            if m % 6 == 0:
                pts.append(w)
            w = w * (1.0 + r_m) + contrib
        return pts

    base_pts = _sim(r_base, max(base_monthly_savings, 0.0))
    scen_pts = _sim(r_scen, max(scenario_monthly_savings, 0.0))
    tgt_pts = [scenario_target] * len(xs)
    y_t = currency_ticks(
        base_pts + scen_pts + [base_target, scenario_target], currency_id, include_zero=True
    )
    return {
        "data": [
            {
                "type": "scatter",
                "x": xs,
                "y": base_pts,
                "name": "Canonical Baseline Path",
                "mode": "lines",
                "customdata": _fmt_curr_list(base_pts, currency_id),
                "hovertemplate": "Baseline: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.DIM.value, "width": 2.0, "dash": "dash"},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": scen_pts,
                "name": "Scenario Path (Non-Canonical)",
                "mode": "lines",
                "fill": "tonexty",
                "fillcolor": "rgba(245, 158, 11, 0.12)",
                "customdata": _fmt_curr_list(scen_pts, currency_id),
                "hovertemplate": "Scenario: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.WARNING.value, "width": 2.6},
            },
            {
                "type": "scatter",
                "x": xs,
                "y": tgt_pts,
                "name": "Scenario FI Target",
                "mode": "lines",
                "customdata": _fmt_curr_list(tgt_pts, currency_id),
                "hovertemplate": "Scenario Target: <b>%{customdata}</b><extra></extra>",
                "line": {"color": StudioColor.SUCCESS.value, "width": 1.8, "dash": "dot"},
            },
        ],
        "layout": studio_plotly_layout(height=280, y_ticks=y_t, x_axis_type="category"),
        "config": chart_config("cockpit"),
    }
