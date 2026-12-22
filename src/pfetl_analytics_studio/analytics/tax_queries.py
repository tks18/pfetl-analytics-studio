"""DuckDB SQL queries for Tax Analytics."""

from __future__ import annotations

from datetime import date
from typing import Any

from pfetl_analytics_studio.analytics.overview_models import (
    OverviewBreakupItem,
    OverviewKPI,
    as_date,
    as_float,
)
from pfetl_analytics_studio.analytics.overview_queries import table_exists
from pfetl_analytics_studio.analytics.tax_models import (
    TaxEventFilter,
    TaxEventRow,
    TaxFYParameters,
    TaxIncomeBreakdownRow,
    TaxReconciliationRow,
)
from pfetl_analytics_studio.data import DuckDBQueryPort
from pfetl_analytics_studio.semantic import MetricFormat


def query_available_tax_fys(duck_reader: DuckDBQueryPort) -> tuple[str, ...]:
    """Return available FY strings ordered descending from Gold/Silver tax tables."""
    if table_exists(duck_reader, "gold", "tax_financial_year_summary"):
        rows = duck_reader.fetch_all(
            'SELECT DISTINCT "FY" AS fy FROM gold.tax_financial_year_summary WHERE "FY" IS NOT NULL ORDER BY "FY" DESC;'
        )
        if rows:
            return tuple(str(r["fy"]) for r in rows if r.get("fy"))
    if table_exists(duck_reader, "silver", "ref_financial_year_parameters"):
        rows = duck_reader.fetch_all(
            'SELECT DISTINCT "FY" AS fy FROM silver.ref_financial_year_parameters WHERE "FY" IS NOT NULL ORDER BY "FY" DESC;'
        )
        return tuple(str(r["fy"]) for r in rows if r.get("fy"))
    return ()


def resolve_prior_fy(available_fys: tuple[str, ...], fy: str) -> str | None:
    """Return the immediately preceding FY present in `available_fys` (ordered descending)."""
    if not fy or not available_fys:
        return None
    if fy in available_fys:
        idx = available_fys.index(fy)
        if idx + 1 < len(available_fys):
            return available_fys[idx + 1]
        return None
    return None


def query_fy_parameters(duck_reader: DuckDBQueryPort, fy: str) -> TaxFYParameters | None:
    """Fetch `silver.ref_financial_year_parameters` row for `fy`, or None if missing."""
    if not fy or not table_exists(duck_reader, "silver", "ref_financial_year_parameters"):
        return None
    r = duck_reader.fetch_one(
        'SELECT * FROM silver.ref_financial_year_parameters WHERE "FY" = ? LIMIT 1;',
        (fy,),
    )
    if r is None:
        return None
    return TaxFYParameters(
        fy=str(r.get("FY") or fy),
        fy_start_date=as_date(r.get("FY_Start_Date")),
        fy_end_date=as_date(r.get("FY_End_Date")),
        debt_mf_cutoff_date=as_date(r.get("Debt_MF_Cutoff_Date")),
        inflation_rate=as_float(r.get("Inflation_Rate")),
        risk_free_rate=as_float(r.get("Risk_Free_Rate")),
        equity_listed_ltcg=as_float(r.get("Equity_Listed_LTCG")),
        equity_listed_stcg=as_float(r.get("Equity_Listed_STCG")),
        equity_unlisted_ltcg=as_float(r.get("Equity_Unlisted_LTCG")),
        equity_unlisted_stcg=as_float(r.get("Equity_Unlisted_STCG")),
        equity_ltcg_exemption=int(r["Equity_LTCG_Exemption"])
        if r.get("Equity_LTCG_Exemption") is not None
        else None,
        gold_ltcg=as_float(r.get("Gold_LTCG")),
        gold_stcg=as_float(r.get("Gold_STCG")),
        debt_mf_pre_cutoff_ltcg=as_float(r.get("Debt_MF_Pre_Cutoff_LTCG")),
        debt_mf_pre_cutoff_stcg=as_float(r.get("Debt_MF_Pre_Cutoff_STCG")),
        debt_mf_post_cutoff_ltcg=as_float(r.get("Debt_MF_Post_Cutoff_LTCG")),
        debt_mf_post_cutoff_stcg=as_float(r.get("Debt_MF_Post_Cutoff_STCG")),
        other_debt_ltcg=as_float(r.get("Other_Debt_LTCG")),
        other_debt_stcg=as_float(r.get("Other_Debt_STCG")),
        default_ltcg=as_float(r.get("Default_LTCG")),
        default_stcg=as_float(r.get("Default_STCG")),
        estimated_ordinary_income_tax_rate=as_float(r.get("Estimated_Ordinary_Income_Tax_Rate")),
        remarks=str(r.get("Remarks") or ""),
    )


