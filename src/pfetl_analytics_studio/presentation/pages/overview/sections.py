"""Overview cockpit analytical sections: attribution bridge, charts, and health strip.

Owns
----
- Section-level layout and chart composition for `OverviewSnapshot`.

Does not own
------------
- Route-level async loading (`page.py`) or raw Plotly figure implementation (`ui/`).
"""

from __future__ import annotations

from nicegui import ui

from pfetl_analytics_studio.analytics import OverviewSnapshot
from pfetl_analytics_studio.presentation.components import (
    BadgeTone,
    EmptyStateReason,
    chart_panel,
    empty_state_panel,
    status_badge,
)
from pfetl_analytics_studio.presentation.pages.overview.kpis import render_kpi_strip
from pfetl_analytics_studio.ui import (
    SankeyLink,
    SankeyNode,
    StudioColor,
    build_asset_class_mix_figure,
    build_cashflow_efficiency_figure,
    build_category_breakup_figure,
    build_deployment_flow_figure,
    build_fire_trajectory_figure,
    build_gauge_bullet_figure,
    build_net_worth_attribution_figure,
    build_portfolio_return_figure,
    build_sankey_figure,
    build_wealth_asset_split_figure,
    format_currency,
    format_percent,
)


def render_attribution_bridge(snapshot: OverviewSnapshot) -> None:
    """Render compact 4-step opening-to-closing period net worth attribution bridge."""
    bridge = snapshot.attribution_bridge
    if bridge is None:
        return
    cid = snapshot.currency_id
    steps: list[tuple[str, float, bool, str]] = [
        ("Opening NW", bridge.opening_net_worth, False, StudioColor.TEXT.value),
        (
            "Net Savings",
            bridge.net_savings_flow,
            True,
            StudioColor.SUCCESS.value if bridge.net_savings_flow >= 0 else StudioColor.ERROR.value,
        ),
        (
            "Market Return",
            bridge.market_return_flow,
            True,
            StudioColor.ACC_HOV.value
            if bridge.market_return_flow >= 0
            else StudioColor.WARNING.value,
        ),
        ("Residual", bridge.attribution_residual, True, StudioColor.MUTED.value),
        ("Closing Market NW", bridge.closing_net_worth, False, StudioColor.TEXT.value),
    ]
    with ui.card().classes("studio-card w-full px-4 py-3 rounded-2xl"):
        with ui.row().classes("w-full items-center justify-between gap-3 flex-wrap"):
            with ui.row().classes("items-center gap-2"):
                ui.icon("account_tree", size="18px").style(f"color: {StudioColor.ACC_HOV}")
                ui.label("Period Attribution Bridge").classes(
                    "text-xs font-semibold uppercase tracking-wider"
                ).style(f"color: {StudioColor.MUTED}")
            with ui.row().classes("items-center gap-3 flex-wrap"):
                for idx, (lbl, amt, signed, color) in enumerate(steps):
                    if idx > 0:
                        sep = "=" if idx == len(steps) - 1 else "→"
                        ui.label(sep).classes("text-xs font-bold").style(
                            f"color: {StudioColor.DIM}"
                        )
                    with ui.column().classes("gap-0"):
                        ui.label(lbl).classes("text-[10px] uppercase tracking-wider").style(
                            f"color: {StudioColor.DIM}"
                        )
                        ui.label(format_currency(amt, cid, compact=True, signed=signed)).classes(
                            "text-sm font-semibold tabular-nums"
                        ).style(f"color: {color}")
                if bridge.closing_book_worth is not None:
                    status_badge(
                        f"Book {format_currency(bridge.closing_book_worth, cid, compact=True)}",
                        tone=BadgeTone.NEUTRAL,
                    )
                if bridge.unrealized_cushion is not None:
                    status_badge(
                        f"Cushion {format_currency(bridge.unrealized_cushion, cid, compact=True, signed=True)}",
                        tone=BadgeTone.SUCCESS
                        if bridge.unrealized_cushion >= 0
                        else BadgeTone.WARNING,
                    )


