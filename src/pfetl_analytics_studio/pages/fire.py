"""FIRE & Simulation Analytics page — 3-tab financial independence cockpit."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Callable
from typing import Any, cast

from nicegui import run, ui

from pfetl_analytics_studio.analytics import (
    FireAnalytics,
    FireSummarySnapshot,
    OverviewKPI,
    SimulationHistorySnapshot,
)
from pfetl_analytics_studio.context import ROUTES_BY_ID, AppContext
from pfetl_analytics_studio.data import QueryCache
from pfetl_analytics_studio.pages import render_domain_workspace
from pfetl_analytics_studio.ui import (
    BadgeTone,
    TableColumn,
    bounded_data_table,
    build_fire_acceleration_cagr_figure,
    build_fire_corpus_targets_figure,
    build_fire_future_terminal_figure,
    build_fire_gap_coverage_figure,
    build_fire_horizon_years_figure,
    build_fire_income_vs_spend_figure,
    build_fire_milestones_gauge_figure,
    build_fire_monte_carlo_band_figure,
    build_fire_probability_trend_figure,
    build_fire_runway_comparison_figure,
    build_fire_savings_rate_figure,
    build_fire_scenario_projection_figure,
    build_fire_spend_vs_savings_figure,
    build_fire_velocity_accel_figure,
    chart_panel,
    empty_state_panel,
    error_state_panel,
    format_currency,
    format_metric_value,
    format_months,
    format_percent,
    kpi_card,
    loading_state_card,
    locked_warehouse_banner,
    status_badge,
    summary_banner,
)


def _has_running_loop() -> bool:
    try:
        asyncio.get_running_loop()
        return True
    except RuntimeError:
        return False


_SUB_TABS: tuple[tuple[str, str, str], ...] = (
    ("trajectory", "FI Progress & Projection", "trending_up"),
    ("runway", "Savings Engine & Runway", "speed"),
    ("provenance", "Model Inputs & Provenance", "verified"),
)

_RAW_DICT_KEYS: frozenset[str] = frozenset(
    {
        "MF_SCHEME_MAPPINGS",
        "assets",
        "account_mappings",
        "category_mappings",
        "symbol_mappings",
    }
)


def _short_hash(val: str) -> str:
    if not val:
        return "—"
    return f"{val[:10]}…{val[-6:]}" if len(val) > 20 else val


def _extract_readable_rules(rules: dict[str, Any]) -> list[tuple[str, str, str]]:
    """Extract clean human-readable scalar/planning parameters from FinancialRules."""
    items: list[tuple[str, str, str]] = []

    def _fmt_val(key: str, val: Any) -> str:
        if isinstance(val, bool):
            return "Enabled" if val else "Disabled"
        if isinstance(val, (int, float)):
            k_low = key.lower()
            if (
                any(t in k_low for t in ("rate", "pct", "return", "inflation", "swr", "yield"))
                and abs(float(val)) <= 1.5
            ):
                return format_percent(float(val) * 100.0)
            return f"{val:,.4g}" if isinstance(val, float) else f"{val:,}"
        return str(val)

    for top_k, top_v in sorted(rules.items()):
        if top_k in _RAW_DICT_KEYS:
            continue
        if isinstance(top_v, dict):
            sub_map = cast(dict[str, Any], top_v)
            section_lbl = str(top_k).replace("_", " ").title()
            for sub_k, sub_v in sorted(sub_map.items()):
                if isinstance(sub_v, (dict, list)):
                    continue
                lbl = str(sub_k).replace("_", " ").title()
                items.append((section_lbl, lbl, _fmt_val(str(sub_k), sub_v)))
        elif isinstance(top_v, list):
            continue
        else:
            lbl = str(top_k).replace("_", " ").title()
            items.append(("General", lbl, _fmt_val(str(top_k), top_v)))
    return items


def _render_kpi_grid(kpis: tuple[OverviewKPI, ...], currency_id: str) -> None:
    narrative_order = (
        "fire_target_today",
        "fire_coverage",
        "fire_gap",
        "fire_years_p50",
        "fire_probability",
        "fire_terminal_p50",
        "fire_implied_wealth",
        "fire_runway_p50",
        "fire_wealth_velocity",
        "fire_avg_income",
        "fire_avg_spend",
        "fire_avg_savings",
    )
    order_idx = {kid: i for i, kid in enumerate(narrative_order)}
    ordered_kpis = sorted(kpis, key=lambda k: order_idx.get(k.kpi_id, 999))
    with ui.element("div").classes("studio-kpi-grid w-full"):
        for kpi in ordered_kpis:
            delta_str: str | None = None
            delta_tone = BadgeTone.NEUTRAL
            if kpi.delta_value is not None:
                raw_delta = format_metric_value(
                    abs(kpi.delta_value), kpi.format, currency_id=currency_id
                )
                sign = "+" if kpi.delta_value > 0 else ("-" if kpi.delta_value < 0 else "")
                delta_str = f"{sign}{raw_delta}"
                if abs(kpi.delta_value) > 1e-9:
                    is_good = (
                        kpi.delta_value > 0 if kpi.delta_positive_is_good else kpi.delta_value < 0
                    )
                    delta_tone = BadgeTone.SUCCESS if is_good else BadgeTone.WARNING
            breakups = tuple(
                (
                    b.label,
                    format_metric_value(
                        b.value,
                        b.format,
                        currency_id=currency_id,
                        compact=True,
                        unit_suffix=b.unit_suffix,
                    ),
                )
                for b in kpi.breakups
                if b.value is not None
            )
            kpi_card(
                title=kpi.label,
                value=format_metric_value(
                    kpi.value,
                    kpi.format,
                    currency_id=currency_id,
                    unit_suffix=kpi.unit_suffix,
                ),
                subtitle=kpi.subtitle or kpi.delta_label or None,
                delta=delta_str,
                delta_tone=delta_tone,
                breakups=breakups,
                icon="local_fire_department",
            )


def _build_fire_summary(snap: FireSummarySnapshot) -> str | None:
    """Build a concise, measurable takeaway from the latest FIRE snapshot point."""
    latest = snap.latest
    if latest is None:
        return None
    parts: list[str] = []
    if latest.current_fi_coverage_pct is not None:
        parts.append(f"FI coverage {format_percent(latest.current_fi_coverage_pct, decimals=1)}")
    if latest.target_fi_today > 0:
        parts.append(
            f"target {format_currency(latest.target_fi_today, snap.currency_id, compact=True)}"
        )
    if latest.fi_gap > 0:
        parts.append(f"gap {format_currency(latest.fi_gap, snap.currency_id, compact=True)}")
    elif latest.fi_gap <= 0 and latest.target_fi_today > 0:
        parts.append("Target FI reached")
    if latest.probability_of_success_pct is not None:
        parts.append(
            f"conditional retirement success {format_percent(latest.probability_of_success_pct, decimals=1)}"
        )
    return " · ".join(parts) if parts else None


def _render_trajectory_tab(snap: FireSummarySnapshot) -> None:
    pts = snap.history
    fire_summary = _build_fire_summary(snap)
    if fire_summary:
        summary_banner(fire_summary, label="FI Summary", icon="local_fire_department")
    gauge_fig = build_fire_milestones_gauge_figure(snap.latest, currency_id=snap.currency_id)
    if gauge_fig is not None:
        chart_panel(
            title="How Far Along the FI Journey Are You?",
            subtitle="Progress through Lean FI → Coast FI → Full Target FI.",
            figure=gauge_fig,
            source_caption="Source: gold.wealth_fire_analytics",
        )
    with ui.grid().classes("w-full grid-cols-1 lg:grid-cols-2 gap-4"):
        chart_panel(
            title="FI Coverage & Remaining Gap",
            subtitle="Current coverage ratio alongside the remaining corpus required.",
            figure=build_fire_gap_coverage_figure(pts, currency_id=snap.currency_id),
            source_caption="Source: gold.wealth_fire_analytics",
        )
        chart_panel(
            title="Which FI Milestone Is Current Wealth Between?",
            subtitle="Latest FIRE-base corpus marker against Lean FI, Coast FI and Full Target FI bars.",
            figure=build_fire_corpus_targets_figure(pts, currency_id=snap.currency_id),
            source_caption="Source: gold.wealth_fire_analytics",
        )
        chart_panel(
            title="How Quickly Is the FI Gap Closing?",
            subtitle="Projected years to FI paired with monthly gap compression.",
            figure=build_fire_horizon_years_figure(pts, currency_id=snap.currency_id),
            source_caption="Source: gold.wealth_fire_analytics",
        )
        chart_panel(
            title="Range of Possible Time to FI",
            subtitle="Monte Carlo P10 / P50 / P90 completion horizon versus the linear projection.",
            figure=build_fire_monte_carlo_band_figure(pts),
            source_caption="Source: gold.wealth_fire_analytics",
        )
        chart_panel(
            title="Probability of Reaching FI",
            subtitle="Simulated success rate through time against the 85% comfort floor.",
            figure=build_fire_probability_trend_figure(pts),
            source_caption="Source: gold.wealth_fire_analytics",
        )
        chart_panel(
            title="Terminal Wealth vs Future FI Target",
            subtitle="Median end-of-horizon wealth compared with the inflation-adjusted FI target.",
            figure=build_fire_future_terminal_figure(pts, currency_id=snap.currency_id),
            source_caption="Source: gold.wealth_fire_analytics",
        )
    if pts:
        cols = [
            TableColumn(name="month", label="Month", field="month", align="left"),
            TableColumn(name="target", label="Target FI", field="target", align="right"),
            TableColumn(name="cov", label="Coverage %", field="cov", align="right"),
            TableColumn(name="gap", label="FI Gap", field="gap", align="right"),
            TableColumn(name="yrs", label="Years P50", field="yrs", align="right"),
            TableColumn(name="prob", label="Success %", field="prob", align="right"),
            TableColumn(name="runway", label="Runway P50", field="runway", align="right"),
        ]
        rows = [
            {
                "month": p.month_start_date.isoformat(),
                "target": format_currency(p.target_fi_today, snap.currency_id),
                "cov": format_percent(p.current_fi_coverage_pct, decimals=1)
                if p.current_fi_coverage_pct is not None
                else "—",
                "gap": format_currency(p.fi_gap, snap.currency_id),
                "yrs": f"{p.years_to_fi_p50:.1f}y" if p.years_to_fi_p50 is not None else "—",
                "prob": format_percent(p.probability_of_success_pct, decimals=1)
                if p.probability_of_success_pct is not None
                else "—",
                "runway": f"{p.runway_months_base_p50:.0f}m"
                if p.runway_months_base_p50 is not None
                else "—",
            }
            for p in reversed(pts)
        ]
        bounded_data_table(
            title="Monthly FIRE Trajectory (gold.wealth_fire_analytics)",
            columns=cols,
            rows=rows,
            pagination=12,
        )


def _render_sensitivity_sandbox(snap: FireSummarySnapshot) -> None:
    """Visually isolated arithmetic sensitivity card (non-canonical)."""
    latest = snap.latest
    if latest is None:
        return
    base_corpus = max(latest.target_fi_today - latest.fi_gap, 0.0)
    cov_ratio = base_corpus / latest.target_fi_today if latest.target_fi_today > 0 else 0.0
    base_spend = max(latest.trailing_12m_avg_spend, 1.0)
    base_savings = latest.trailing_12m_avg_savings
    base_target = max(latest.target_fi_today, 1.0)
    base_real_ret = (
        (latest.real_return_assumed_pct * 100.0)
        if latest.real_return_assumed_pct is not None and abs(latest.real_return_assumed_pct) <= 1.5
        else (latest.real_return_assumed_pct or 5.0)
    )
    default_ret = round(max(2.0, min(10.0, base_real_ret)), 1)

    with (
        ui.card()
        .classes("w-full p-4 gap-4 rounded-lg")
        .style("background: rgba(245, 158, 11, 0.05); border: 1px dashed rgba(245, 158, 11, 0.45);")
    ):
        with ui.row().classes("w-full items-center justify-between flex-wrap gap-2"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("tune", size="22px").style("color: #FBBF24;")
                with ui.column().classes("gap-0"):
                    ui.label("What-If Sensitivity Scenario Sandbox").classes(
                        "text-subtitle1 font-semibold"
                    )
                    ui.label(
                        "Test lifestyle spend, extra SIP savings, and real return levers against your latest PFETL snapshot (arithmetic only — does not re-run Monte Carlo)."
                    ).classes("text-caption").style("color: var(--studio-text-muted);")
            with ui.row().classes("items-center gap-2 flex-wrap"):
                status_badge("Scenario only — not PFETL canonical output", tone=BadgeTone.WARNING)

        with ui.grid().classes("w-full grid-cols-1 md:grid-cols-3 gap-4"):
            with (
                ui.column()
                .classes("gap-2 p-3 rounded-lg")
                .style(
                    "background: rgba(15, 23, 42, 0.65); border: 1px solid rgba(245, 158, 11, 0.22);"
                )
            ):
                with ui.row().classes("w-full items-center justify-between"):
                    ui.label("1. Monthly Spend Multiplier").classes("text-body2 font-semibold")
                    spend_badge = (
                        ui.label("100%")
                        .classes("text-caption font-mono font-semibold")
                        .style("color: #FBBF24;")
                    )
                ui.label(
                    "Scales your trailing 12M spend & required FI corpus target (e.g. 85% = 15% leaner lifestyle)."
                ).classes("text-caption").style("color: var(--studio-text-muted);")
                spend_mult = (
                    ui.slider(min=70, max=130, step=5, value=100)
                    .props("color=amber")
                    .classes("w-full mt-1")
                )

            with (
                ui.column()
                .classes("gap-2 p-3 rounded-lg")
                .style(
                    "background: rgba(15, 23, 42, 0.65); border: 1px solid rgba(245, 158, 11, 0.22);"
                )
            ):
                with ui.row().classes("w-full items-center justify-between"):
                    ui.label("2. Extra Monthly Savings").classes("text-body2 font-semibold")
                    save_badge = (
                        ui.label("+0/mo")
                        .classes("text-caption font-mono font-semibold")
                        .style("color: #34D399;")
                    )
                ui.label(
                    "Additional monthly SIP / surplus invested on top of your trailing 12M savings."
                ).classes("text-caption").style("color: var(--studio-text-muted);")
                extra_save = (
                    ui.slider(min=0, max=200000, step=10000, value=0)
                    .props("color=amber")
                    .classes("w-full mt-1")
                )

            with (
                ui.column()
                .classes("gap-2 p-3 rounded-lg")
                .style(
                    "background: rgba(15, 23, 42, 0.65); border: 1px solid rgba(245, 158, 11, 0.22);"
                )
            ):
                with ui.row().classes("w-full items-center justify-between"):
                    ui.label("3. Assumed Real Return").classes("text-body2 font-semibold")
                    ret_badge = (
                        ui.label(f"{default_ret:.1f}% p.a.")
                        .classes("text-caption font-mono font-semibold")
                        .style("color: #60A5FA;")
                    )
                ui.label(
                    "Annualized portfolio compounding rate above inflation used for linear projection."
                ).classes("text-caption").style("color: var(--studio-text-muted);")
                real_ret = (
                    ui.slider(min=2.0, max=10.0, step=0.5, value=default_ret)
                    .props("color=amber")
                    .classes("w-full mt-1")
                )

        def _apply_preset(s_m: int, e_s: int, r_r: float) -> None:
            spend_mult.set_value(s_m)
            extra_save.set_value(e_s)
            real_ret.set_value(r_r)
            _recompute()

        with ui.row().classes("w-full items-center gap-2 flex-wrap"):
            ui.label("Quick Presets:").classes("text-caption font-semibold").style(
                "color: var(--studio-text-muted);"
            )
            ui.button("Baseline", on_click=lambda: _apply_preset(100, 0, default_ret)).props(
                "dense outline size=sm color=amber"
            )
            ui.button(
                "Lean (-15% Spend)", on_click=lambda: _apply_preset(85, 0, default_ret)
            ).props("dense outline size=sm color=amber")
            ui.button(
                "Boost (+50K/mo)", on_click=lambda: _apply_preset(100, 50000, default_ret)
            ).props("dense outline size=sm color=amber")
            ui.button("Stress (3% Return)", on_click=lambda: _apply_preset(100, 0, 3.0)).props(
                "dense outline size=sm color=amber"
            )

        out_row = ui.element("div").classes("studio-kpi-grid w-full")
        chart_box = ui.column().classes("w-full")

        def _recompute() -> None:
            out_row.clear()
            chart_box.clear()
            m_pct = int(float(spend_mult.value or 100))
            m_spend = m_pct / 100.0
            add_save = float(extra_save.value or 0.0)
            r_pct = float(real_ret.value or default_ret)
            r_annual = r_pct / 100.0

            scen_spend = base_spend * m_spend
            spend_badge.set_text(f"{m_pct}% ({format_currency(scen_spend, snap.currency_id)}/mo)")
            save_badge.set_text(f"+{format_currency(add_save, snap.currency_id)}/mo")
            ret_badge.set_text(f"{r_pct:.1f}% p.a.")

            scenario_target = base_target * m_spend
            scenario_cov = (base_corpus / scenario_target) if scenario_target > 0 else 0.0
            monthly_rate = (1.0 + r_annual) ** (1.0 / 12.0) - 1.0
            monthly_contrib = max(base_savings + add_save - base_spend * (m_spend - 1.0), 0.0)
            corpus = base_corpus
            months = 0
            while corpus < scenario_target and months < 600:
                corpus = corpus * (1.0 + monthly_rate) + monthly_contrib
                months += 1
            months_txt = ">= 600m" if corpus < scenario_target else format_months(months)
            scen_runway = base_corpus / scen_spend if scen_spend > 0 else 0.0
            base_runway = base_corpus / base_spend if base_spend > 0 else 0.0

            with out_row:
                kpi_card(
                    title="Scenario FI Target",
                    value=format_currency(scenario_target, snap.currency_id),
                    subtitle=f"Canonical baseline: {format_currency(base_target, snap.currency_id)}",
                    icon="flag",
                )
                kpi_card(
                    title="Scenario FI Coverage",
                    value=format_percent(scenario_cov),
                    subtitle=f"Canonical baseline: {format_percent(cov_ratio)}",
                    icon="pie_chart",
                )
                kpi_card(
                    title="Scenario Time to FI",
                    value=months_txt,
                    subtitle=f"Uses monthly savings of {format_currency(monthly_contrib, snap.currency_id)}.",
                    icon="schedule",
                )
                kpi_card(
                    title="Scenario Retirement Runway",
                    value=format_months(scen_runway),
                    subtitle=f"Canonical linear baseline: {format_months(base_runway)}",
                    icon="timelapse",
                )
            with chart_box:
                scen_horizon = max(
                    120,
                    min(360, int(round((latest.years_to_fi_p50 or 10.0) * 12.0))),
                )
                chart_panel(
                    title="What Changes Under This Scenario?",
                    subtitle="Compares the canonical trajectory with the interactive assumptions over the selected horizon.",
                    figure=build_fire_scenario_projection_figure(
                        base_corpus=base_corpus,
                        base_target=base_target,
                        base_monthly_savings=base_savings,
                        base_real_return_pct=default_ret,
                        scenario_target=scenario_target,
                        scenario_monthly_savings=monthly_contrib,
                        scenario_real_return_pct=r_pct,
                        currency_id=snap.currency_id,
                        horizon_months=scen_horizon,
                    ),
                    source_caption="Non-canonical arithmetic preview over latest gold.wealth_fire_analytics row",
                )

        spend_mult.on("update:model-value", lambda _: _recompute())
        extra_save.on("update:model-value", lambda _: _recompute())
        real_ret.on("update:model-value", lambda _: _recompute())
        _recompute()


def _render_runway_tab(snap: FireSummarySnapshot) -> None:
    pts = snap.history
    latest = snap.latest
    if latest is not None:
        rw_parts: list[str] = []
        if latest.savings_rate_actual is not None:
            sr_txt = f"Savings rate {format_percent(latest.savings_rate_actual, decimals=1)}"
            if latest.savings_rate_required is not None:
                sr_txt += f" vs {format_percent(latest.savings_rate_required, decimals=1)} required"
            rw_parts.append(sr_txt)
        if latest.withdrawal_rate_if_retired_now is not None:
            rw_parts.append(
                f"implied SWR {format_percent(latest.withdrawal_rate_if_retired_now, decimals=2)}"
            )
        if latest.runway_months_base_p50 is not None:
            rw_parts.append(f"base runway {format_months(latest.runway_months_base_p50)}")
        if latest.runway_months_stressed_p10 is not None:
            rw_parts.append(f"stressed P10 {format_months(latest.runway_months_stressed_p10)}")
        if rw_parts:
            summary_banner(
                " · ".join(rw_parts),
                label="Runway & Savings Summary",
                icon="savings",
            )
    with ui.column().classes("w-full gap-4"):
        with ui.grid().classes("w-full grid-cols-1 lg:grid-cols-2 gap-4"):
            chart_panel(
                title="Are You Saving Fast Enough for FI?",
                subtitle="Actual savings rate versus the modeled required savings rate and implied withdrawal rate.",
                figure=build_fire_savings_rate_figure(pts),
                source_caption="Source: gold.wealth_fire_analytics",
            )
            chart_panel(
                title="Income vs Sustainable Spending Base",
                subtitle="Monthly total/cash income compared with trailing 12M spending.",
                figure=build_fire_income_vs_spend_figure(pts, currency_id=snap.currency_id),
                source_caption="Source: gold.wealth_fire_analytics",
            )
            chart_panel(
                title="Spending vs Savings Capacity",
                subtitle="6M and 12M rolling spending compared with the savings engine.",
                figure=build_fire_spend_vs_savings_figure(pts, currency_id=snap.currency_id),
                source_caption="Source: gold.wealth_fire_analytics",
            )
            chart_panel(
                title="How Fast Is Wealth Compounding?",
                subtitle="Monthly wealth velocity, FI velocity and 3Y real CAGR.",
                figure=build_fire_velocity_accel_figure(pts, currency_id=snap.currency_id),
                source_caption="Source: gold.wealth_fire_analytics",
            )
            chart_panel(
                title="Is Wealth Accumulation Accelerating?",
                subtitle="Month-over-month wealth-velocity change alongside the assumed real return.",
                figure=build_fire_acceleration_cagr_figure(pts, currency_id=snap.currency_id),
                source_caption="Source: gold.wealth_fire_analytics",
            )
            chart_panel(
                title="How Long Could the Portfolio Sustain Retirement?",
                subtitle="Linear, Base (P50) and Stressed (P10) runway in months.",
                figure=build_fire_runway_comparison_figure(pts),
                source_caption="Source: gold.wealth_fire_analytics",
            )
        _render_sensitivity_sandbox(snap)


def _render_provenance_tab(sim_snap: SimulationHistorySnapshot) -> None:
    meta = sim_snap.latest_meta
    if meta is not None:
        prov_parts: list[str] = [f"Model {meta.model_implementation_version or 'n/a'}"]
        if meta.iterations:
            prov_parts.append(f"{meta.iterations:,} iterations")
        if meta.horizon is not None:
            prov_parts.append(f"horizon {meta.horizon} mos ({meta.horizon / 12.0:.1f} yrs)")
        if meta.input_as_of_date is not None:
            prov_parts.append(f"as of {meta.input_as_of_date.isoformat()}")
        summary_banner(" · ".join(prov_parts), label="Simulation Provenance", icon="verified")
    with ui.column().classes("w-full gap-4"):
        if meta is not None:
            horizon_str = (
                f"{meta.horizon} mos ({meta.horizon / 12.0:.1f} yrs)"
                if meta.horizon is not None
                else "—"
            )
            with ui.card().classes("studio-card w-full p-4 gap-3 rounded-lg"):
                with ui.row().classes("w-full items-center justify-between flex-wrap gap-2"):
                    with ui.row().classes("items-center gap-2"):
                        ui.icon("verified", size="20px").style("color: var(--studio-accent);")
                        ui.label("Latest Simulation Provenance (meta.m_Latest_Simulation)").classes(
                            "text-subtitle1 font-semibold"
                        )
                    with ui.row().classes("items-center gap-2"):
                        status_badge(
                            f"Model: {meta.model_implementation_version or 'n/a'}",
                            tone=BadgeTone.INFO,
                        )
                        status_badge(
                            f"Iterations: {meta.iterations:,}"
                            if meta.iterations
                            else "Iterations: —",
                            tone=BadgeTone.NEUTRAL,
                        )
                fields: list[tuple[str, str, str | None]] = [
                    ("Simulation ID", meta.simulation_id, meta.simulation_id),
                    ("Run ID", _short_hash(meta.run_id), meta.run_id or None),
                    ("Created At", meta.created_at or "—", None),
                    (
                        "Input As-Of Date",
                        meta.input_as_of_date.isoformat() if meta.input_as_of_date else "—",
                        None,
                    ),
                    ("Horizon", horizon_str, None),
                    ("Root Seed", _short_hash(meta.root_seed), meta.root_seed or None),
                    (
                        "Model Fingerprint",
                        _short_hash(meta.model_fingerprint),
                        meta.model_fingerprint or None,
                    ),
                    (
                        "Input Fingerprint",
                        _short_hash(meta.input_fingerprint),
                        meta.input_fingerprint or None,
                    ),
                    (
                        "Result Fingerprint",
                        _short_hash(meta.result_fingerprint),
                        meta.result_fingerprint or None,
                    ),
                    (
                        "Contract Registry",
                        _short_hash(meta.contract_registry_fingerprint),
                        meta.contract_registry_fingerprint or None,
                    ),
                    (
                        "Settings Snapshot",
                        _short_hash(meta.settings_snapshot_id),
                        meta.settings_snapshot_id or None,
                    ),
                    (
                        "Rules Snapshot",
                        _short_hash(meta.rules_snapshot_id),
                        meta.rules_snapshot_id or None,
                    ),
                ]
                with ui.element("div").classes("studio-kpi-grid w-full"):
                    for lbl, val, full_tip in fields:
                        with (
                            ui.column()
                            .classes("gap-0 p-2.5 rounded")
                            .style(
                                "background: rgba(15, 23, 42, 0.55); border: 1px solid rgba(148, 163, 184, 0.12);"
                            )
                        ):
                            ui.label(lbl).classes("text-caption").style(
                                "color: var(--studio-text-muted);"
                            )
                            lbl_el = ui.label(val).classes("text-body2 font-mono font-semibold")
                            if full_tip and full_tip != val:
                                with lbl_el:
                                    ui.tooltip(full_tip)
        else:
            empty_state_panel(
                "No Simulation Metadata Found",
                "meta.m_Latest_Simulation is unavailable or empty in this warehouse.",
            )

        with ui.card().classes("studio-card w-full p-4 gap-3 rounded-lg"):
            ui.label("Control Plane Simulation Runs (cp_simulation_runs)").classes(
                "text-subtitle1 font-semibold"
            )
            if sim_snap.runs:
                columns = [
                    TableColumn(name="simulation_id", label="Simulation ID", field="simulation_id"),
                    TableColumn(name="run_id", label="Run ID", field="run_id"),
                    TableColumn(name="status", label="Status", field="status"),
                    TableColumn(name="created_at", label="Created At", field="created_at"),
                    TableColumn(name="root_seed", label="Root Seed", field="root_seed"),
                    TableColumn(
                        name="iterations", label="Iterations", field="iterations", align="right"
                    ),
                    TableColumn(
                        name="horizon", label="Horizon (mos)", field="horizon", align="right"
                    ),
                    TableColumn(name="model_version", label="Model Ver", field="model_version"),
                ]
                rows = [
                    {
                        "simulation_id": r.simulation_id,
                        "run_id": r.run_id or "—",
                        "status": r.status or "UNKNOWN",
                        "created_at": r.created_at or "—",
                        "root_seed": r.root_seed or "—",
                        "iterations": r.iterations if r.iterations is not None else "—",
                        "horizon": r.horizon if r.horizon is not None else "—",
                        "model_version": r.model_implementation_version or "—",
                    }
                    for r in sim_snap.runs
                ]
                bounded_data_table(
                    columns=columns,
                    rows=rows,
                    row_key="simulation_id",
                    title="Simulation Run History (All Statuses)",
                )
            else:
                ui.label(
                    "No records found in Control Plane `cp_simulation_runs` (or Control Plane unavailable)."
                ).classes("text-caption").style("color: var(--studio-text-muted);")

        if sim_snap.rules_assumptions:
            readable = _extract_readable_rules(sim_snap.rules_assumptions)
            with ui.card().classes("studio-card w-full p-4 gap-3 rounded-lg"):
                with ui.row().classes("w-full items-center justify-between flex-wrap gap-2"):
                    ui.label("Active FinancialRules Assumptions").classes(
                        "text-subtitle1 font-semibold"
                    )
                    status_badge(f"{len(readable)} Parameters", tone=BadgeTone.INFO)
                if readable:
                    with ui.grid().classes(
                        "w-full grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-2"
                    ):
                        for section, lbl, val in readable:
                            with (
                                ui.column()
                                .classes("gap-0 p-2.5 rounded")
                                .style(
                                    "background: rgba(15, 23, 42, 0.55); border: 1px solid rgba(148, 163, 184, 0.12);"
                                )
                            ):
                                ui.label(f"{section} · {lbl}").classes("text-caption").style(
                                    "color: var(--studio-text-muted);"
                                )
                                ui.label(val).classes("text-body2 font-semibold").style(
                                    "color: var(--studio-text-primary);"
                                )
                with ui.expansion("View Raw Rules & Mappings JSON (Advanced)", icon="code").classes(
                    "w-full"
                ):
                    ui.code(
                        json.dumps(sim_snap.rules_assumptions, indent=2, default=str),
                        language="json",
                    ).classes("w-full text-caption")


def render_fire_page(
    context: AppContext,
    *,
    cache: QueryCache | None = None,
    initial_tab: str = "trajectory",
    on_tab_change: Callable[[str], Any] | None = None,
) -> None:
    """Render the FIRE & Simulation Analytics page."""
    route = ROUTES_BY_ID["fire"]
    with ui.column().classes("w-full gap-4"):
        with ui.row().classes("w-full items-center justify-between flex-wrap gap-3"):
            with ui.row().classes("items-center gap-3"):
                ui.icon(route.icon, size="28px").style("color: var(--studio-accent);")
                with ui.column().classes("gap-0"):
                    ui.label(route.label).classes("text-h5 font-semibold").style(
                        "color: var(--studio-text-primary);"
                    )
                    ui.label(route.description).classes("text-caption").style(
                        "color: var(--studio-text-muted);"
                    )

        if context.profile is None:
            render_domain_workspace(
                context=context,
                route=route,
                workspace_views=tuple(lbl for _, lbl, _ in _SUB_TABS),
                upstream_sources=(
                    "gold.wealth_fire_analytics",
                    "meta.m_Latest_Simulation",
                    "cp_simulation_runs",
                ),
            )
            return

        def _fetch_fire_sync() -> FireSummarySnapshot:
            assert context.profile is not None
            return FireAnalytics.summary(
                context.profile,
                context.period_context,
                run_id=context.effective_run_id,
                provenance=context.provenance,
                catalog_snapshot=context.catalog_snapshot,
                filters=context.filters,
                cache=cache,
            )

        def _render_fire_body(snap: FireSummarySnapshot) -> None:
            if snap.state == "locked":
                locked_warehouse_banner(
                    snap.diagnostics[0] if snap.diagnostics else "DuckDB warehouse is locked."
                )
                return
            if snap.state == "no_run":
                error_state_panel(
                    "No Completed PFETL Run",
                    snap.diagnostics[0]
                    if snap.diagnostics
                    else "Run PFETL before viewing FIRE data.",
                )
                return
            if snap.state == "empty" or snap.latest is None:
                empty_state_panel(
                    "No FIRE Analytics Available",
                    snap.diagnostics[0]
                    if snap.diagnostics
                    else "No rows found for selected period.",
                )
                return

            _render_kpi_grid(snap.kpis, snap.currency_id)

            valid_tab = initial_tab if any(t[0] == initial_tab for t in _SUB_TABS) else "trajectory"
            rendered_tabs: set[str] = set()
            prov_gen: dict[str, int] = {"gen": 0}

            with ui.tabs().classes("w-full studio-subtabs") as tabs:
                for tab_id, tab_label, tab_icon in _SUB_TABS:
                    ui.tab(tab_id, label=tab_label, icon=tab_icon)
            tabs.set_value(valid_tab)

            with ui.tab_panels(tabs, value=valid_tab).classes("w-full bg-transparent"):
                p_traj = ui.tab_panel("trajectory").classes("p-0 pt-3")
                p_runway = ui.tab_panel("runway").classes("p-0 pt-3")
                p_prov = ui.tab_panel("provenance").classes("p-0 pt-3")

            def _load_provenance_tab() -> None:
                prov_gen["gen"] += 1
                captured = prov_gen["gen"]

                def _fetch_sim_sync() -> SimulationHistorySnapshot:
                    assert context.profile is not None
                    return FireAnalytics.simulation_history(
                        context.profile,
                        run_id=context.effective_run_id,
                        provenance=context.provenance,
                        catalog_snapshot=context.catalog_snapshot,
                        cache=cache,
                    )

                if not _has_running_loop():
                    with p_prov:
                        _render_provenance_tab(_fetch_sim_sync())
                    return

                p_prov.clear()
                with p_prov:
                    loading_state_card("Loading simulation provenance & rules...")

                async def _load_prov_async() -> None:
                    try:
                        sim_snap = await run.io_bound(_fetch_sim_sync)
                    except Exception as exc:  # noqa: BLE001
                        if captured == prov_gen["gen"]:
                            p_prov.clear()
                            with p_prov:
                                error_state_panel("Unable to load Simulation Provenance", str(exc))
                        return
                    if captured == prov_gen["gen"]:
                        p_prov.clear()
                        with p_prov:
                            _render_provenance_tab(sim_snap)

                ui.timer(0.01, _load_prov_async, once=True)

            def _ensure_tab_rendered(tab_key: str) -> None:
                if tab_key in rendered_tabs:
                    return
                rendered_tabs.add(tab_key)
                if tab_key == "trajectory":
                    with p_traj:
                        _render_trajectory_tab(snap)
                elif tab_key == "runway":
                    with p_runway:
                        _render_runway_tab(snap)
                elif tab_key == "provenance":
                    _load_provenance_tab()

            _ensure_tab_rendered(valid_tab)

            def _handle_tab_change(evt: Any) -> None:
                tab_key = str(getattr(evt, "value", None) or "trajectory")
                _ensure_tab_rendered(tab_key)
                if on_tab_change is not None:
                    on_tab_change(tab_key)

            tabs.on_value_change(_handle_tab_change)

        if not _has_running_loop():
            try:
                _render_fire_body(_fetch_fire_sync())
            except Exception as exc:  # noqa: BLE001
                error_state_panel("Unable to load FIRE Analytics", str(exc))
            return

        body_slot = ui.column().classes("w-full gap-4")
        with body_slot:
            loading_state_card("Loading FIRE trajectory & simulation cockpit...")

        async def _load_fire_async() -> None:
            try:
                snap = await run.io_bound(_fetch_fire_sync)
            except Exception as exc:  # noqa: BLE001
                body_slot.clear()
                with body_slot:
                    error_state_panel("Unable to load FIRE Analytics", str(exc))
                return
            body_slot.clear()
            with body_slot:
                _render_fire_body(snap)

        ui.timer(0.01, _load_fire_async, once=True)
