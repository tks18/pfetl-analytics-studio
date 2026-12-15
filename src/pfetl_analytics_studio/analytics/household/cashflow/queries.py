"""Read-only Gold SQL queries for household cashflow activity and transfers."""

from __future__ import annotations

from datetime import date

from pfetl_analytics_studio.analytics.household.budget.queries import (
    as_bool,
    pick_col,
)
from pfetl_analytics_studio.analytics.household.models import (
    CashflowActivityPoint,
    TransferTransactionPage,
    TransferTransactionRow,
)
from pfetl_analytics_studio.analytics.shared import (
    OverviewBreakupItem,
    OverviewKPI,
    as_date,
    as_float,
    table_exists,
    table_has_column,
)
from pfetl_analytics_studio.data import DuckDBQueryPort
from pfetl_analytics_studio.semantic import MetricFormat


def _classify_activity_bucket(
    transfer_type: str,
    src_activity: str,
    dst_activity: str,
) -> str:
    """Map Silver transfer type / asset activity metadata to canonical drill buckets."""
    combined = f"{src_activity} {dst_activity} {transfer_type}".lower()
    if "investing" in combined or any(
        tok in combined for tok in ("sip", "equity", "mf", "stock", "broker")
    ):
        return "Investing"
    if "financing" in combined or any(
        tok in combined for tok in ("loan", "emi", "debt", "mortgage", "credit")
    ):
        return "Financing"
    return "Internal Transfers"