def _sankey_inputs(snapshot: OverviewSnapshot) -> tuple[list[SankeyNode], list[SankeyLink]] | None:
    """Assemble Sankey nodes and links for Overview money flow."""
    inc_items = [pt for pt in snapshot.income_breakup if pt.amount > 0][:5]
    exp_items = [pt for pt in snapshot.expense_breakup if pt.amount > 0]
    if not inc_items or not exp_items:
        return None
    total_inc = sum(pt.amount for pt in inc_items)
    core_exp = sum(
        pt.amount
        for pt in exp_items
        if "core" in pt.bucket.lower() and "non" not in pt.bucket.lower()
    )
    noncore_exp = sum(pt.amount for pt in exp_items if "non" in pt.bucket.lower())
    other_exp = max(0.0, sum(pt.amount for pt in exp_items) - core_exp - noncore_exp)
    deployed = sum(max(0.0, pt.deployed or 0.0) for pt in snapshot.cashflow_series[-3:]) / max(
        1, min(3, len(snapshot.cashflow_series))
    )
    nodes: list[SankeyNode] = []
    links: list[SankeyLink] = []
    for pt in inc_items:
        nodes.append(SankeyNode(label=pt.label, color="#34D399"))
    pool_idx = len(nodes)
    nodes.append(SankeyNode(label="Total Inflow Pool", color="#60A5FA"))
    for i, pt in enumerate(inc_items):
        links.append(
            SankeyLink(source=i, target=pool_idx, value=pt.amount, color="rgba(52, 211, 153, 0.28)")
        )

    out_targets: list[tuple[str, float, str, str]] = []
    if core_exp > 0:
        out_targets.append(("Core Essentials", core_exp, "#F59E0B", "rgba(245, 158, 11, 0.28)"))
    if noncore_exp > 0:
        out_targets.append(
            ("Non-Core Lifestyle", noncore_exp, "#F472B6", "rgba(244, 114, 182, 0.28)")
        )
    if other_exp > 0:
        out_targets.append(("Other Outflows", other_exp, "#94A3B8", "rgba(148, 163, 184, 0.28)"))
    total_exp = core_exp + noncore_exp + other_exp
    net_retained = max(0.0, total_inc - total_exp)
    if net_retained > 0:
        out_targets.append(
            ("Net Retained & Invested", net_retained, "#38BDF8", "rgba(56, 189, 248, 0.30)")
        )
    elif deployed > 0:
        out_targets.append(
            ("Capital Deployed (3M Avg)", deployed, "#38BDF8", "rgba(56, 189, 248, 0.30)")
        )

    for lbl, amt, col, lcol in out_targets:
        t_idx = len(nodes)
        nodes.append(SankeyNode(label=lbl, color=col))
        links.append(SankeyLink(source=pool_idx, target=t_idx, value=amt, color=lcol))

    return nodes, links


def _render_sankey_and_fire_row(snapshot: OverviewSnapshot) -> None:
    """Render money flow Sankey and FIRE coverage gauge side-by-side when available."""
    sankey_data = _sankey_inputs(snapshot)
    sankey_fig = (
        build_sankey_figure(
            sankey_data[0],
            sankey_data[1],
            currency_id=snapshot.currency_id,
            height=340,
        )
        if sankey_data is not None
        else None
    )

    fire_fig = None
    if snapshot.fire_series and snapshot.fire_series[-1].fi_coverage is not None:
        latest = snapshot.fire_series[-1]
        cov_pct = float(latest.fi_coverage or 0.0) * 100.0
        mc_txt = (
            f" · MC {format_percent(latest.success_probability, decimals=0)}"
            if latest.success_probability is not None
            else ""
        )
        fire_fig = build_gauge_bullet_figure(
            cov_pct,
            title=f"FI Coverage vs 100% Target{mc_txt}",
            max_value=max(100.0, round(cov_pct * 1.15, 0)),
            target_value=100.0,
            suffix="%",
            height=340,
        )

    if sankey_fig and fire_fig:
        with ui.element("div").classes("studio-chart-grid"):
            chart_panel(
                "Personal Money Flow Sankey",
                f"How your {snapshot.period_label} income flows into Core, Non-Core & Retained Capital",
                sankey_fig,
                source_caption="Source: gold.cashflow_income_breakdown + gold.cashflow_expense_breakdown",
                drill_route="/household",
            )
            chart_panel(
                "Financial Independence Progress Gauge",
                "Current FI Coverage against 100% Target with Monte Carlo success context",
                fire_fig,
                source_caption="Source: gold.wealth_fire_analytics",
                drill_route="/fire",
            )
    elif sankey_fig:
        chart_panel(
            "Personal Money Flow Sankey",
            f"How your {snapshot.period_label} income streams flow into Core Essentials, Non-Core Lifestyle & Retained Capital",
            sankey_fig,
            source_caption="Source: gold.cashflow_income_breakdown + gold.cashflow_expense_breakdown",
            drill_route="/household",
        )