def query_all_fy_summaries(duck_reader: DuckDBQueryPort) -> tuple[dict[str, Any], ...]:
    """Fetch all `gold.tax_financial_year_summary` rows ordered by FY ASC."""
    if not table_exists(duck_reader, "gold", "tax_financial_year_summary"):
        return ()
    rows = duck_reader.fetch_all('SELECT * FROM gold.tax_financial_year_summary ORDER BY "FY" ASC;')
    return tuple(dict(r) for r in rows)


def _yoy_pct(cur: float | None, prev: float | None) -> float | None:
    if cur is None or prev is None or prev == 0.0:
        return None
    return (cur - prev) / abs(prev)


def normalize_fy_label(raw: str | None) -> str | None:
    """Normalize FY strings like 'FY2025-26' or 'FY 2025-26' into canonical 'YYYY-YY'."""
    if raw is None:
        return None
    cleaned = raw.strip()
    if not cleaned:
        return None
    if cleaned.upper().startswith("FY"):
        cleaned = cleaned[2:].strip()
    return cleaned or None


def query_fy_liquidation_snapshot(
    duck_reader: DuckDBQueryPort,
    fy_label: str,
    *,
    max_date: date | None = None,
) -> dict[str, Any] | None:
    """Return latest dated portfolio liquidation snapshot within `fy_label` and `max_date`."""
    if not table_exists(duck_reader, "gold", "investment_by_portfolio"):
        return None
    norm = normalize_fy_label(fy_label)
    if norm is None:
        return None
    parts = norm.split("-")
    if len(parts) != 2 or not parts[0].isdigit():
        return None
    start_year = int(parts[0])
    fy_start = date(start_year, 4, 1)
    fy_end = date(start_year + 1, 3, 31)
    effective_end = min(fy_end, max_date) if max_date is not None else fy_end
    if effective_end < fy_start:
        return None
    return duck_reader.fetch_one(
        """
        SELECT
            "Closing_Date" AS c_date,
            "LTCG_Tax_If_Sold" AS ltcg_tax,
            "STCG_Tax_If_Sold" AS stcg_tax,
            "Total_Tax_If_Sold" AS total_tax
        FROM gold.investment_by_portfolio
        WHERE "Closing_Date" >= ?
          AND "Closing_Date" <= ?
        ORDER BY "Closing_Date" DESC
        LIMIT 1;
        """,
        (fy_start, effective_end),
    )


