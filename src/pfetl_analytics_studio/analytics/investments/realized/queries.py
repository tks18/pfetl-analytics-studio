"""Read-only Gold & Silver SQL queries for realized events and lot reconciliation."""

from __future__ import annotations

from typing import Any

from pfetl_analytics_studio.analytics.investments.models import (
    RealizedEventFilter,
    RealizedEventRow,
    ReconciliationEventRow,
    ReconciliationGroupRow,
)
from pfetl_analytics_studio.analytics.shared import (
    OverviewBreakupItem,
    OverviewKPI,
    as_date,
    as_float,
    table_exists,
)
from pfetl_analytics_studio.data import DuckDBQueryPort
from pfetl_analytics_studio.semantic import MetricFormat


def query_realized_events(
    duck_reader: DuckDBQueryPort,
    filter_spec: RealizedEventFilter,
) -> tuple[tuple[RealizedEventRow, ...], tuple[str, ...]]:
    """Query `silver.fact_investment_realized_events` with optional FY/type/search filters."""
    if not table_exists(duck_reader, "silver", "fact_investment_realized_events"):
        return (), ()
    fy_rows = duck_reader.fetch_all(
        'SELECT DISTINCT "FY" AS fy FROM silver.fact_investment_realized_events WHERE "FY" IS NOT NULL ORDER BY "FY" DESC;'
    )
    available_fys = tuple(str(r["fy"]) for r in fy_rows if r.get("fy"))

    has_im = table_exists(duck_reader, "silver", "dim_instrument_master")
    from_sql = "FROM silver.fact_investment_realized_events r " + (
        'LEFT JOIN silver.dim_instrument_master im ON r."ISIN" = im."ISIN" ' if has_im else ""
    )
    inst_expr = 'COALESCE(im."INSTRUMENT_NAME", r."ISIN")' if has_im else 'r."ISIN"'

    clauses: list[str] = ["1 = 1"]
    params: list[Any] = []
    if filter_spec.fy:
        clauses.append('r."FY" = ?')
        params.append(filter_spec.fy)
    if filter_spec.holding_type:
        clauses.append('r."Holding_Type" = ?')
        params.append(filter_spec.holding_type)
    if filter_spec.isin:
        clauses.append('r."ISIN" = ?')
        params.append(filter_spec.isin.strip())
    if filter_spec.gain_state == "gain":
        clauses.append('COALESCE(r."Realized_Gain_Loss", 0.0) > 0')
    elif filter_spec.gain_state == "loss":
        clauses.append('COALESCE(r."Realized_Gain_Loss", 0.0) < 0')
    if filter_spec.search and filter_spec.search.strip():
        pat = f"%{filter_spec.search.strip().lower()}%"
        clauses.append(
            '(LOWER(r."Realized_Event_ID") LIKE ? OR LOWER(r."Sale_ID") LIKE ? '
            'OR LOWER(r."Lot_ID") LIKE ? OR LOWER(r."ISIN") LIKE ? '
            f"OR LOWER({inst_expr}) LIKE ?)"
        )
        params.extend([pat, pat, pat, pat, pat])

    rows = duck_reader.fetch_all(
        f"""
        SELECT
            r.*,
            {inst_expr} AS inst_name
        {from_sql}
        WHERE {" AND ".join(clauses)}
        ORDER BY r."Disposal_Date" DESC, r."Realized_Event_ID" ASC;
        """,
        params,
    )
    result: list[RealizedEventRow] = []
    for r in rows:
        result.append(
            RealizedEventRow(
                realized_event_id=str(r.get("Realized_Event_ID") or ""),
                sale_id=str(r.get("Sale_ID") or ""),
                lot_id=str(r.get("Lot_ID") or ""),
                purchase_id=str(r.get("Purchase_ID") or ""),
                isin=str(r.get("ISIN") or ""),
                instrument_name=str(r.get("inst_name") or ""),
                currency_id=str(r.get("Currency_ID") or "INR_INR"),
                acquisition_date=as_date(r.get("Acquisition_Date")),
                disposal_date=as_date(r.get("Disposal_Date")),
                fy=str(r.get("FY") or ""),
                quantity_disposed=as_float(r.get("Quantity_Disposed")) or 0.0,
                acquisition_price=as_float(r.get("Acquisition_Price")) or 0.0,
                disposed_cost_basis=as_float(r.get("Disposed_Cost_Basis")) or 0.0,
                sale_price=as_float(r.get("Sale_Price")) or 0.0,
                sale_proceeds=as_float(r.get("Sale_Proceeds")) or 0.0,
                realized_gain_loss=as_float(r.get("Realized_Gain_Loss")) or 0.0,
                holding_type=str(r.get("Holding_Type") or "STCG"),
                tax_type=str(r.get("Tax_Type") or ""),
                tax_subtype=str(r.get("Tax_Subtype") or ""),
                asset_pnl=as_float(r.get("Asset_PnL")),
                forex_pnl=as_float(r.get("Forex_PnL")),
                applied_rate=as_float(r.get("Applied_Rate")),
                estimated_tax=as_float(r.get("Estimated_Tax")) or 0.0,
            )
        )
    return tuple(result), available_fys