def render_health_footer(snapshot: OverviewSnapshot) -> None:
    """Render compact single-row PFETL Control Plane & Meta freshness strip."""
    rh = snapshot.run_health
    run_short = rh.latest_run_id[:8] if rh.latest_run_id else "None"
    with ui.card().classes("studio-card w-full px-4 py-3 rounded-2xl"):
        with ui.row().classes("w-full items-center justify-between gap-3 flex-wrap"):
            with ui.row().classes("items-center gap-3 flex-wrap"):
                ui.icon("verified_user", size="sm").style(f"color: {StudioColor.SUCCESS}")
                ui.label("Data Health & Provenance").classes("text-xs font-semibold").style(
                    f"color: {StudioColor.TEXT}"
                )
                status_badge(
                    f"Run {run_short} ({rh.status or 'UNKNOWN'})",
                    tone=BadgeTone.SUCCESS if rh.status == "SUCCESS" else BadgeTone.WARNING,
                )
                status_badge(
                    f"{rh.surfaces_discovered}/{rh.surfaces_expected} Surfaces",
                    tone=BadgeTone.INFO,
                )
                if rh.warehouse_rows_total > 0:
                    ui.label(
                        f"{rh.warehouse_rows_total:,} tracked rows across "
                        f"{rh.gold_tables_populated} Gold tables"
                    ).classes("text-xs tabular-nums").style(f"color: {StudioColor.MUTED}")

            ui.button(
                "Operations & Logs",
                icon="engineering",
                on_click=lambda: ui.navigate.to("/operations"),
            ).props("outline dense size=sm no-caps color=primary")


