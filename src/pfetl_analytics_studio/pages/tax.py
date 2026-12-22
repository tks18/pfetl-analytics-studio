"""Tax page module — FY tax cockpit, reconciliation, events, and harvesting."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from typing import Any

from nicegui import run, ui

from pfetl_analytics_studio.analytics import (
    InvestmentAnalytics,
    OverviewKPI,
    TaxAnalytics,
    TaxEventFilter,
    TaxFYParameters,
)
from pfetl_analytics_studio.context import ROUTES_BY_ID, AppContext
from pfetl_analytics_studio.data import QueryCache
from pfetl_analytics_studio.pages import render_domain_workspace
from pfetl_analytics_studio.semantic import FilterField
from pfetl_analytics_studio.ui import (
    BadgeTone,
    TableColumn,
    bounded_data_table,
    build_tax_breakdown_yoy_figure,
    build_tax_completeness_figure,
    build_tax_composition_donut_figure,
    build_tax_effective_rate_figure,
    build_tax_events_cumulative_figure,
    build_tax_events_status_source_figure,
    build_tax_events_subhead_figure,
    build_tax_events_timeline_figure,
    build_tax_fy_readiness_figure,
    build_tax_fy_trend_figure,
    build_tax_harvesting_exposure_figure,
    build_tax_harvesting_holding_figure,
    build_tax_head_breakdown_figure,
    build_tax_head_rate_quadrant_figure,
    build_tax_head_sankey_figure,
    build_tax_indicative_exposure_figure,
    build_tax_multi_fy_liability_figure,
    build_tax_recon_bridge_figure,
    build_tax_recon_liability_figure,
    build_tax_recon_yoy_figure,
    build_tax_source_type_figure,
    build_tax_waterfall_figure,
    chart_panel,
    empty_state_panel,
    error_state_panel,
    format_currency,
    format_metric_value,
    format_percent,
    kpi_card,
    loading_state_card,
    open_lot_detail_dialog,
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
    ("overview", "Tax Position", "account_balance"),
    ("breakdown", "Income & Tax Breakdown", "category"),
    ("reconciliation", "Reconciliation & Completeness", "fact_check"),
    ("events", "Events & Harvesting", "receipt_long"),
)


def render_tax_page(  # pylint: disable=too-many-statements
    context: AppContext,
    *,
    cache: QueryCache | None = None,
    initial_tab: str = "overview",
    on_tab_change: Callable[[str], Any] | None = None,
) -> None:
    """Render the Tax workspace from shared `AppContext`."""
    route = ROUTES_BY_ID["tax"]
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

        with (
            ui.card()
            .classes("w-full p-3")
            .style(
                "background: rgba(245, 158, 11, 0.10); border: 1px solid rgba(245, 158, 11, 0.35);"
            )
        ):
            with ui.row().classes("items-center gap-2"):
                ui.icon("info_outline", size="18px").style("color: #FBBF24;")
                ui.label(
                    "Indicative / estimated, not statutory tax liability. Figures reflect PFETL rules and estimate completeness metadata."
                ).classes("text-caption font-medium").style("color: #FDE68A;")

        if context.profile is None:
            render_domain_workspace(
                context=context,
                route=route,
                workspace_views=tuple(lbl for _, lbl, _ in _SUB_TABS),
                upstream_sources=(
                    "gold.tax_financial_year_summary",
                    "gold.tax_income_breakdown",
                    "gold.tax_reconciliation",
                    "silver.fact_tax_events",
                    "silver.ref_financial_year_parameters",
                ),
            )
            return

        profile = context.profile
        active_tab = initial_tab if any(t[0] == initial_tab for t in _SUB_TABS) else "overview"

        initial_fy: str | None = None
        for spec in context.filters.filters:
            if spec.field == FilterField.FY and spec.value is not None:
                initial_fy = str(spec.value[0] if isinstance(spec.value, tuple) else spec.value)
                break

        fy_state: dict[str, Any] = {
            "fy": initial_fy,
            "active_tab": active_tab,
            "summary": None,
            "currency_id": "INR_INR",
            "suppress_fy_evt": False,
        }
        tab_gens: dict[str, int] = {
            "summary": 0,
            "breakdown": 0,
            "reconciliation": 0,
            "events": 0,
        }
        rendered_tabs: set[str] = set()

        with ui.element("div").classes("studio-filter-bar w-full"):
            with ui.row().classes("w-full items-center justify-between flex-wrap gap-3"):
                fy_sel = (
                    ui.select(options={}, value=None, label="Financial Year")
                    .props("dense outlined dark")
                    .classes("w-48")
                )
                status_box = ui.row().classes("items-center gap-2 flex-wrap")

        with ui.tabs().classes("w-full studio-subtabs") as tabs:
            for tab_id, tab_label, tab_icon in _SUB_TABS:
                ui.tab(tab_id, label=tab_label, icon=tab_icon)
        tabs.set_value(active_tab)

        with ui.tab_panels(tabs, value=active_tab).classes("w-full bg-transparent p-0"):
            p_overview = ui.tab_panel("overview").classes("p-0 pt-3")
            p_breakdown = ui.tab_panel("breakdown").classes("p-0 pt-3")
            p_recon = ui.tab_panel("reconciliation").classes("p-0 pt-3")
            p_events = ui.tab_panel("events").classes("p-0 pt-3")

        def _render_overview_from_summary(summary: Any, active_fy: str, currency_id: str) -> None:
            p_overview.clear()
            with p_overview:
                if summary is None or summary.state != "ready":
                    empty_state_panel(
                        "No Tax summary found",
                        "No Gold tax summary data matched the selected Financial Year.",
                        icon="account_balance",
                    )
                else:
                    ov_parts: list[str] = []
                    for k in summary.kpis:
                        if k.available and k.value is not None:
                            val_txt = format_metric_value(
                                k.value,
                                k.format,
                                currency_id=currency_id,
                                compact=True,
                                unit_suffix=k.unit_suffix,
                            )
                            ov_parts.append(f"{k.label} {val_txt}")
                        if len(ov_parts) >= 4:
                            break
                    if ov_parts:
                        summary_banner(
                            " · ".join(ov_parts),
                            label=f"FY {active_fy} Tax Summary" if active_fy else "Tax Summary",
                            icon="account_balance",
                        )
                    _render_kpi_grid(summary.kpis, currency_id)
                    with ui.element("div").classes("studio-chart-grid w-full mb-4"):
                        _render_chart_card(
                            "How Gross Tax Becomes Net Payable",
                            build_tax_waterfall_figure(summary, currency_id),
                            "gold.tax_financial_year_summary",
                        )
                        _render_chart_card(
                            "What Makes Up This Year’s Tax",
                            build_tax_composition_donut_figure(summary, currency_id),
                            "gold.tax_financial_year_summary",
                        )
                        _render_chart_card(
                            "Current Tax Exposure & Offsets",
                            build_tax_indicative_exposure_figure(summary, currency_id),
                            "gold.tax_financial_year_summary",
                        )
                        _render_chart_card(
                            "Gross Tax, Credits & Effective Rate Across Years",
                            build_tax_multi_fy_liability_figure(summary.all_fy_rows, currency_id),
                            "gold.tax_financial_year_summary",
                        )
                        _render_chart_card(
                            "How Income & Tax Are Trending",
                            build_tax_fy_trend_figure(summary.all_fy_rows, currency_id),
                            "gold.tax_financial_year_summary",
                        )
                        _render_chart_card(
                            "How Complete Is the Tax Evidence?",
                            build_tax_fy_readiness_figure(summary.all_fy_rows),
                            "gold.tax_financial_year_summary",
                        )
                    _render_multi_fy_comparison_table(summary.all_fy_rows, active_fy, currency_id)
                    _render_fy_params_card(summary.fy_params, active_fy, currency_id)

        def _ensure_tab_rendered(tab_key: str) -> None:
            if tab_key in rendered_tabs:
                return
            summary = fy_state["summary"]
            if summary is None:
                return
            rendered_tabs.add(tab_key)
            active_fy = str(summary.fy or "")
            currency_id = str(fy_state["currency_id"] or "INR_INR")

            if tab_key == "overview":
                _render_overview_from_summary(summary, active_fy, currency_id)
            elif tab_key == "breakdown":
                _load_breakdown_tab(
                    p_breakdown, context, active_fy, currency_id, tab_gens, cache=cache
                )
            elif tab_key == "reconciliation":
                _load_reconciliation_tab(
                    p_recon, context, active_fy, currency_id, tab_gens, cache=cache
                )
            elif tab_key == "events":
                _load_events_tab(p_events, context, active_fy, currency_id, tab_gens, cache=cache)

        def _apply_summary(summary: Any) -> None:
            if summary.available_fys:
                fy_opts = {f: f"FY {f}" for f in summary.available_fys}
                fy_state["suppress_fy_evt"] = True
                try:
                    fy_sel.options = fy_opts
                    fy_sel.value = summary.fy or summary.available_fys[0]
                    fy_sel.update()
                finally:
                    fy_state["suppress_fy_evt"] = False
                fy_state["fy"] = summary.fy

            status_box.clear()
            with status_box:
                if summary.fy:
                    status_badge(f"FY {summary.fy}", tone=BadgeTone.INFO)
                status_badge(
                    "Ledger Tax: Complete"
                    if summary.ledger_tax_estimate_complete
                    else f"Ledger Tax: Incomplete ({summary.ledger_tax_estimate_missing_count} missing)",
                    tone=BadgeTone.INFO
                    if summary.ledger_tax_estimate_complete
                    else BadgeTone.WARNING,
                )
                status_badge(
                    "Inv. Tax: Complete"
                    if summary.investment_tax_estimate_complete
                    else f"Inv. Tax: Incomplete ({summary.investment_tax_estimate_missing_count} missing)",
                    tone=BadgeTone.INFO
                    if summary.investment_tax_estimate_complete
                    else BadgeTone.WARNING,
                )
                if summary.check_required_count > 0:
                    status_badge(
                        f"Check Required: {summary.check_required_count}",
                        tone=BadgeTone.WARNING,
                    )

            fy_state["summary"] = summary
            fy_state["currency_id"] = summary.currency_id or "INR_INR"
            rendered_tabs.clear()
            _ensure_tab_rendered(str(fy_state["active_tab"]))

        def _load_summary() -> None:
            tab_gens["summary"] += 1
            captured_gen = tab_gens["summary"]
            req_fy = fy_state["fy"]

            def _fetch_summary_sync() -> Any:
                return TaxAnalytics.fy_summary(
                    profile,
                    req_fy,
                    period_context=context.period_context,
                    run_id=context.provenance.run_id if context.provenance else None,
                    provenance=context.provenance,
                    catalog_snapshot=context.catalog_snapshot,
                    cache=cache,
                )

            if not _has_running_loop():
                try:
                    _apply_summary(_fetch_summary_sync())
                except Exception as exc:  # noqa: BLE001
                    p_overview.clear()
                    with p_overview:
                        error_state_panel("Unable to load Tax FY summary", str(exc))
                return

            if fy_state["summary"] is None:
                p_overview.clear()
                with p_overview:
                    loading_state_card("Loading Tax FY summary...")

            async def _load_async() -> None:
                fy_sel.disable()
                try:
                    summary = await run.io_bound(_fetch_summary_sync)
                except Exception as exc:  # noqa: BLE001
                    if captured_gen == tab_gens["summary"]:
                        p_overview.clear()
                        with p_overview:
                            error_state_panel("Unable to load Tax FY summary", str(exc))
                    return
                finally:
                    fy_sel.enable()
                if captured_gen == tab_gens["summary"]:
                    _apply_summary(summary)

            ui.timer(0.01, _load_async, once=True)

        def _handle_tab_change(evt: Any) -> None:
            tab_key = str(getattr(evt, "value", None) or "overview")
            fy_state["active_tab"] = tab_key
            _ensure_tab_rendered(tab_key)
            if on_tab_change is not None:
                on_tab_change(tab_key)

        tabs.on_value_change(_handle_tab_change)

        def _on_fy_change(e: Any) -> None:
            if fy_state["suppress_fy_evt"]:
                return
            fy_state["fy"] = str(e.value) if e.value else None
            _load_summary()

        fy_sel.on_value_change(_on_fy_change)
        _load_summary()


def _load_breakdown_tab(
    panel: ui.tab_panel,
    context: AppContext,
    fy: str,
    currency_id: str,
    tab_gens: dict[str, int],
    *,
    cache: QueryCache | None = None,
) -> None:
    profile = context.profile
    if profile is None or not fy:
        panel.clear()
        with panel:
            empty_state_panel(
                "No income breakdown rows", f"No breakdown rows for FY {fy}.", icon="category"
            )
        return

    tab_gens["breakdown"] += 1
    captured = tab_gens["breakdown"]
    global_head: str | None = None
    for spec in context.filters.filters:
        if spec.field == FilterField.INCOME_HEAD and spec.value is not None:
            global_head = str(spec.value[0] if isinstance(spec.value, tuple) else spec.value)
            break

    def _fetch_sync() -> Any:
        return TaxAnalytics.income_breakdown(
            profile,
            fy,
            income_head=global_head,
            run_id=context.provenance.run_id if context.provenance else None,
            provenance=context.provenance,
            catalog_snapshot=context.catalog_snapshot,
            cache=cache,
        )

    if not _has_running_loop():
        panel.clear()
        with panel:
            _render_breakdown_body(_fetch_sync(), fy, currency_id)
        return

    panel.clear()
    with panel:
        loading_state_card(f"Loading FY {fy} income head breakdown...")

    async def _load_async() -> None:
        try:
            snap = await run.io_bound(_fetch_sync)
        except Exception as exc:  # noqa: BLE001
            if captured == tab_gens["breakdown"]:
                panel.clear()
                with panel:
                    error_state_panel("Unable to load income breakdown", str(exc))
            return
        if captured == tab_gens["breakdown"]:
            panel.clear()
            with panel:
                _render_breakdown_body(snap, fy, currency_id)

    ui.timer(0.01, _load_async, once=True)


def _render_breakdown_body(snap: Any, fy: str, currency_id: str) -> None:
    if snap.state != "ready":
        empty_state_panel(
            "No income breakdown rows", f"No breakdown rows for FY {fy}.", icon="category"
        )
        return

    prior_fy = getattr(snap, "prior_fy", None)
    prior_rows: tuple[Any, ...] = tuple(getattr(snap, "prior_rows", ()) or ())
    prior_by_key = {(r.income_head, r.tax_sub_head, r.source_type): r for r in prior_rows}

    filter_state: dict[str, str] = {"src": "ALL", "head": "ALL"}
    body_box = ui.column().classes("w-full gap-4")

    with ui.row().classes("w-full items-center gap-2 flex-wrap mb-3"):
        src_sel = (
            ui.select(
                options={"ALL": "All Sources", **{s: s for s in snap.available_source_types}},
                value="ALL",
                label="Source Type",
            )
            .props("dense outlined dark")
            .classes("w-44")
        )
        head_sel = (
            ui.select(
                options={"ALL": "All Income Heads", **{h: h for h in snap.available_income_heads}},
                value="ALL",
                label="Income Head",
            )
            .props("dense outlined dark")
            .classes("w-52")
        )

    def _draw_breakdown() -> None:
        cur_rows = [
            r
            for r in snap.rows
            if (filter_state["src"] == "ALL" or r.source_type == filter_state["src"])
            and (filter_state["head"] == "ALL" or r.income_head == filter_state["head"])
        ]
        prev_rows = [
            r
            for r in prior_rows
            if (filter_state["src"] == "ALL" or r.source_type == filter_state["src"])
            and (filter_state["head"] == "ALL" or r.income_head == filter_state["head"])
        ]

        tot_amt = sum(r.event_amount_inr for r in cur_rows)
        tot_tax = sum(r.estimated_tax_inr for r in cur_rows)
        tot_ev = sum(r.event_count for r in cur_rows)
        tot_miss = sum(r.estimated_tax_missing_count for r in cur_rows)
        tot_chk = sum(r.check_required_count for r in cur_rows)
        eff_rate = (tot_tax / tot_amt) if tot_amt > 0 else None
        prev_amt = sum(r.event_amount_inr for r in prev_rows) if prev_rows else None
        prev_tax = sum(r.estimated_tax_inr for r in prev_rows) if prev_rows else None
        yoy_amt_pct = (
            ((tot_amt - prev_amt) / abs(prev_amt)) if prev_amt not in (None, 0.0) else None
        )
        yoy_tax_pct = (
            ((tot_tax - prev_tax) / abs(prev_tax)) if prev_tax not in (None, 0.0) else None
        )

        head_totals: dict[str, float] = {}
        for r in cur_rows:
            head_totals[r.income_head] = head_totals.get(r.income_head, 0.0) + r.event_amount_inr
        top_head, top_head_amt = (
            max(head_totals.items(), key=lambda kv: abs(kv[1])) if head_totals else ("—", 0.0)
        )
        top_sub_row = max(cur_rows, key=lambda r: abs(r.estimated_tax_inr)) if cur_rows else None

        body_box.clear()
        with body_box:
            tax_summary = _build_tax_breakdown_summary(
                tot_amt, tot_tax, eff_rate, tot_miss, currency_id
            )
            if tax_summary:
                summary_banner(tax_summary, label="Tax Summary", icon="receipt_long")
            with ui.element("div").classes("studio-kpi-grid w-full"):
                kpi_card(
                    title="Taxable Event Base in View",
                    value=format_currency(tot_amt, currency_id, compact=True),
                    subtitle=f"{len(cur_rows)} sub-head rows · {tot_ev} events in the active slice.",
                    delta=(
                        f"{'+' if (yoy_amt_pct or 0) >= 0 else ''}{yoy_amt_pct * 100:.1f}% vs FY {prior_fy}"
                        if yoy_amt_pct is not None and prior_fy
                        else None
                    ),
                    delta_tone=BadgeTone.INFO if (yoy_amt_pct or 0) >= 0 else BadgeTone.WARNING,
                    icon="payments",
                )
                kpi_card(
                    title="Estimated Tax on Selected Events",
                    value=format_currency(tot_tax, currency_id, compact=True),
                    subtitle="Aggregated across the filtered income sub-heads.",
                    delta=(
                        f"{'+' if (yoy_tax_pct or 0) >= 0 else ''}{yoy_tax_pct * 100:.1f}% vs FY {prior_fy}"
                        if yoy_tax_pct is not None and prior_fy
                        else None
                    ),
                    delta_tone=BadgeTone.WARNING if (yoy_tax_pct or 0) > 0 else BadgeTone.SUCCESS,
                    icon="receipt_long",
                )
                kpi_card(
                    title="Effective Tax Rate",
                    value=format_percent(eff_rate) if eff_rate is not None else "—",
                    subtitle="Estimated tax divided by positive event amount.",
                    icon="percent",
                )
                kpi_card(
                    title="Largest Income Head",
                    value=top_head,
                    subtitle=f"Amount: {format_currency(top_head_amt, currency_id, compact=True)}",
                    icon="category",
                )
                kpi_card(
                    title="Largest Tax Sub-Head",
                    value=(top_sub_row.tax_sub_head[:22] if top_sub_row else "—"),
                    subtitle=(
                        f"Estimated tax: {format_currency(top_sub_row.estimated_tax_inr, currency_id, compact=True)}"
                        if top_sub_row
                        else "No sub-head data"
                    ),
                    icon="label",
                )
                kpi_card(
                    title="Estimate Completeness",
                    value=f"{tot_ev - tot_miss}/{tot_ev}",
                    subtitle="Complete" if tot_miss == 0 else f"{tot_miss} missing estimates.",
                    breakups=[("Check Req", str(tot_chk))],
                    icon="fact_check",
                )

            with ui.element("div").classes("studio-chart-grid w-full"):
                _render_chart_card(
                    "How Income Flows Into Tax",
                    build_tax_head_sankey_figure(cur_rows, currency_id),
                    "gold.tax_income_breakdown",
                )
                _render_chart_card(
                    "Tax by Income Sub-Head",
                    build_tax_head_breakdown_figure(cur_rows, currency_id),
                    "gold.tax_income_breakdown",
                )
                _render_chart_card(
                    "Tax by Source Type",
                    build_tax_source_type_figure(cur_rows, currency_id),
                    "gold.tax_income_breakdown",
                )
                _render_chart_card(
                    "Income Share vs Effective Tax Rate",
                    build_tax_head_rate_quadrant_figure(cur_rows, currency_id),
                    "gold.tax_income_breakdown",
                )
                _render_chart_card(
                    "Effective Tax Rate by Sub-Head",
                    build_tax_effective_rate_figure(cur_rows),
                    "gold.tax_income_breakdown",
                )
                _render_chart_card(
                    "How the Income-Head Mix Changed Year over Year",
                    build_tax_breakdown_yoy_figure(cur_rows, prev_rows, fy, prior_fy, currency_id),
                    "gold.tax_income_breakdown",
                )

            cols = [
                TableColumn(name="head", label="Income Head", field="head", align="left"),
                TableColumn(name="sub", label="Tax Sub-Head", field="sub", align="left"),
                TableColumn(name="src", label="Source", field="src", align="left"),
                TableColumn(name="amt", label="Event Amount", field="amt", align="right"),
                TableColumn(
                    name="prev_amt",
                    label=f"Prior ({prior_fy or '—'})",
                    field="prev_amt",
                    align="right",
                ),
                TableColumn(name="yoy", label="YoY Δ", field="yoy", align="right"),
                TableColumn(name="tax", label="Est. Tax", field="tax", align="right"),
                TableColumn(name="rate", label="Eff. Rate", field="rate", align="right"),
                TableColumn(name="comp", label="Complete", field="comp", align="left"),
                TableColumn(name="ev", label="Ready/Ev", field="ev", align="right"),
                TableColumn(name="chk", label="Check Req", field="chk", align="right"),
            ]
            rows: list[dict[str, str]] = []
            for r in cur_rows:
                pr = prior_by_key.get((r.income_head, r.tax_sub_head, r.source_type))
                p_amt = pr.event_amount_inr if pr is not None else None
                yoy_str = (
                    f"{((r.event_amount_inr - p_amt) / abs(p_amt)) * 100:+.1f}%"
                    if p_amt not in (None, 0.0)
                    else "—"
                )
                eff = (r.estimated_tax_inr / r.event_amount_inr) if r.event_amount_inr > 0 else None
                rows.append(
                    {
                        "head": r.income_head,
                        "sub": r.tax_sub_head,
                        "src": r.source_type,
                        "amt": format_currency(r.event_amount_inr, currency_id),
                        "prev_amt": format_currency(p_amt, currency_id)
                        if p_amt is not None
                        else "—",
                        "yoy": yoy_str,
                        "tax": format_currency(r.estimated_tax_inr, currency_id),
                        "rate": format_percent(eff) if eff is not None else "—",
                        "comp": "Yes"
                        if r.estimated_tax_complete
                        else f"No ({r.estimated_tax_missing_count} miss)",
                        "ev": f"{r.ready_count}/{r.event_count}",
                        "chk": str(r.check_required_count),
                    }
                )
            bounded_data_table(
                title=f"Tax Income Breakdown — FY {fy} ({len(rows)})",
                columns=cols,
                rows=rows,
                pagination=15,
            )

    def _on_filter(_evt: Any) -> None:
        filter_state["src"] = str(src_sel.value or "ALL")
        filter_state["head"] = str(head_sel.value or "ALL")
        _draw_breakdown()

    src_sel.on_value_change(_on_filter)
    head_sel.on_value_change(_on_filter)
    _draw_breakdown()


def _load_reconciliation_tab(
    panel: ui.tab_panel,
    context: AppContext,
    fy: str,
    currency_id: str,
    tab_gens: dict[str, int],
    *,
    cache: QueryCache | None = None,
) -> None:
    profile = context.profile
    if profile is None or not fy:
        panel.clear()
        with panel:
            empty_state_panel(
                "No reconciliation rows", f"No reconciliation rows for FY {fy}.", icon="fact_check"
            )
        return

    tab_gens["reconciliation"] += 1
    captured = tab_gens["reconciliation"]

    def _fetch_sync() -> Any:
        return TaxAnalytics.reconciliation(
            profile,
            fy,
            run_id=context.provenance.run_id if context.provenance else None,
            provenance=context.provenance,
            catalog_snapshot=context.catalog_snapshot,
            cache=cache,
        )

    if not _has_running_loop():
        panel.clear()
        with panel:
            _render_reconciliation_body(_fetch_sync(), fy, currency_id)
        return

    panel.clear()
    with panel:
        loading_state_card(f"Loading FY {fy} tax reconciliation...")

    async def _load_async() -> None:
        try:
            snap = await run.io_bound(_fetch_sync)
        except Exception as exc:  # noqa: BLE001
            if captured == tab_gens["reconciliation"]:
                panel.clear()
                with panel:
                    error_state_panel("Unable to load tax reconciliation", str(exc))
            return
        if captured == tab_gens["reconciliation"]:
            panel.clear()
            with panel:
                _render_reconciliation_body(snap, fy, currency_id)

    ui.timer(0.01, _load_async, once=True)


def _render_reconciliation_body(snap: Any, fy: str, currency_id: str) -> None:
    if snap.state != "ready":
        empty_state_panel(
            "No reconciliation rows", f"No reconciliation rows for FY {fy}.", icon="fact_check"
        )
        return

    prior_fy = getattr(snap, "prior_fy", None)
    prior_rows: tuple[Any, ...] = tuple(getattr(snap, "prior_rows", ()) or ())
    tot_liab = sum(r.total_indicative_tax_liability for r in snap.rows)
    tot_cred = sum(r.tax_credit_amount for r in snap.rows)
    tot_net = sum(r.indicative_net_tax_payable for r in snap.rows)
    tot_led = sum(r.ledger_tax_event_amount for r in snap.rows)
    tot_qnt = sum(r.quant_realized_gain_loss for r in snap.rows)
    tot_diff = sum(r.investment_source_difference_inr for r in snap.rows)
    tot_excl = sum(r.excluded_non_taxable_amount for r in snap.rows)
    tot_excl_inv = sum(r.excluded_investment_ledger_amount for r in snap.rows)
    tot_cred_ev = sum(r.tax_credit_event_count for r in snap.rows)
    tot_chk_ev = sum(r.check_required_count for r in snap.rows)
    comp_subs = sum(1 for r in snap.rows if r.total_tax_estimate_complete)
    prev_liab = sum(r.total_indicative_tax_liability for r in prior_rows) if prior_rows else None
    yoy_liab = ((tot_liab - prev_liab) / abs(prev_liab)) if prev_liab not in (None, 0.0) else None

    rec_summary = (
        f"Gross liability {format_currency(tot_liab, currency_id, compact=True)} · "
        f"credits {format_currency(tot_cred, currency_id, compact=True)} ({tot_cred_ev} events) · "
        f"net payable {format_currency(tot_net, currency_id, compact=True)} · "
        f"ledger diff {format_currency(tot_diff, currency_id, compact=True, signed=True)} · "
        f"{comp_subs}/{len(snap.rows)} sub-heads complete"
    )
    summary_banner(
        rec_summary,
        label=f"FY {fy} Reconciliation" if fy else "Reconciliation",
        icon="fact_check",
    )

    with ui.element("div").classes("studio-kpi-grid w-full mb-4"):
        kpi_card(
            title="Gross Tax Liability",
            value=format_currency(tot_liab, currency_id, compact=True),
            subtitle="Reconciled across all tax sub-heads.",
            delta=(
                f"{'+' if (yoy_liab or 0) >= 0 else ''}{yoy_liab * 100:.1f}% vs FY {prior_fy}"
                if yoy_liab is not None and prior_fy
                else None
            ),
            delta_tone=BadgeTone.WARNING if (yoy_liab or 0) > 0 else BadgeTone.INFO,
            icon="account_balance",
        )
        kpi_card(
            title="Tax Credits / TDS",
            value=format_currency(tot_cred, currency_id, compact=True),
            subtitle=f"{tot_cred_ev} tax-credit events.",
            icon="verified",
        )
        kpi_card(
            title="Net Tax Payable",
            value=format_currency(tot_net, currency_id, compact=True),
            subtitle="Gross liability after tax credits / TDS.",
            breakups=[("Gross", format_currency(tot_liab, currency_id, compact=True))],
            icon="savings",
        )
        kpi_card(
            title="Ledger vs Quant Tax Base",
            value=format_currency(tot_led, currency_id, compact=True),
            subtitle="Ledger tax events compared with Quant realized P&L.",
            breakups=[
                ("Quant P&L", format_currency(tot_qnt, currency_id, compact=True)),
                ("Source Diff", format_currency(tot_diff, currency_id, compact=True)),
            ],
            icon="compare_arrows",
        )
        kpi_card(
            title="Excluded / Non-Taxable Amounts",
            value=format_currency(tot_excl + tot_excl_inv, currency_id, compact=True),
            subtitle="Non-taxable and investment-ledger exclusions.",
            breakups=[
                ("Non-Taxable", format_currency(tot_excl, currency_id, compact=True)),
                ("Inv. Ledger", format_currency(tot_excl_inv, currency_id, compact=True)),
            ],
            icon="filter_alt_off",
        )
        kpi_card(
            title="Reconciliation Completeness",
            value=f"{comp_subs}/{len(snap.rows)}",
            subtitle="Tax sub-heads with complete estimates.",
            breakups=[("Check Req", str(tot_chk_ev))],
            icon="fact_check",
        )

    with ui.element("div").classes("studio-chart-grid w-full mb-4"):
        _render_chart_card(
            "Ledger vs Quant Reconciliation Bridge",
            build_tax_recon_bridge_figure(snap.rows, currency_id),
            "gold.tax_reconciliation",
        )
        _render_chart_card(
            "Liability → Credits → Net Payable",
            build_tax_recon_liability_figure(snap.rows, currency_id),
            "gold.tax_reconciliation",
        )
        _render_chart_card(
            "Which Tax Sub-Heads Are Complete?",
            build_tax_completeness_figure(snap.rows),
            "gold.tax_reconciliation",
        )
        _render_chart_card(
            "Reconciled Tax Liability: Year-over-Year",
            build_tax_recon_yoy_figure(snap.rows, prior_rows, fy, prior_fy, currency_id),
            "gold.tax_reconciliation",
        )

    cols = [
        TableColumn(name="sub", label="Tax Sub-Head", field="sub", align="left"),
        TableColumn(name="led", label="Ledger Amt", field="led", align="right"),
        TableColumn(name="qnt", label="Quant P&L", field="qnt", align="right"),
        TableColumn(name="diff", label="Source Diff", field="diff", align="right"),
        TableColumn(name="excl", label="Excl. Non-Tax", field="excl", align="right"),
        TableColumn(name="excl_i", label="Excl. Inv", field="excl_i", align="right"),
        TableColumn(name="tot_l", label="Total Liab", field="tot_l", align="right"),
        TableColumn(name="cred", label="Tax Credits", field="cred", align="right"),
        TableColumn(name="net_p", label="Net Payable", field="net_p", align="right"),
        TableColumn(name="comp", label="Est. Complete", field="comp", align="left"),
        TableColumn(name="cnts", label="L / Q / C Ev", field="cnts", align="right"),
        TableColumn(name="chk", label="Check Req", field="chk", align="right"),
    ]
    rows = [
        {
            "sub": r.tax_sub_head,
            "led": format_currency(r.ledger_tax_event_amount, currency_id),
            "qnt": format_currency(r.quant_realized_gain_loss, currency_id),
            "diff": format_currency(r.investment_source_difference_inr, currency_id),
            "excl": format_currency(r.excluded_non_taxable_amount, currency_id),
            "excl_i": format_currency(r.excluded_investment_ledger_amount, currency_id),
            "tot_l": format_currency(r.total_indicative_tax_liability, currency_id),
            "cred": format_currency(r.tax_credit_amount, currency_id),
            "net_p": format_currency(r.indicative_net_tax_payable, currency_id),
            "comp": "Yes" if r.total_tax_estimate_complete else "Partial",
            "cnts": f"{r.ledger_event_count}/{r.quant_event_count}/{r.tax_credit_event_count}",
            "chk": str(r.check_required_count),
        }
        for r in snap.rows
    ]
    bounded_data_table(
        title=f"Ledger vs Quant Tax Reconciliation — FY {fy} ({len(rows)})",
        columns=cols,
        rows=rows,
        pagination=15,
    )


def _load_events_tab(
    panel: ui.tab_panel,
    context: AppContext,
    fy: str,
    currency_id: str,
    tab_gens: dict[str, int],
    *,
    cache: QueryCache | None = None,
) -> None:
    profile = context.profile
    if profile is None or not fy:
        panel.clear()
        with panel:
            empty_state_panel(
                "No tax events",
                f"No tax events or harvesting lots for FY {fy}.",
                icon="receipt_long",
            )
        return

    def _global_val(field: FilterField) -> str | None:
        for spec in context.filters.filters:
            if spec.field == field and spec.value is not None:
                return str(spec.value[0] if isinstance(spec.value, tuple) else spec.value)
        return None

    ev_filter = TaxEventFilter(
        income_head=_global_val(FilterField.INCOME_HEAD),
        tax_status=_global_val(FilterField.TAX_STATUS),
        search=_global_val(FilterField.ISIN),
    )

    tab_gens["events"] += 1
    captured = tab_gens["events"]

    def _fetch_sync() -> tuple[Any, Any]:
        ev_snap = TaxAnalytics.tax_events(
            profile,
            fy,
            ev_filter,
            run_id=context.provenance.run_id if context.provenance else None,
            provenance=context.provenance,
            catalog_snapshot=context.catalog_snapshot,
            cache=cache,
        )
        harv = TaxAnalytics.harvesting_snapshot(
            profile,
            context.period_context,
            isin=_global_val(FilterField.ISIN),
            run_id=context.provenance.run_id if context.provenance else None,
            provenance=context.provenance,
            catalog_snapshot=context.catalog_snapshot,
            cache=cache,
        )
        return ev_snap, harv

    if not _has_running_loop():
        ev_snap, harv = _fetch_sync()
        panel.clear()
        with panel:
            _render_events_and_harvest_body(context, fy, currency_id, ev_snap, harv)
        return

    panel.clear()
    with panel:
        loading_state_card(f"Loading FY {fy} tax events & harvesting...")

    async def _load_async() -> None:
        try:
            ev_snap, harv = await run.io_bound(_fetch_sync)
        except Exception as exc:  # noqa: BLE001
            if captured == tab_gens["events"]:
                panel.clear()
                with panel:
                    error_state_panel("Unable to load tax events & harvesting", str(exc))
            return
        if captured == tab_gens["events"]:
            panel.clear()
            with panel:
                _render_events_and_harvest_body(context, fy, currency_id, ev_snap, harv)

    ui.timer(0.01, _load_async, once=True)


def _render_events_and_harvest_body(
    context: AppContext,
    fy: str,
    currency_id: str,
    ev_snap: Any,
    harv: Any,
) -> None:
    profile = context.profile
    if profile is None or not fy:
        return

    lot_drawer_box = ui.column().classes("w-full")
    lot_gen: dict[str, int] = {"gen": 0}

    def _open_lot(lot_id: str, closing_dt: Any) -> None:
        if not lot_id:
            ui.notify("No Lot ID attached to this row.", type="info")
            return
        lot_gen["gen"] += 1
        captured_lot = lot_gen["gen"]

        def _fetch_lot() -> Any:
            return InvestmentAnalytics.lot_detail(
                profile,
                lot_id,
                closing_dt,
                catalog_snapshot=context.catalog_snapshot,
            )

        if not _has_running_loop():
            detail = _fetch_lot()
            lot_drawer_box.clear()
            with lot_drawer_box:
                open_lot_detail_dialog(detail, lot_id)
            return

        async def _load_lot() -> None:
            try:
                detail = await run.io_bound(_fetch_lot)
            except Exception as exc:  # noqa: BLE001
                if captured_lot == lot_gen["gen"]:
                    ui.notify(f"Unable to load lot detail: {exc}", type="negative")
                return
            if captured_lot == lot_gen["gen"]:
                lot_drawer_box.clear()
                with lot_drawer_box:
                    open_lot_detail_dialog(detail, lot_id)

        asyncio.ensure_future(_load_lot())

    if ev_snap.state == "ready":
        ev_rows = ev_snap.rows
        tot_ev = len(ev_rows)
        ready_ev = sum(1 for r in ev_rows if str(r.tax_status).upper() == "READY")
        chk_ev = sum(1 for r in ev_rows if str(r.tax_status).upper() == "CHECK_REQUIRED")
        tot_ev_tax = sum(float(r.estimated_tax or 0.0) for r in ev_rows)
        harv_lots = list(getattr(harv, "harvest_lots", ()) or ()) if harv.state == "ready" else []
        mat_lots = list(getattr(harv, "maturing_lots", ()) or ()) if harv.state == "ready" else []
        tot_harv_loss = sum(float(lot.unrealized_pl or 0.0) for lot in harv_lots)

        with ui.element("div").classes("studio-kpi-grid w-full mb-4"):
            kpi_card(
                title="Canonical Tax Events",
                value=str(tot_ev),
                subtitle=f"FY {fy} event-level tax ledger.",
                breakups=[
                    ("Ready", str(ready_ev)),
                    ("Check Req", str(chk_ev)),
                ],
                icon="receipt_long",
            )
            kpi_card(
                title="Estimated Tax from Events",
                value=format_currency(tot_ev_tax, currency_id, compact=True),
                subtitle="Sum of event-level tax estimates.",
                icon="calculate",
            )
            kpi_card(
                title="Harvesting Opportunities",
                value=str(len(harv_lots)),
                subtitle=f"Harvestable loss lots; {len(mat_lots)} lots mature to LTCG within 90 days.",
                breakups=[
                    ("Loss", format_currency(tot_harv_loss, currency_id, compact=True)),
                    ("Tax Savings", "Not modelled"),
                ],
                icon="trending_down",
            )

        with ui.element("div").classes("studio-chart-grid w-full mb-4"):
            _render_chart_card(
                "When Tax Events Occurred",
                build_tax_events_timeline_figure(ev_snap.rows, currency_id),
                "silver.fact_tax_events",
            )
            _render_chart_card(
                "How Tax and Credits Accumulated Through the Year",
                build_tax_events_cumulative_figure(ev_snap.rows, currency_id),
                "silver.fact_tax_events",
            )
            _render_chart_card(
                "Largest Tax Sub-Heads by Amount & Tax",
                build_tax_events_subhead_figure(ev_snap.rows, currency_id),
                "silver.fact_tax_events",
            )
            _render_chart_card(
                "Event Readiness by Status & Source",
                build_tax_events_status_source_figure(ev_snap.rows, currency_id),
                "silver.fact_tax_events",
            )
        cols = [
            TableColumn(name="id", label="Event ID", field="id", align="left"),
            TableColumn(name="dt", label="Date", field="dt", align="left"),
            TableColumn(name="src", label="Source", field="src", align="left"),
            TableColumn(name="isin", label="ISIN", field="isin", align="left"),
            TableColumn(name="lot_id", label="Lot ID", field="lot_id", align="left"),
            TableColumn(name="head", label="Head", field="head", align="left"),
            TableColumn(name="sub", label="Sub-Head", field="sub", align="left"),
            TableColumn(name="amt", label="Amount", field="amt", align="right"),
            TableColumn(name="rate", label="Rate", field="rate", align="right"),
            TableColumn(name="tax", label="Est. Tax", field="tax", align="right"),
            TableColumn(name="st", label="Status", field="st", align="left"),
            TableColumn(name="reason", label="Status Reason", field="reason", align="left"),
        ]
        rows = [
            {
                "id": r.tax_event_id,
                "dt": r.event_date.isoformat() if r.event_date else "—",
                "src": r.source_type,
                "isin": r.isin or "—",
                "lot_id": r.lot_id or "",
                "head": r.income_head,
                "sub": r.tax_sub_head,
                "amt": format_currency(r.amount_inr, r.currency_id or currency_id),
                "rate": format_percent(r.applied_rate) if r.applied_rate is not None else "—",
                "tax": format_currency(r.estimated_tax, r.currency_id or currency_id)
                if r.estimated_tax is not None
                else "—",
                "st": r.tax_status,
                "reason": r.tax_status_reason or "—",
            }
            for r in ev_snap.rows
        ]
        quick_chip: dict[str, str] = {"mode": "ALL"}
        with ui.row().classes("w-full items-center gap-2 flex-wrap mb-2"):
            search_in = (
                ui.input(placeholder="Search Event ID, ISIN, Lot ID, Sub-Head, Source, Status...")
                .props("dense outlined dark clearable")
                .classes("w-96")
            )
            chip_sel = (
                ui.select(
                    options={
                        "ALL": "All Events",
                        "READY": "Ready Only",
                        "CHECK_REQUIRED": "Check Required",
                        "LEDGER": "Source: LEDGER",
                        "QUANT": "Source: QUANT",
                        "TAX_CREDIT": "Source: TAX_CREDIT",
                    },
                    value="ALL",
                    label="Quick Filter",
                )
                .props("dense outlined dark")
                .classes("w-48")
            )
        tbl_box = ui.column().classes("w-full")

        def _render_ev_tbl(q: str = "") -> None:
            ql = q.strip().lower()
            mode = quick_chip["mode"]
            filtered: list[dict[str, str]] = []
            for r in rows:
                if mode == "READY" and str(r["st"]).upper() != "READY":
                    continue
                if mode == "CHECK_REQUIRED" and str(r["st"]).upper() != "CHECK_REQUIRED":
                    continue
                if mode in ("LEDGER", "QUANT", "TAX_CREDIT") and str(r["src"]).upper() != mode:
                    continue
                if ql and not (
                    ql in str(r["id"]).lower()
                    or ql in str(r["isin"]).lower()
                    or ql in str(r["lot_id"]).lower()
                    or ql in str(r["sub"]).lower()
                    or ql in str(r["src"]).lower()
                    or ql in str(r["st"]).lower()
                ):
                    continue
                filtered.append(r)
            tbl_box.clear()
            with tbl_box:
                bounded_data_table(
                    title=(
                        f"Canonical Tax Events — FY {fy} ({len(filtered)} · "
                        "click investment rows with Lot ID for 88-col detail)"
                    ),
                    columns=cols,
                    rows=filtered,
                    pagination=15,
                    on_row_click=lambda row: _open_lot(str(row.get("lot_id", "")), harv.as_of_date),
                )

        def _on_chip(e: Any) -> None:
            quick_chip["mode"] = str(e.value or "ALL")
            _render_ev_tbl(str(search_in.value or ""))

        chip_sel.on_value_change(_on_chip)
        search_in.on_value_change(lambda e: _render_ev_tbl(str(e.value or "")))
        _render_ev_tbl("")

    if harv.state == "ready" and harv.harvest_lots:
        with ui.element("div").classes("studio-chart-grid w-full my-4"):
            _render_chart_card(
                "Harvestable Loss vs Indicative Tax Savings",
                build_tax_harvesting_exposure_figure(harv.harvest_lots, currency_id),
                "silver.fact_investment_lot_analytics",
            )
            _render_chart_card(
                "Harvesting Exposure & LTCG Timing",
                build_tax_harvesting_holding_figure(
                    harv.harvest_lots, harv.maturing_lots, currency_id
                ),
                "silver.fact_investment_lot_analytics",
            )
        h_cols = [
            TableColumn(name="lot", label="Lot ID", field="lot", align="left"),
            TableColumn(name="isin", label="ISIN", field="isin", align="left"),
            TableColumn(name="inst", label="Instrument", field="inst", align="left"),
            TableColumn(name="buy_dt", label="Buy Date", field="buy_dt", align="left"),
            TableColumn(name="qty", label="Qty", field="qty", align="right"),
            TableColumn(name="cost", label="Cost Basis", field="cost", align="right"),
            TableColumn(name="val", label="Market Value", field="val", align="right"),
            TableColumn(name="pl", label="Unrealized Loss", field="pl", align="right"),
            TableColumn(name="hold", label="Holding", field="hold", align="left"),
            TableColumn(name="d_ltcg", label="Days LTCG", field="d_ltcg", align="right"),
            TableColumn(name="xirr", label="XIRR", field="xirr", align="right"),
            TableColumn(name="tax", label="Tax If Sold", field="tax", align="right"),
            TableColumn(name="ltcg_tax", label="LTCG Tax", field="ltcg_tax", align="right"),
            TableColumn(name="stcg_tax", label="STCG Tax", field="stcg_tax", align="right"),
            TableColumn(name="rec", label="Recommendation", field="rec", align="left"),
        ]
        h_rows = [
            {
                "lot": r.lot_id,
                "isin": r.isin,
                "inst": r.instrument_name[:28],
                "buy_dt": r.buy_date.isoformat() if r.buy_date else "—",
                "qty": f"{r.quantity:,.2f}",
                "cost": format_currency(r.buy_value, currency_id),
                "val": format_currency(r.close_value, currency_id),
                "pl": format_currency(r.unrealized_pl, currency_id),
                "hold": r.holding_type,
                "d_ltcg": str(r.days_to_ltcg) if r.days_to_ltcg is not None else "—",
                "xirr": format_percent(r.xirr) if r.xirr is not None else "—",
                "tax": format_currency(r.tax_if_sold, currency_id),
                "ltcg_tax": format_currency(r.ltcg_tax_if_sold, currency_id),
                "stcg_tax": format_currency(r.stcg_tax_if_sold, currency_id),
                "rec": r.harvest_recommendation,
            }
            for r in harv.harvest_lots
        ]
        bounded_data_table(
            title=f"Indicative Harvestable Loss Lots ({len(h_rows)} · click any row for 88-col lot detail)",
            columns=h_cols,
            rows=h_rows,
            pagination=10,
            on_row_click=lambda row: _open_lot(str(row.get("lot", "")), harv.as_of_date),
        )


def _render_multi_fy_comparison_table(
    all_fy_rows: tuple[dict[str, Any], ...],
    active_fy: str,
    currency_id: str,
) -> None:
    if not all_fy_rows:
        return
    cols = [
        TableColumn(name="fy", label="FY", field="fy", align="left"),
        TableColumn(name="inc", label="Ledger Income", field="inc", align="right"),
        TableColumn(name="inv_gl", label="Inv. Gain/Loss", field="inv_gl", align="right"),
        TableColumn(name="led_tax", label="Est. Ledger Tax", field="led_tax", align="right"),
        TableColumn(name="inv_tax", label="Est. Inv Tax", field="inv_tax", align="right"),
        TableColumn(name="tot_liab", label="Total Liability", field="tot_liab", align="right"),
        TableColumn(name="cred", label="Tax Credits (TDS)", field="cred", align="right"),
        TableColumn(name="net_pay", label="Net Payable", field="net_pay", align="right"),
        TableColumn(name="eff", label="Eff. Rate", field="eff", align="right"),
        TableColumn(name="gross_inv", label="Gross Inv Tax", field="gross_inv", align="right"),
        TableColumn(name="ann_adj", label="Annual Adj", field="ann_adj", align="right"),
        TableColumn(name="ready", label="Ready / Ev", field="ready", align="right"),
    ]
    rows: list[dict[str, str]] = []
    for r in reversed(all_fy_rows):
        fy_s = str(r.get("FY") or "")
        inc = float(r.get("Total_Ledger_Income") or 0.0)
        inv_gl = float(r.get("Total_Investment_Gain_Loss") or 0.0)
        raw_led = r.get("Total_Estimated_Ledger_Tax")
        led_t = float(raw_led) if raw_led is not None else None
        raw_gross_inv = r.get("Gross_Estimated_Investment_Tax")
        gross_inv = float(raw_gross_inv) if raw_gross_inv is not None else None
        raw_adj = r.get("Annual_Exemption_Adjustment")
        ann_adj = float(raw_adj) if raw_adj is not None else None
        raw_inv = r.get("Total_Estimated_Investment_Tax")
        inv_t = float(raw_inv) if raw_inv is not None else None
        raw_tot_l = r.get("Total_Indicative_Tax_Liability")
        tot_l = float(raw_tot_l) if raw_tot_l is not None else None
        cred = float(r.get("Total_Tax_Credits") or 0.0)
        raw_net_p = r.get("Indicative_Net_Tax_Payable")
        net_p = float(raw_net_p) if raw_net_p is not None else None
        base = max(0.0, inc + inv_gl)
        eff = (tot_l / base) if (tot_l is not None and base > 0) else None
        rdy = int(r.get("Ready_Count") or 0)
        tot_ev = int(r.get("Total_Event_Count") or 0)
        rows.append(
            {
                "fy": f"FY {fy_s} ★" if fy_s == active_fy else f"FY {fy_s}",
                "inc": format_currency(inc, currency_id),
                "inv_gl": format_currency(inv_gl, currency_id),
                "led_tax": format_currency(led_t, currency_id) if led_t is not None else "—",
                "inv_tax": format_currency(inv_t, currency_id) if inv_t is not None else "—",
                "tot_liab": format_currency(tot_l, currency_id) if tot_l is not None else "—",
                "cred": format_currency(cred, currency_id),
                "net_pay": format_currency(net_p, currency_id) if net_p is not None else "—",
                "eff": format_percent(eff) if eff is not None else "—",
                "gross_inv": (
                    format_currency(gross_inv, currency_id) if gross_inv is not None else "—"
                ),
                "ann_adj": format_currency(ann_adj, currency_id) if ann_adj is not None else "—",
                "ready": f"{rdy}/{tot_ev}",
            }
        )
    with ui.column().classes("w-full mb-4"):
        bounded_data_table(
            title=f"Multi-FY Tax & Income Comparison ({len(rows)} FYs)",
            columns=cols,
            rows=rows,
            pagination=10,
        )


def _render_fy_params_card(
    params: TaxFYParameters | None,
    fy: str,
    currency_id: str,
) -> None:
    with ui.card().classes("studio-card w-full p-4 rounded-lg"):
        ui.label(f"REFERENCE TAX & MACRO PARAMETERS — FY {fy}").classes(
            "text-caption font-semibold tracking-wider mb-3"
        ).style("color: var(--studio-text-muted);")
        if params is None:
            ui.label(
                f"Reference parameters unavailable for FY {fy} in silver.ref_financial_year_parameters."
            ).classes("text-caption").style("color: #FBBF24;")
            return
        tiles = [
            (
                "Equity Listed LTCG",
                format_percent(params.equity_listed_ltcg)
                if params.equity_listed_ltcg is not None
                else "—",
            ),
            (
                "Equity Listed STCG",
                format_percent(params.equity_listed_stcg)
                if params.equity_listed_stcg is not None
                else "—",
            ),
            (
                "Equity LTCG Exemption",
                format_currency(float(params.equity_ltcg_exemption), currency_id)
                if params.equity_ltcg_exemption is not None
                else "—",
            ),
            (
                "Ordinary Income Rate",
                format_percent(params.estimated_ordinary_income_tax_rate)
                if params.estimated_ordinary_income_tax_rate is not None
                else "—",
            ),
            (
                "Gold LTCG / STCG",
                f"{format_percent(params.gold_ltcg) if params.gold_ltcg is not None else '—'} / "
                f"{format_percent(params.gold_stcg) if params.gold_stcg is not None else '—'}",
            ),
            (
                "Debt MF Post-Cutoff LTCG / STCG",
                f"{format_percent(params.debt_mf_post_cutoff_ltcg) if params.debt_mf_post_cutoff_ltcg is not None else '—'} / "
                f"{format_percent(params.debt_mf_post_cutoff_stcg) if params.debt_mf_post_cutoff_stcg is not None else '—'}",
            ),
            (
                "Equity Unlisted LTCG / STCG",
                f"{format_percent(params.equity_unlisted_ltcg) if params.equity_unlisted_ltcg is not None else '—'} / "
                f"{format_percent(params.equity_unlisted_stcg) if params.equity_unlisted_stcg is not None else '—'}",
            ),
            (
                "Inflation / Risk-Free Rate",
                f"{format_percent(params.inflation_rate) if params.inflation_rate is not None else '—'} / "
                f"{format_percent(params.risk_free_rate) if params.risk_free_rate is not None else '—'}",
            ),
        ]
        with ui.grid(columns=4).classes("w-full gap-3"):
            for lbl, val in tiles:
                _param_tile(lbl, val)


def _param_tile(label: str, value: str) -> None:
    with ui.column().classes("gap-0 p-2 rounded").style("background: rgba(15, 23, 42, 0.55);"):
        ui.label(label).classes("text-caption").style("color: var(--studio-text-muted);")
        ui.label(value).classes("text-body2 font-semibold").style(
            "color: var(--studio-text-primary);"
        )


def _build_tax_breakdown_summary(
    tot_amt: float,
    tot_tax: float,
    eff_rate: float | None,
    tot_miss: int,
    currency_id: str,
) -> str | None:
    """Build a concise, measurable takeaway for the active tax slice."""
    if tot_amt <= 0 and tot_tax == 0:
        return None
    parts: list[str] = [
        f"Estimated tax {format_currency(tot_tax, currency_id, compact=True)} "
        f"on {format_currency(tot_amt, currency_id, compact=True)} base"
    ]
    if eff_rate is not None:
        parts.append(f"effective rate {format_percent(eff_rate, decimals=1)}")
    if tot_miss > 0:
        parts.append(f"{tot_miss} estimate{'s' if tot_miss != 1 else ''} missing")
    return " · ".join(parts)


def _render_kpi_grid(kpis: tuple[OverviewKPI, ...], currency_id: str) -> None:
    with ui.element("div").classes("studio-kpi-grid w-full mb-4"):
        for kpi in kpis:
            breakups = [
                (
                    b.label,
                    format_metric_value(b.value, b.format, currency_id=currency_id, compact=True),
                )
                for b in kpi.breakups
                if b.value is not None
            ]
            delta_str: str | None = None
            delta_tone = BadgeTone.NEUTRAL
            if kpi.delta_value is not None:
                pct_val = kpi.delta_value * 100.0
                sign = "+" if pct_val >= 0 else ""
                lbl = f" {kpi.delta_label}" if kpi.delta_label else ""
                delta_str = f"{sign}{pct_val:.1f}%{lbl}"
                is_good = (pct_val >= 0) if kpi.delta_positive_is_good else (pct_val <= 0)
                delta_tone = BadgeTone.SUCCESS if is_good else BadgeTone.WARNING
            kpi_card(
                title=kpi.label,
                value=format_metric_value(
                    kpi.value,
                    kpi.format,
                    currency_id=currency_id,
                    compact=True,
                    unit_suffix=kpi.unit_suffix,
                ),
                subtitle=kpi.subtitle,
                delta=delta_str,
                delta_tone=delta_tone,
                breakups=breakups,
                icon="receipt_long",
            )


def _render_chart_card(title: str, figure: dict[str, Any] | None, source: str) -> None:
    chart_panel(
        title=title,
        subtitle=f"Computed from {source} for the selected FY",
        figure=figure,
        source_caption=f"Source: {source}",
        explanation=f"{title} derived from canonical PFETL tax marts ({source}).",
        empty_message="No tax events or observations available for this view.",
    )