def query_reconciliation_events(
    duck_reader: DuckDBQueryPort,
    search: str | None = None,
) -> tuple[tuple[ReconciliationGroupRow, ...], tuple[ReconciliationEventRow, ...]]:
    """Query `silver.fact_investment_reconciliation_events` at event and group levels."""
    if not table_exists(duck_reader, "silver", "fact_investment_reconciliation_events"):
        return (), ()
    has_im = table_exists(duck_reader, "silver", "dim_instrument_master")
    from_sql = "FROM silver.fact_investment_reconciliation_events rec " + (
        'LEFT JOIN silver.dim_instrument_master im ON rec."ISIN" = im."ISIN" ' if has_im else ""
    )
    inst_expr = 'COALESCE(im."INSTRUMENT_NAME", rec."ISIN")' if has_im else 'rec."ISIN"'

    where_sql = "1 = 1"
    params: list[Any] = []
    if search and search.strip():
        pat = f"%{search.strip().lower()}%"
        where_sql = (
            '(LOWER(rec."Reconciliation_Group_ID") LIKE ? OR LOWER(rec."ISIN") LIKE ? '
            "OR LOWER(COALESCE(rec.\"Reason\", '')) LIKE ? "
            f"OR LOWER({inst_expr}) LIKE ?)"
        )
        params.extend([pat, pat, pat, pat])

    rows = duck_reader.fetch_all(
        f"""
        SELECT rec.*, {inst_expr} AS inst_name
        {from_sql}
        WHERE {where_sql}
        ORDER BY rec."Reconciliation_Date" DESC, rec."Reconciliation_Group_ID" ASC;
        """,
        params,
    )
    events: list[ReconciliationEventRow] = []
    grouped: dict[str, list[ReconciliationEventRow]] = {}
    for r in rows:
        ev = ReconciliationEventRow(
            reconciliation_group_id=str(r.get("Reconciliation_Group_ID") or ""),
            reconciliation_event_id=str(r.get("Reconciliation_Event_ID") or ""),
            run_id=str(r.get("Run_ID") or ""),
            isin=str(r.get("ISIN") or ""),
            instrument_name=str(r.get("inst_name") or ""),
            reconciliation_date=as_date(r.get("Reconciliation_Date")),
            lot_id=str(r.get("Lot_ID") or ""),
            purchase_id=str(r.get("Purchase_ID") or ""),
            adjustment_type=str(r.get("Adjustment_Type") or ""),
            reason=str(r.get("Reason") or ""),
            broker_quantity=as_float(r.get("Broker_Quantity")) or 0.0,
            reconstructed_quantity=as_float(r.get("Reconstructed_Quantity")) or 0.0,
            quantity_adjustment=as_float(r.get("Quantity_Adjustment")) or 0.0,
            broker_cost_basis=as_float(r.get("Broker_Cost_Basis")) or 0.0,
            reconstructed_cost_basis=as_float(r.get("Reconstructed_Cost_Basis")) or 0.0,
            cost_basis_adjustment=as_float(r.get("Cost_Basis_Adjustment")) or 0.0,
            original_unit_cost=as_float(r.get("Original_Unit_Cost")),
            adjusted_unit_cost=as_float(r.get("Adjusted_Unit_Cost")),
        )
        events.append(ev)
        grouped.setdefault(ev.reconciliation_group_id, []).append(ev)

    groups: list[ReconciliationGroupRow] = []
    for gid, items in grouped.items():
        first = items[0]
        groups.append(
            ReconciliationGroupRow(
                reconciliation_group_id=gid,
                isin=first.isin,
                instrument_name=first.instrument_name,
                adjustment_type=first.adjustment_type,
                reason=first.reason,
                event_count=len(items),
                broker_quantity=sum(i.broker_quantity for i in items),
                reconstructed_quantity=sum(i.reconstructed_quantity for i in items),
                quantity_adjustment=sum(i.quantity_adjustment for i in items),
                broker_cost_basis=sum(i.broker_cost_basis for i in items),
                reconstructed_cost_basis=sum(i.reconstructed_cost_basis for i in items),
                cost_basis_adjustment=sum(i.cost_basis_adjustment for i in items),
            )
        )
    return tuple(groups), tuple(events)