def render_overview_body(snapshot: OverviewSnapshot) -> None:
    """Render ready/empty Overview cockpit from an immutable ``OverviewSnapshot``."""
    if snapshot.state != "ready":
        empty_state_panel(
            title=(
                "No Completed PFETL Run Recorded"
                if snapshot.state == "no_run"
                else "Overview Analytical Data Unavailable"
            ),
            message=snapshot.diagnostics[0]
            if snapshot.diagnostics
            else "No populated Gold rows match the active period.",
            reason=(
                EmptyStateReason.UNSUPPORTED_DATASET
                if snapshot.state == "no_run"
                else EmptyStateReason.EMPTY_PERIOD
            ),
            icon="hourglass_empty",
            action_label="Inspect Operations & Runs",
            action_target="/operations",
        )
        render_health_footer(snapshot)
        return

    ui.label("Key Financial Highlights & Breakups").classes(
        "text-xs font-semibold uppercase tracking-wider"
    ).style(f"color: {StudioColor.DIM}")
    render_kpi_strip(snapshot.primary_kpis, snapshot.currency_id, compact=False)

    ui.label("Portfolio Alpha, Book-vs-Market, Wealth Origin & Pipeline Telemetry").classes(
        "text-xs font-semibold uppercase tracking-wider mt-2"
    ).style(f"color: {StudioColor.DIM}")
    render_kpi_strip(snapshot.secondary_kpis, snapshot.currency_id, compact=True)

    render_attribution_bridge(snapshot)
    _render_sankey_and_fire_row(snapshot)

    ui.label("Net Worth Split by Asset Group (Market vs Book)").classes(
        "text-xs font-semibold uppercase tracking-wider mt-2"
    ).style(f"color: {StudioColor.DIM}")
    chart_panel(
        "Net Worth Split by Asset Group",
        "Closing Market vs Book balance across wealth asset groups (including liabilities)",
        build_wealth_asset_split_figure(
            snapshot.wealth_split,
            currency_id=snapshot.currency_id,
            comp_points=snapshot.comp_wealth_split,
            comp_label=snapshot.comp_label or "Prior",
        ),
        source_caption="Source: gold.wealth_asset_breakdown + silver.dim_asset_category",
        drill_route="/wealth",
    )

    ui.label("Wealth, Cashflow & Portfolio Trends").classes(
        "text-xs font-semibold uppercase tracking-wider mt-2"
    ).style(f"color: {StudioColor.DIM}")
    with ui.element("div").classes("studio-chart-grid"):
        chart_panel(
            "Net Worth & Attribution",
            f"Market vs Book Net Worth decomposed into Net Savings & Market Return ({snapshot.chart_window_label})",
            build_net_worth_attribution_figure(
                snapshot.net_worth_series,
                currency_id=snapshot.currency_id,
                comp_points=snapshot.comp_net_worth_series,
                comp_label=snapshot.comp_label or "Prior",
            ),
            source_caption="Source: gold.core_monthly_fact",
            drill_route="/wealth",
        )
        chart_panel(
            "Cashflow & Savings Flow",
            f"Monthly Income, Expense & Net Cashflow ({snapshot.chart_window_label})",
            build_cashflow_efficiency_figure(
                snapshot.cashflow_series,
                currency_id=snapshot.currency_id,
                comp_points=snapshot.comp_cashflow_series,
                comp_label=snapshot.comp_label or "Prior",
            ),
            source_caption="Source: gold.core_monthly_fact + cashflow_efficiency_analytics",
            drill_route="/household",
        )
        chart_panel(
            "Portfolio Valuation & Return",
            f"Market Value vs Cost Basis and Portfolio vs Benchmark XIRR ({snapshot.chart_window_label})",
            build_portfolio_return_figure(
                snapshot.portfolio_series, currency_id=snapshot.currency_id
            ),
            source_caption="Source: gold.investment_by_portfolio (Closing_Date)",
            drill_route="/investments",
        )
        chart_panel(
            "FIRE Coverage & Simulation Probability",
            f"Current FI Coverage vs Monte Carlo Probability of Success ({snapshot.chart_window_label})",
            build_fire_trajectory_figure(snapshot.fire_series),
            source_caption="Source: gold.wealth_fire_analytics",
            drill_route="/fire",
        )

    ui.label("Income & Expense Breakup, Capital Deployment & Asset Class Mix").classes(
        "text-xs font-semibold uppercase tracking-wider mt-2"
    ).style(f"color: {StudioColor.DIM}")
    with ui.element("div").classes("studio-chart-grid"):
        chart_panel(
            "Income Breakup by Source",
            f"Top positive income categories across {snapshot.period_label}",
            build_category_breakup_figure(
                snapshot.income_breakup,
                currency_id=snapshot.currency_id,
                bar_color="rgba(52, 211, 153, 0.80)",
            ),
            source_caption="Source: gold.cashflow_income_breakdown",
            drill_route="/household",
        )
        chart_panel(
            "Expense Breakup by Group",
            f"Top expense groups (Core vs Non-Core, Fixed vs Variable) across {snapshot.period_label}",
            build_category_breakup_figure(
                snapshot.expense_breakup,
                currency_id=snapshot.currency_id,
                bar_color="rgba(251, 191, 36, 0.80)",
            ),
            source_caption="Source: gold.cashflow_expense_breakdown",
            drill_route="/household",
        )
        chart_panel(
            "Capital Deployment vs Redemptions",
            f"Gross invested, redeemed & net investment flow ({snapshot.chart_window_label})",
            build_deployment_flow_figure(
                snapshot.cashflow_series, currency_id=snapshot.currency_id
            ),
            source_caption="Source: gold.cashflow_efficiency_analytics",
            drill_route="/investments",
        )
        chart_panel(
            "Asset Class Allocation & Alpha",
            "Market Value, Portfolio Weight, XIRR & Active Return by Instrument Class",
            build_asset_class_mix_figure(
                snapshot.asset_class_mix, currency_id=snapshot.currency_id
            ),
            source_caption="Source: gold.investment_by_class",
            drill_route="/investments",
        )

    render_health_footer(snapshot)


__all__ = [
    "render_attribution_bridge",
    "render_health_footer",
    "render_overview_body",
]
