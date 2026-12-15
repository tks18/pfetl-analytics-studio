"""Read-only Silver SQL queries for tax event streams."""

from __future__ import annotations

from typing import Any

from pfetl_analytics_studio.analytics.shared import as_date, as_float, table_exists
from pfetl_analytics_studio.analytics.tax.models import TaxEventFilter, TaxEventRow
from pfetl_analytics_studio.data import DuckDBQueryPort


def query_tax_events(
    duck_reader: DuckDBQueryPort,
    fy: str,
    filter_spec: TaxEventFilter,
) -> tuple[TaxEventRow, ...]:
    """Query `silver.fact_tax_events` for `fy` with optional filters."""
    if not table_exists(duck_reader, "silver", "fact_tax_events"):
        return ()
    clauses: list[str] = ['"FY" = ?']
    params: list[Any] = [fy]
    if filter_spec.source_type:
        clauses.append('"Source_Type" = ?')
        params.append(filter_spec.source_type)
    if filter_spec.income_head:
        clauses.append('"Income_Head" = ?')
        params.append(filter_spec.income_head)
    if filter_spec.tax_sub_head:
        clauses.append('"Tax_Sub_Head" = ?')
        params.append(filter_spec.tax_sub_head)
    if filter_spec.tax_status:
        clauses.append('"Tax_Status" = ?')
        params.append(filter_spec.tax_status)
    if filter_spec.search and filter_spec.search.strip():
        pat = f"%{filter_spec.search.strip().lower()}%"
        clauses.append(
            '(LOWER("Tax_Event_ID") LIKE ? OR LOWER("Source_ID") LIKE ? '
            'OR LOWER("Tax_Sub_Head") LIKE ? OR LOWER(COALESCE("ISIN", \'\')) LIKE ?)'
        )
        params.extend([pat, pat, pat, pat])

    rows = duck_reader.fetch_all(
        f"""
        SELECT * FROM silver.fact_tax_events
        WHERE {" AND ".join(clauses)}
        ORDER BY "Event_Date" DESC, "Tax_Event_ID" ASC;
        """,
        params,
    )
    return tuple(
        TaxEventRow(
            tax_event_id=str(r.get("Tax_Event_ID") or ""),
            fy=str(r.get("FY") or fy),
            event_date=as_date(r.get("Event_Date")),
            source_type=str(r.get("Source_Type") or ""),
            source_id=str(r.get("Source_ID") or ""),
            income_head=str(r.get("Income_Head") or ""),
            tax_sub_head=str(r.get("Tax_Sub_Head") or ""),
            amount_inr=as_float(r.get("Amount_INR")) or 0.0,
            applied_rate=as_float(r.get("Applied_Rate")),
            estimated_tax=as_float(r.get("Estimated_Tax")),
            currency_id=str(r.get("CURRENCY_ID") or "INR_INR"),
            tax_status=str(r.get("Tax_Status") or ""),
            tax_status_reason=str(r.get("Tax_Status_Reason") or ""),
            isin=str(r.get("ISIN") or ""),
            lot_id=str(r.get("Lot_ID") or ""),
        )
        for r in rows
    )