def query_cashflow_activity_series(
    duck_reader: DuckDBQueryPort,
    start_date: date,
    end_date: date,
) -> tuple[CashflowActivityPoint, ...]:
    """Query `gold.cashflow_activity_summary` monthly statement over `[start_date, end_date]`."""
    if not table_exists(duck_reader, "gold", "cashflow_activity_summary"):
        return ()

    schema, table = "gold", "cashflow_activity_summary"
    ym_expr = pick_col(
        duck_reader,
        schema,
        table,
        ("YEAR_MONTH",),
        "ym",
        fallback="strftime(\"MONTH_END_DATE\", '%Y-%m')",
    )

    rows = duck_reader.fetch_all(
        f"""
        SELECT
            "MONTH_END_DATE" AS m_end,
            {ym_expr},
            {pick_col(duck_reader, schema, table, ("Opening_Cash_Balance",), "op_cash")},
            {pick_col(duck_reader, schema, table, ("Closing_Cash_Balance",), "cl_cash")},
            {pick_col(duck_reader, schema, table, ("Cash_Inflow_Operating", "Operating_Inflows"), "op_in")},
            {pick_col(duck_reader, schema, table, ("Cash_Outflow_Operating", "Operating_Outflows"), "op_out")},
            {pick_col(duck_reader, schema, table, ("Net_Cashflow_Operating", "Net_Operating_Cashflow", "Operating_Cashflow"), "net_op")},
            {pick_col(duck_reader, schema, table, ("Cash_Inflow_Investing", "Investing_Inflows"), "inv_in")},
            {pick_col(duck_reader, schema, table, ("Cash_Outflow_Investing", "Investing_Outflows"), "inv_out")},
            {pick_col(duck_reader, schema, table, ("Net_Cashflow_Investing", "Net_Investing_Cashflow", "Investing_Cashflow"), "net_inv")},
            {pick_col(duck_reader, schema, table, ("Cash_Inflow_Financing", "Financing_Inflows"), "fin_in")},
            {pick_col(duck_reader, schema, table, ("Cash_Outflow_Financing", "Financing_Outflows"), "fin_out")},
            {pick_col(duck_reader, schema, table, ("Net_Cashflow_Financing", "Net_Financing_Cashflow", "Financing_Cashflow"), "net_fin")},
            {pick_col(duck_reader, schema, table, ("Internal_Transfer_Inflow", "Internal_Transfer_Inflows"), "tr_in")},
            {pick_col(duck_reader, schema, table, ("Internal_Transfer_Outflow", "Internal_Transfer_Outflows"), "tr_out")},
            {pick_col(duck_reader, schema, table, ("Net_Internal_Transfers", "Internal_Transfers"), "net_tr")},
            {pick_col(duck_reader, schema, table, ("Total_Cash_Inflow",), "tot_in")},
            {pick_col(duck_reader, schema, table, ("Total_Cash_Outflow",), "tot_out")},
            {pick_col(duck_reader, schema, table, ("Non_Cash_Adjustments", "Non_Cash_PnL", "Total_Non_Cash_Expenses"), "non_cash")},
            {pick_col(duck_reader, schema, table, ("Calculated_Net_Cashflow",), "calc_net")},
            {pick_col(duck_reader, schema, table, ("Actual_Cash_Change", "Net_Cash_Movement"), "act_chg")},
            {pick_col(duck_reader, schema, table, ("Unreconciled_Difference",), "unrec")},
            {pick_col(duck_reader, schema, table, ("Is_Reconciled",), "is_rec")}
        FROM gold.cashflow_activity_summary
        WHERE "MONTH_END_DATE" >= ? AND "MONTH_START_DATE" <= ?
        ORDER BY "MONTH_END_DATE" ASC;
        """,
        (start_date, end_date),
    )

    points: list[CashflowActivityPoint] = []
    for row in rows:
        dt = as_date(row.get("m_end"))
        if dt is None:
            continue
        opening = as_float(row.get("op_cash")) or 0.0
        closing = as_float(row.get("cl_cash")) or 0.0
        net_op = as_float(row.get("net_op")) or 0.0
        net_inv = as_float(row.get("net_inv")) or 0.0
        net_fin = as_float(row.get("net_fin")) or 0.0
        net_tr = as_float(row.get("net_tr")) or 0.0
        calc_net = (
            as_float(row.get("calc_net"))
            if row.get("calc_net") is not None
            else (net_op + net_inv + net_fin + net_tr)
        )
        assert calc_net is not None
        act_chg = (
            as_float(row.get("act_chg")) if row.get("act_chg") is not None else (closing - opening)
        )
        assert act_chg is not None
        unrec = as_float(row.get("unrec")) if row.get("unrec") is not None else (act_chg - calc_net)
        assert unrec is not None
        rec_flag = as_bool(row.get("is_rec"))
        is_reconciled = rec_flag if rec_flag is not None else abs(unrec) < 0.01

        points.append(
            CashflowActivityPoint(
                month_end=dt,
                year_month=str(row.get("ym") or dt.strftime("%Y-%m")),
                opening_cash=opening,
                closing_cash=closing,
                operating_inflows=as_float(row.get("op_in")),
                operating_outflows=as_float(row.get("op_out")),
                net_operating=net_op,
                investing_inflows=as_float(row.get("inv_in")),
                investing_outflows=as_float(row.get("inv_out")),
                net_investing=net_inv,
                financing_inflows=as_float(row.get("fin_in")),
                financing_outflows=as_float(row.get("fin_out")),
                net_financing=net_fin,
                transfer_inflows=as_float(row.get("tr_in")),
                transfer_outflows=as_float(row.get("tr_out")),
                net_transfers=net_tr,
                total_cash_inflow=as_float(row.get("tot_in")),
                total_cash_outflow=as_float(row.get("tot_out")),
                non_cash_adjustments=as_float(row.get("non_cash")),
                calculated_net_cashflow=calc_net,
                actual_cash_change=act_chg,
                unreconciled_difference=unrec,
                is_reconciled=is_reconciled,
            )
        )
    return tuple(points)