def build_tax_kpis(
    row: dict[str, Any],
    prior_row: dict[str, Any] | None = None,
    liquidation_row: dict[str, Any] | None = None,
) -> tuple[OverviewKPI, ...]:
    """Build canonical FY tax KPIs plus separate dated portfolio liquidation snapshot."""
    fy = str(row.get("FY") or "")
    prior_fy = str(prior_row.get("FY") or "") if prior_row else ""
    d_lbl = f"vs FY {prior_fy}" if prior_fy else None

    ledger_inc = as_float(row.get("Total_Ledger_Income")) or 0.0
    inv_gl = as_float(row.get("Total_Investment_Gain_Loss")) or 0.0
    tax_credits = as_float(row.get("Total_Tax_Credits")) or 0.0
    gross_inv_tax = as_float(row.get("Gross_Estimated_Investment_Tax"))
    annual_adj = as_float(row.get("Annual_Exemption_Adjustment"))
    est_inv_tax = as_float(row.get("Total_Estimated_Investment_Tax"))
    inv_cnt = int(row.get("Investment_Tax_Estimate_Count") or 0)
    inv_miss = int(row.get("Investment_Tax_Estimate_Missing_Count") or 0)
    inv_comp = bool(row.get("Investment_Tax_Estimate_Complete"))
    est_led_tax = as_float(row.get("Total_Estimated_Ledger_Tax"))
    led_cnt = int(row.get("Ledger_Tax_Estimate_Count") or 0)
    led_miss = int(row.get("Ledger_Tax_Estimate_Missing_Count") or 0)
    led_comp = bool(row.get("Ledger_Tax_Estimate_Complete"))
    total_ev = int(row.get("Total_Event_Count") or 0)
    ready_cnt = int(row.get("Ready_Count") or 0)
    check_cnt = int(row.get("Check_Required_Count") or 0)

    total_liab = as_float(row.get("Total_Indicative_Tax_Liability"))
    net_payable = as_float(row.get("Indicative_Net_Tax_Payable"))
    total_comp = bool(row.get("Total_Tax_Estimate_Complete"))
    income_base = max(0.0, ledger_inc + inv_gl)
    eff_rate = (
        (total_liab / income_base) if (total_liab is not None and income_base > 0.0) else None
    )

    liq_date = as_date(liquidation_row.get("c_date")) if liquidation_row else None
    liq_ltcg = as_float(liquidation_row.get("ltcg_tax")) if liquidation_row else None
    liq_stcg = as_float(liquidation_row.get("stcg_tax")) if liquidation_row else None
    liq_total = as_float(liquidation_row.get("total_tax")) if liquidation_row else None

    p_ledger_inc = as_float(prior_row.get("Total_Ledger_Income")) if prior_row else None
    p_inv_gl = as_float(prior_row.get("Total_Investment_Gain_Loss")) if prior_row else None
    p_credits = as_float(prior_row.get("Total_Tax_Credits")) if prior_row else None
    p_est_inv = as_float(prior_row.get("Total_Estimated_Investment_Tax")) if prior_row else None
    p_est_led = as_float(prior_row.get("Total_Estimated_Ledger_Tax")) if prior_row else None
    p_total_liab = as_float(prior_row.get("Total_Indicative_Tax_Liability")) if prior_row else None
    p_net_payable = as_float(prior_row.get("Indicative_Net_Tax_Payable")) if prior_row else None
    p_ev = float(prior_row.get("Total_Event_Count") or 0) if prior_row else None

    cards = (
        OverviewKPI(
            kpi_id="tax_net_payable",
            label="Indicative Net Tax Payable",
            value=net_payable,
            format=MetricFormat.CURRENCY,
            subtitle=(
                f"Realised tax net of signed credits for FY {fy}"
                if net_payable is not None
                else f"Unavailable for FY {fy} (incomplete or uncertain inputs)"
            ),
            source_table="gold.tax_financial_year_summary",
            drill_route="/tax",
            delta_value=_yoy_pct(net_payable, p_net_payable),
            delta_format=MetricFormat.PERCENT,
            delta_label=d_lbl,
            delta_positive_is_good=False,
            available=net_payable is not None,
            breakups=(
                OverviewBreakupItem(label="Realised Tax", value=total_liab),
                OverviewBreakupItem(label="Credits", value=tax_credits),
            ),
        ),
        OverviewKPI(
            kpi_id="tax_total_liability",
            label="Indicative Realised Tax Liability",
            value=total_liab,
            format=MetricFormat.CURRENCY,
            subtitle=(
                "Complete"
                if total_comp and total_liab is not None
                else (
                    f"Partial ({led_miss + inv_miss} missing)"
                    if total_liab is not None
                    else "Unavailable (uncertain/incomplete)"
                )
            ),
            source_table="gold.tax_financial_year_summary",
            drill_route="/tax",
            delta_value=_yoy_pct(total_liab, p_total_liab),
            delta_format=MetricFormat.PERCENT,
            delta_label=d_lbl,
            delta_positive_is_good=False,
            available=total_liab is not None,
            breakups=(
                OverviewBreakupItem(label="Ledger Tax", value=est_led_tax),
                OverviewBreakupItem(label="Adj. Inv Tax", value=est_inv_tax),
                OverviewBreakupItem(label="Eff. Rate", value=eff_rate, format=MetricFormat.PERCENT),
            ),
        ),
        OverviewKPI(
            kpi_id="tax_credits",
            label="Tax Credits / TDS",
            value=tax_credits,
            format=MetricFormat.CURRENCY,
            subtitle="Signed tax deductions & credits (negative reduces payable)",
            source_table="gold.tax_financial_year_summary",
            drill_route="/tax",
            delta_value=_yoy_pct(
                abs(tax_credits), abs(p_credits) if p_credits is not None else None
            ),
            delta_format=MetricFormat.PERCENT,
            delta_label=d_lbl,
            available=True,
        ),
        OverviewKPI(
            kpi_id="tax_ledger_income",
            label="Ledger Income",
            value=ledger_inc,
            format=MetricFormat.CURRENCY,
            subtitle=f"Taxable ledger inflows for FY {fy}",
            source_table="gold.tax_financial_year_summary",
            drill_route="/tax",
            delta_value=_yoy_pct(ledger_inc, p_ledger_inc),
            delta_format=MetricFormat.PERCENT,
            delta_label=d_lbl,
            available=True,
        ),
        OverviewKPI(
            kpi_id="tax_inv_gain_loss",
            label="Realized Investment Gain / Loss",
            value=inv_gl,
            format=MetricFormat.CURRENCY,
            subtitle=f"Canonical FIFO realized P&L for FY {fy}",
            source_table="gold.tax_financial_year_summary",
            drill_route="/tax",
            delta_value=_yoy_pct(inv_gl, p_inv_gl),
            delta_format=MetricFormat.PERCENT,
            delta_label=d_lbl,
            available=True,
        ),
        OverviewKPI(
            kpi_id="tax_est_ledger",
            label="Estimated Ledger Tax",
            value=est_led_tax,
            format=MetricFormat.CURRENCY,
            subtitle=(
                "Complete"
                if led_comp and est_led_tax is not None
                else (
                    f"Partial ({led_miss} missing)"
                    if est_led_tax is not None
                    else f"Unavailable ({led_miss} missing)"
                )
            ),
            source_table="gold.tax_financial_year_summary",
            drill_route="/tax",
            delta_value=_yoy_pct(est_led_tax, p_est_led),
            delta_format=MetricFormat.PERCENT,
            delta_label=d_lbl,
            delta_positive_is_good=False,
            available=est_led_tax is not None,
            breakups=(
                OverviewBreakupItem(
                    label="Estimates", value=float(led_cnt), format=MetricFormat.INTEGER
                ),
                OverviewBreakupItem(
                    label="Missing", value=float(led_miss), format=MetricFormat.INTEGER
                ),
            ),
        ),
        OverviewKPI(
            kpi_id="tax_est_investment",
            label="Modelled Realised Inv. Tax",
            value=est_inv_tax,
            format=MetricFormat.CURRENCY,
            subtitle=(
                "Complete"
                if inv_comp and est_inv_tax is not None
                else (
                    f"Partial ({inv_miss} missing)"
                    if est_inv_tax is not None
                    else "Unavailable (exemption adjustment uncertain)"
                )
            ),
            source_table="gold.tax_financial_year_summary",
            drill_route="/tax",
            delta_value=_yoy_pct(est_inv_tax, p_est_inv),
            delta_format=MetricFormat.PERCENT,
            delta_label=d_lbl,
            delta_positive_is_good=False,
            available=est_inv_tax is not None,
            breakups=(
                OverviewBreakupItem(label="Gross Events", value=gross_inv_tax),
                OverviewBreakupItem(label="Annual Adj", value=annual_adj),
                OverviewBreakupItem(
                    label="Estimates", value=float(inv_cnt), format=MetricFormat.INTEGER
                ),
                OverviewBreakupItem(
                    label="Missing", value=float(inv_miss), format=MetricFormat.INTEGER
                ),
            ),
        ),
        OverviewKPI(
            kpi_id="tax_net_exposure",
            label="Liquidation Tax If Sold",
            value=liq_total,
            format=MetricFormat.CURRENCY,
            subtitle=(
                f"Portfolio snapshot as of {liq_date.isoformat()} (not added to FY flow)"
                if liq_date is not None
                else f"No dated portfolio snapshot in FY {fy}"
            ),
            source_table="gold.investment_by_portfolio",
            as_of_date=liq_date,
            drill_route="/tax",
            delta_value=None,
            delta_format=None,
            delta_label=None,
            delta_positive_is_good=False,
            available=liq_total is not None,
            breakups=(
                OverviewBreakupItem(label="LTCG If Sold", value=liq_ltcg),
                OverviewBreakupItem(label="STCG If Sold", value=liq_stcg),
            ),
        ),
        OverviewKPI(
            kpi_id="tax_event_readiness",
            label="Tax Event Readiness",
            value=float(total_ev),
            format=MetricFormat.INTEGER,
            subtitle="Ready vs Check Required tax events",
            source_table="gold.tax_financial_year_summary",
            drill_route="/tax",
            delta_value=_yoy_pct(float(total_ev), p_ev),
            delta_format=MetricFormat.PERCENT,
            delta_label=d_lbl,
            available=True,
            breakups=(
                OverviewBreakupItem(
                    label="Ready", value=float(ready_cnt), format=MetricFormat.INTEGER
                ),
                OverviewBreakupItem(
                    label="Check Req", value=float(check_cnt), format=MetricFormat.INTEGER
                ),
            ),
        ),
    )
    return (
        cards[0],
        cards[1],
        cards[2],
        cards[3],
        cards[4],
        cards[7],
        cards[5],
        cards[6],
        cards[8],
    )