def build_realized_recon_kpis(
    realized_rows: tuple[RealizedEventRow, ...],
    recon_groups: tuple[ReconciliationGroupRow, ...],
    recon_events: tuple[ReconciliationEventRow, ...],
) -> tuple[OverviewKPI, ...]:
    """Build 9 KPIs for the Realized & Reconciliation sub-tab."""
    proceeds = sum(r.sale_proceeds for r in realized_rows)
    cost = sum(r.disposed_cost_basis for r in realized_rows)
    net_gl = sum(r.realized_gain_loss for r in realized_rows)
    ltcg_gl = sum(r.realized_gain_loss for r in realized_rows if r.holding_type == "LTCG")
    stcg_gl = sum(r.realized_gain_loss for r in realized_rows if r.holding_type == "STCG")
    est_tax = sum(r.estimated_tax for r in realized_rows)
    sale_count = len({r.sale_id for r in realized_rows if r.sale_id})
    net_cost_adj = sum(g.cost_basis_adjustment for g in recon_groups)
    net_qty_adj = sum(g.quantity_adjustment for g in recon_groups)

    return (
        OverviewKPI(
            kpi_id="real_proceeds",
            label="Realized Sale Proceeds",
            value=proceeds,
            format=MetricFormat.CURRENCY,
            subtitle="Gross disposal proceeds across realized events",
            source_table="silver.fact_investment_realized_events",
            drill_route="/investments",
            available=True,
        ),
        OverviewKPI(
            kpi_id="real_cost_basis",
            label="Disposed Cost Basis",
            value=cost,
            format=MetricFormat.CURRENCY,
            subtitle="FIFO acquisition cost of disposed units",
            source_table="silver.fact_investment_realized_events",
            drill_route="/investments",
            available=True,
        ),
        OverviewKPI(
            kpi_id="real_net_pnl",
            label="Net Realized Gain/Loss",
            value=net_gl,
            format=MetricFormat.CURRENCY,
            subtitle="Canonical realized P&L before tax",
            source_table="silver.fact_investment_realized_events",
            drill_route="/investments",
            available=True,
            breakups=(
                OverviewBreakupItem(
                    label="Asset P&L",
                    value=sum(r.asset_pnl for r in realized_rows if r.asset_pnl is not None),
                ),
                OverviewBreakupItem(
                    label="Forex P&L",
                    value=sum(r.forex_pnl for r in realized_rows if r.forex_pnl is not None),
                ),
            ),
        ),
        OverviewKPI(
            kpi_id="real_ltcg",
            label="LTCG Realized P&L",
            value=ltcg_gl,
            format=MetricFormat.CURRENCY,
            subtitle="Long-term realized capital gains/losses",
            source_table="silver.fact_investment_realized_events",
            drill_route="/investments",
            available=True,
        ),
        OverviewKPI(
            kpi_id="real_stcg",
            label="STCG Realized P&L",
            value=stcg_gl,
            format=MetricFormat.CURRENCY,
            subtitle="Short-term realized capital gains/losses",
            source_table="silver.fact_investment_realized_events",
            drill_route="/investments",
            available=True,
        ),
        OverviewKPI(
            kpi_id="real_est_tax",
            label="Estimated Realized Tax",
            value=est_tax,
            format=MetricFormat.CURRENCY,
            subtitle="Core estimated tax across realized disposals",
            source_table="silver.fact_investment_realized_events",
            drill_route="/investments",
            available=True,
        ),
        OverviewKPI(
            kpi_id="real_events_count",
            label="Realized Events / Sales",
            value=float(len(realized_rows)),
            format=MetricFormat.INTEGER,
            subtitle="FIFO disposal events linked to sales",
            source_table="silver.fact_investment_realized_events",
            drill_route="/investments",
            available=True,
            breakups=(
                OverviewBreakupItem(
                    label="Unique Sales", value=float(sale_count), format=MetricFormat.INTEGER
                ),
            ),
        ),
        OverviewKPI(
            kpi_id="recon_groups",
            label="Reconciliation Groups",
            value=float(len(recon_groups)),
            format=MetricFormat.INTEGER,
            subtitle="Audit groups across broker/reconstructed diffs",
            source_table="silver.fact_investment_reconciliation_events",
            drill_route="/investments",
            available=True,
            breakups=(
                OverviewBreakupItem(
                    label="Events", value=float(len(recon_events)), format=MetricFormat.INTEGER
                ),
            ),
        ),
        OverviewKPI(
            kpi_id="recon_cost_adj",
            label="Net Cost Basis Adj.",
            value=net_cost_adj,
            format=MetricFormat.CURRENCY,
            subtitle="Audit evidence cost basis adjustment total",
            source_table="silver.fact_investment_reconciliation_events",
            drill_route="/investments",
            available=True,
            breakups=(
                OverviewBreakupItem(label="Qty Adj", value=net_qty_adj, format=MetricFormat.NUMBER),
            ),
        ),
    )