def query_transfer_transactions(
    duck_reader: DuckDBQueryPort,
    start_date: date,
    end_date: date,
    *,
    activity_filter: str | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 50,
) -> TransferTransactionPage:
    """Query bounded Silver transfer transactions for cashflow activity drill."""
    if not table_exists(duck_reader, "silver", "fact_transfer_transactions"):
        return TransferTransactionPage(page=page, page_size=page_size)

    schema, table = "silver", "fact_transfer_transactions"
    has_adj = table_has_column(duck_reader, schema, table, "ADJUSTED_DATE_FOR_ANALYSIS")
    date_expr = 'COALESCE(f."ADJUSTED_DATE_FOR_ANALYSIS", f."DATE")' if has_adj else 'f."DATE"'
    adj_select = 'f."ADJUSTED_DATE_FOR_ANALYSIS" AS adj_date' if has_adj else "NULL AS adj_date"

    has_asset_sub = table_exists(duck_reader, "silver", "dim_asset_subcategory")
    name_col = (
        "ASSET_NAME"
        if has_asset_sub
        and table_has_column(duck_reader, "silver", "dim_asset_subcategory", "ASSET_NAME")
        else (
            "NAME"
            if has_asset_sub
            and table_has_column(duck_reader, "silver", "dim_asset_subcategory", "NAME")
            else None
        )
    )
    has_sub_act = has_asset_sub and table_has_column(
        duck_reader, "silver", "dim_asset_subcategory", "cashflow_activity_type"
    )
    has_asset_cat = (
        has_asset_sub
        and table_has_column(duck_reader, "silver", "dim_asset_subcategory", "CATEGORY_ID")
        and table_exists(duck_reader, "silver", "dim_asset_category")
        and table_has_column(duck_reader, "silver", "dim_asset_category", "cashflow_activity_type")
    )

    src_join = (
        'LEFT JOIN silver.dim_asset_subcategory sa ON f."ASSET_ID" = sa."UID"'
        if name_col is not None or has_sub_act or has_asset_cat
        else ""
    )
    dst_join = (
        'LEFT JOIN silver.dim_asset_subcategory da ON f."TO_ASSET_ID" = da."UID"'
        if (name_col is not None or has_sub_act)
        and table_has_column(duck_reader, schema, table, "TO_ASSET_ID")
        else ""
    )
    cat_join = (
        'LEFT JOIN silver.dim_asset_category ac ON sa."CATEGORY_ID" = ac."UID"'
        if has_asset_cat
        else ""
    )
    src_name_expr = f'COALESCE(sa."{name_col}", f."ASSET_ID")' if name_col else 'f."ASSET_ID"'
    dst_name_expr = (
        f'COALESCE(da."{name_col}", f."TO_ASSET_ID")'
        if dst_join and name_col
        else (
            'f."TO_ASSET_ID"'
            if table_has_column(duck_reader, schema, table, "TO_ASSET_ID")
            else "NULL"
        )
    )
    src_act_expr = (
        "COALESCE(sa.\"cashflow_activity_type\", '')"
        if has_sub_act
        else ("COALESCE(ac.\"cashflow_activity_type\", '')" if cat_join else "''")
    )
    dst_act_expr = (
        "COALESCE(da.\"cashflow_activity_type\", '')" if dst_join and has_sub_act else "''"
    )

    rows = duck_reader.fetch_all(
        f"""
        SELECT
            f."UID" AS uid,
            f."DATE" AS tx_date,
            {adj_select},
            {pick_col(duck_reader, schema, table, ("ASSET_ID",), "asset_id", table_alias="f")},
            {src_name_expr} AS asset_name,
            {pick_col(duck_reader, schema, table, ("TO_ASSET_ID",), "to_asset_id", table_alias="f")},
            {dst_name_expr} AS to_asset_name,
            {pick_col(duck_reader, schema, table, ("TRANSFER_TYPE",), "transfer_type", table_alias="f", fallback="''")},
            {pick_col(duck_reader, schema, table, ("TRANSACTION_TYPE",), "tx_type", table_alias="f", fallback="''")},
            {src_act_expr} AS src_activity,
            {dst_act_expr} AS dst_activity,
            {pick_col(duck_reader, schema, table, ("BASE_AMOUNT",), "amount", table_alias="f", fallback="0.0")},
            {pick_col(duck_reader, schema, table, ("CURRENCY_ID",), "currency_id", table_alias="f", fallback="'INR_INR'")},
            {pick_col(duck_reader, schema, table, ("PAID",), "paid", table_alias="f", fallback="''")},
            {pick_col(duck_reader, schema, table, ("DESCRIPTION",), "description", table_alias="f", fallback="''")}
        FROM silver.fact_transfer_transactions f
        {src_join}
        {dst_join}
        {cat_join}
        WHERE {date_expr} BETWEEN ? AND ?
        ORDER BY {date_expr} DESC, f."UID" DESC;
        """,
        (start_date, end_date),
    )

    normalized_filter = (activity_filter or "").strip().lower()
    search_term = (search or "").strip().lower()

    filtered: list[TransferTransactionRow] = []
    for row in rows:
        tx_dt = as_date(row.get("tx_date")) or as_date(row.get("adj_date"))
        if tx_dt is None:
            continue
        t_type = str(row.get("transfer_type") or "")
        bucket = _classify_activity_bucket(
            t_type,
            str(row.get("src_activity") or ""),
            str(row.get("dst_activity") or ""),
        )
        if normalized_filter and normalized_filter != "all":
            if normalized_filter not in bucket.lower() and normalized_filter not in t_type.lower():
                continue

        asset_name = str(row.get("asset_name") or row.get("asset_id") or "")
        to_asset_name = str(row.get("to_asset_name") or row.get("to_asset_id") or "")
        desc = str(row.get("description") or "")
        paid = str(row.get("paid") or "")
        if search_term:
            haystack = f"{asset_name} {to_asset_name} {t_type} {bucket} {paid} {desc}".lower()
            if search_term not in haystack:
                continue

        raw_amt = as_float(row.get("amount")) or 0.0
        t_lower = t_type.strip().lower()
        signed_amt = (
            -abs(raw_amt) if t_lower == "out" else (abs(raw_amt) if t_lower == "in" else raw_amt)
        )

        filtered.append(
            TransferTransactionRow(
                uid=str(row.get("uid") or ""),
                tx_date=tx_dt,
                adjusted_date=as_date(row.get("adj_date")),
                asset_id=str(row.get("asset_id") or ""),
                asset_name=asset_name,
                to_asset_id=str(row["to_asset_id"]) if row.get("to_asset_id") else None,
                to_asset_name=to_asset_name or None,
                transfer_type=t_type,
                transaction_type=str(row.get("tx_type") or ""),
                activity_bucket=bucket,
                amount=signed_amt,
                currency_id=str(row.get("currency_id") or "INR_INR"),
                paid=paid,
                description=desc,
            )
        )

    safe_page = max(1, page)
    safe_size = max(1, min(page_size, 200))
    offset = (safe_page - 1) * safe_size
    total_count = len(filtered)
    total_base = sum(r.amount for r in filtered)
    return TransferTransactionPage(
        rows=tuple(filtered[offset : offset + safe_size]),
        total_count=total_count,
        total_base_amount=total_base,
        page=safe_page,
        page_size=safe_size,
    )


