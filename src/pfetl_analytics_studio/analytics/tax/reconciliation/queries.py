"""Read-only Gold SQL queries for tax reconciliation."""

from __future__ import annotations

from pfetl_analytics_studio.analytics.shared import as_float, table_exists
from pfetl_analytics_studio.analytics.tax.models import TaxReconciliationRow
from pfetl_analytics_studio.data import DuckDBQueryPort


def query_tax_reconciliation(
    duck_reader: DuckDBQueryPort,
    fy: str,
) -> tuple[TaxReconciliationRow, ...]:
    """Query `gold.tax_reconciliation` for `fy`."""
    if not table_exists(duck_reader, "gold", "tax_reconciliation"):
        return ()
    rows = duck_reader.fetch_all(
        'SELECT * FROM gold.tax_reconciliation WHERE "FY" = ? ORDER BY ABS(COALESCE("Tax_Event_Amount", 0.0)) DESC;',
        (fy,),
    )
    return tuple(
        TaxReconciliationRow(
            fy=str(r.get("FY") or fy),
            tax_sub_head=str(r.get("Tax_Sub_Head") or ""),
            ledger_tax_event_amount=as_float(r.get("Ledger_Tax_Event_Amount")) or 0.0,
            excluded_non_taxable_amount=as_float(r.get("Excluded_Non_Taxable_Amount")) or 0.0,
            excluded_non_taxable_event_count=int(r.get("Excluded_Non_Taxable_Event_Count") or 0),
            excluded_investment_ledger_amount=as_float(r.get("Excluded_Investment_Ledger_Amount"))
            or 0.0,
            excluded_investment_ledger_event_count=int(
                r.get("Excluded_Investment_Ledger_Event_Count") or 0
            ),
            quant_realized_gain_loss=as_float(r.get("Quant_Realized_Gain_Loss")) or 0.0,
            estimated_investment_tax=as_float(r.get("Estimated_Investment_Tax")) or 0.0,
            estimated_investment_tax_complete=bool(r.get("Estimated_Investment_Tax_Complete")),
            estimated_ledger_tax=as_float(r.get("Estimated_Ledger_Tax")) or 0.0,
            estimated_ledger_tax_complete=bool(r.get("Estimated_Ledger_Tax_Complete")),
            total_indicative_tax_liability=(
                as_float(r.get("Total_Indicative_Tax_Liability"))
                or (
                    (as_float(r.get("Estimated_Ledger_Tax")) or 0.0)
                    + (as_float(r.get("Estimated_Investment_Tax")) or 0.0)
                )
                if r.get("Total_Indicative_Tax_Liability") is not None
                else (
                    (as_float(r.get("Estimated_Ledger_Tax")) or 0.0)
                    + (as_float(r.get("Estimated_Investment_Tax")) or 0.0)
                )
            ),
            indicative_net_tax_payable=(
                as_float(r.get("Indicative_Net_Tax_Payable"))
                or (
                    (as_float(r.get("Estimated_Ledger_Tax")) or 0.0)
                    + (as_float(r.get("Estimated_Investment_Tax")) or 0.0)
                    + (as_float(r.get("Tax_Credit_Amount")) or 0.0)
                )
                if r.get("Indicative_Net_Tax_Payable") is not None
                else (
                    (as_float(r.get("Estimated_Ledger_Tax")) or 0.0)
                    + (as_float(r.get("Estimated_Investment_Tax")) or 0.0)
                    + (as_float(r.get("Tax_Credit_Amount")) or 0.0)
                )
            ),
            total_tax_estimate_complete=bool(r.get("Total_Tax_Estimate_Complete"))
            if r.get("Total_Tax_Estimate_Complete") is not None
            else (
                bool(r.get("Estimated_Ledger_Tax_Complete"))
                and bool(r.get("Estimated_Investment_Tax_Complete"))
            ),
            ledger_tax_estimate_count=int(r.get("Ledger_Tax_Estimate_Count") or 0),
            ledger_tax_estimate_missing_count=int(r.get("Ledger_Tax_Estimate_Missing_Count") or 0),
            estimated_tax_event_count=int(r.get("Estimated_Tax_Event_Count") or 0),
            estimated_tax_missing_count=int(r.get("Estimated_Tax_Missing_Count") or 0),
            tax_credit_amount=as_float(r.get("Tax_Credit_Amount")) or 0.0,
            tax_event_amount=as_float(r.get("Tax_Event_Amount")) or 0.0,
            investment_source_difference_inr=as_float(r.get("Investment_Source_Difference_INR"))
            or 0.0,
            ledger_event_count=int(r.get("Ledger_Event_Count") or 0),
            quant_event_count=int(r.get("Quant_Event_Count") or 0),
            tax_credit_event_count=int(r.get("Tax_Credit_Event_Count") or 0),
            check_required_count=int(r.get("Check_Required_Count") or 0),
        )
        for r in rows
    )