def query_tax_income_breakdown(
    duck_reader: DuckDBQueryPort,
    fy: str,
    *,
    source_type: str | None = None,
    income_head: str | None = None,
) -> tuple[tuple[TaxIncomeBreakdownRow, ...], tuple[str, ...], tuple[str, ...]]:
    """Query `gold.tax_income_breakdown` for `fy`."""
    if not table_exists(duck_reader, "gold", "tax_income_breakdown"):
        return (), (), ()
    all_rows = duck_reader.fetch_all(
        'SELECT * FROM gold.tax_income_breakdown WHERE "FY" = ? ORDER BY ABS(COALESCE("Event_Amount_INR", 0.0)) DESC;',
        (fy,),
    )
    src_types = tuple(sorted({str(r["Source_Type"]) for r in all_rows if r.get("Source_Type")}))
    heads = tuple(sorted({str(r["Income_Head"]) for r in all_rows if r.get("Income_Head")}))
    filtered: list[TaxIncomeBreakdownRow] = []
    for r in all_rows:
        st = str(r.get("Source_Type") or "")
        ih = str(r.get("Income_Head") or "")
        if source_type and st != source_type:
            continue
        if income_head and ih != income_head:
            continue
        filtered.append(
            TaxIncomeBreakdownRow(
                fy=str(r.get("FY") or fy),
                income_head=ih,
                tax_sub_head=str(r.get("Tax_Sub_Head") or ""),
                source_type=st,
                event_amount_inr=as_float(r.get("Event_Amount_INR")) or 0.0,
                estimated_tax_inr=as_float(r.get("Estimated_Tax_INR")) or 0.0,
                estimated_tax_event_count=int(r.get("Estimated_Tax_Event_Count") or 0),
                estimated_tax_missing_count=int(r.get("Estimated_Tax_Missing_Count") or 0),
                estimated_tax_complete=bool(r.get("Estimated_Tax_Complete")),
                event_count=int(r.get("Event_Count") or 0),
                ready_count=int(r.get("Ready_Count") or 0),
                check_required_count=int(r.get("Check_Required_Count") or 0),
            )
        )
    return tuple(filtered), src_types, heads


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