def build_cashflow_kpis(
    rows: tuple[CashflowActivityPoint, ...],
    *,
    comp_rows: tuple[CashflowActivityPoint, ...] = (),
    comp_label: str = "Prior",
) -> tuple[OverviewKPI, ...]:
    """Build Cashflow Activity Statement KPI cards from `gold.cashflow_activity_summary`."""
    as_of = rows[-1].month_end
    opening = rows[0].opening_cash
    closing = rows[-1].closing_cash
    net_op = sum(r.net_operating for r in rows)
    net_inv = sum(r.net_investing for r in rows)
    net_fin = sum(r.net_financing for r in rows)
    net_tr = sum(r.net_transfers for r in rows)
    calc_net = sum(r.calculated_net_cashflow for r in rows)
    unrec = sum(r.unreconciled_difference for r in rows)
    is_rec = abs(unrec) < 0.01

    op_in = sum(r.operating_inflows or 0.0 for r in rows)
    op_out = sum(r.operating_outflows or 0.0 for r in rows)
    comp_op = sum(r.net_operating for r in comp_rows) if comp_rows else None
    op_delta = (net_op - comp_op) / abs(comp_op) if comp_op is not None and comp_op != 0 else None

    op_card = OverviewKPI(
        kpi_id="cashflow_operating",
        label="Net Operating Cashflow",
        value=net_op,
        format=MetricFormat.CURRENCY,
        delta_value=op_delta,
        delta_format=MetricFormat.PERCENT,
        delta_label=comp_label if op_delta is not None else None,
        subtitle="Operating inflows minus outflows",
        source_table="gold.cashflow_activity_summary",
        as_of_date=as_of,
        drill_route="/household",
        available=True,
        tooltip="Canonical Net_Operating_Cashflow excluding internal transfers.",
        breakups=(
            OverviewBreakupItem(
                label="Inflows",
                value=op_in if any(r.operating_inflows is not None for r in rows) else None,
            ),
            OverviewBreakupItem(
                label="Outflows",
                value=op_out if any(r.operating_outflows is not None for r in rows) else None,
            ),
        ),
    )
    inv_fin_card = OverviewKPI(
        kpi_id="cashflow_investing_financing",
        label="Investing & Financing",
        value=net_inv + net_fin,
        format=MetricFormat.CURRENCY,
        subtitle="Net capital deployment & debt flows",
        source_table="gold.cashflow_activity_summary",
        as_of_date=as_of,
        drill_route="/household",
        available=True,
        tooltip="Net_Investing_Cashflow + Net_Financing_Cashflow; internal transfers tracked separately.",
        breakups=(
            OverviewBreakupItem(label="Investing", value=net_inv),
            OverviewBreakupItem(label="Financing", value=net_fin),
            OverviewBreakupItem(label="Transfers", value=net_tr),
        ),
    )
    rec_card = OverviewKPI(
        kpi_id="cashflow_reconciliation",
        label="Cash Reconciliation",
        value=closing,
        format=MetricFormat.CURRENCY,
        subtitle="Reconciled" if is_rec else "Unreconciled Diff Detected",
        source_table="gold.cashflow_activity_summary",
        as_of_date=as_of,
        drill_route="/household",
        available=True,
        tooltip="Opening Cash + Calculated Net Cashflow vs Closing Cash; Unreconciled_Difference is never forced to 0.",
        breakups=(
            OverviewBreakupItem(label="Opening", value=opening),
            OverviewBreakupItem(label="Calc Net", value=calc_net),
            OverviewBreakupItem(label="Unrec Diff", value=unrec),
        ),
    )
    tot_in = sum(r.total_cash_inflow or 0.0 for r in rows)
    tot_out = sum(r.total_cash_outflow or 0.0 for r in rows)
    gross_tr = sum(r.transfer_inflows or 0.0 for r in rows)
    net_move = closing - opening

    move_card = OverviewKPI(
        kpi_id="cashflow_net_movement",
        label="Net Cash Movement",
        value=net_move,
        format=MetricFormat.CURRENCY,
        subtitle="Period liquidity delta & gross volume",
        source_table="gold.cashflow_activity_summary",
        as_of_date=as_of,
        drill_route="/household",
        available=True,
        tooltip="Closing minus Opening cash with gross inflows, outflows, and internal transfer pool volume.",
        breakups=(
            OverviewBreakupItem(
                label="Inflow",
                value=tot_in if any(r.total_cash_inflow is not None for r in rows) else None,
            ),
            OverviewBreakupItem(
                label="Outflow",
                value=tot_out if any(r.total_cash_outflow is not None for r in rows) else None,
            ),
            OverviewBreakupItem(
                label="Pool Vol",
                value=gross_tr if any(r.transfer_inflows is not None for r in rows) else None,
            ),
        ),
    )
    return (op_card, inv_fin_card, rec_card, move_card)
