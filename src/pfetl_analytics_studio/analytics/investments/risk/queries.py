"""Read-only Gold SQL queries for FX and portfolio risk exposure."""

from __future__ import annotations

from datetime import date

from pfetl_analytics_studio.analytics.investments.models import FxExposureRow
from pfetl_analytics_studio.analytics.shared import as_date, as_float, table_exists
from pfetl_analytics_studio.data import DuckDBQueryPort


def query_fx_exposure(
    duck_reader: DuckDBQueryPort,
    mart_name: str,
    bucket_col: str,
    end_date: date,
) -> tuple[FxExposureRow, ...]:
    """Query country or currency mart for local vs base valuation and FX XIRR impact."""
    if not table_exists(duck_reader, "gold", mart_name):
        return ()
    latest = duck_reader.fetch_one(
        f'SELECT MAX("Closing_Date") AS max_dt FROM gold.{mart_name} WHERE "Closing_Date" <= ?;',
        (end_date,),
    )
    max_dt = as_date(latest.get("max_dt")) if latest else None
    if max_dt is None:
        return ()
    rows = duck_reader.fetch_all(
        f"""
        SELECT *
        FROM gold.{mart_name}
        WHERE "Closing_Date" = ?
        ORDER BY COALESCE("Total_Current_Value", 0.0) DESC;
        """,
        (max_dt,),
    )
    result: list[FxExposureRow] = []
    for r in rows:
        bucket = str(r.get(bucket_col) or "Unclassified")
        result.append(
            FxExposureRow(
                bucket=bucket,
                local_invested=as_float(r.get("Total_Invested_Value_Local")),
                local_current=as_float(r.get("Total_Current_Value_Local")),
                base_invested=as_float(r.get("Total_Invested_Value")) or 0.0,
                base_current=as_float(r.get("Total_Current_Value")) or 0.0,
                fx_rate=as_float(r.get("Current_FX_Rate") or r.get("FX_Rate")),
                blended_buy_rate=as_float(
                    r.get("Blended_FX_Buy_Rate") or r.get("Blended_Buy_Rate")
                ),
                currency_appreciation_pct=as_float(r.get("Currency_Appreciation_Pct")),
                local_xirr=as_float(r.get("XIRR_Local")),
                base_xirr=as_float(r.get("XIRR")),
                fx_xirr_impact=as_float(r.get("FX_XIRR_Impact")),
                bm_xirr=as_float(r.get("BM_XIRR")),
                active_return=as_float(r.get("Active_Return")),
            )
        )
    return tuple(result)
