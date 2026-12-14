"""Calendar-backed period preset resolution helpers."""

from __future__ import annotations

from datetime import date, datetime

from pfetl_analytics_studio.contracts.tabular import TabularRow, TabularScalar
from pfetl_analytics_studio.semantic.periods.formatting import preset_display_name
from pfetl_analytics_studio.semantic.periods.models import (
    CalendarQueryPort,
    PeriodContext,
    PeriodPreset,
    PeriodRequest,
    parse_year_month,
)


def coerce_date(value: object) -> date | None:
    """Convert DuckDB date, datetime, or ISO string values into ``datetime.date``."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            return date.fromisoformat(text[:10])
        except ValueError:
            return None
    return None


def coerce_int(value: TabularScalar) -> int | None:
    """Convert numeric or string scalar values into ``int`` safely."""
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            return None
    return None


def empty_context(
    preset: PeriodPreset,
    as_of_date: date | None,
    label: str | None = None,
) -> PeriodContext:
    """Build an explicit empty ``PeriodContext`` without raising SQL errors."""
    return PeriodContext(
        start_date=None,
        end_date=None,
        label=label or preset_display_name(preset),
        preset=preset,
        as_of_date=as_of_date,
        is_empty=True,
    )


def resolve_as_of_date(query_port: CalendarQueryPort) -> date | None:
    """Return latest non-future date in ``silver.dim_calendar``."""
    row = query_port.fetch_one(
        """
        SELECT MAX("Date") AS as_of
        FROM silver.dim_calendar
        WHERE NOT COALESCE("Is_Future_Date", FALSE);
        """
    )
    as_of = coerce_date(row["as_of"]) if row else None
    if as_of is not None:
        return as_of

    fallback = query_port.fetch_one('SELECT MAX("Date") AS as_of FROM silver.dim_calendar;')
    return coerce_date(fallback["as_of"]) if fallback else None


def gold_has_monthly_dates(query_port: CalendarQueryPort) -> bool:
    """Check whether ``gold.core_monthly_fact`` exists with ``MONTH_START_DATE`` column."""
    if not query_port.table_exists("gold", "core_monthly_fact"):
        return False
    col = query_port.fetch_one(
        """
        SELECT 1 AS ok
        FROM information_schema.columns
        WHERE table_schema = 'gold'
          AND table_name = 'core_monthly_fact'
          AND column_name = 'MONTH_START_DATE'
        LIMIT 1;
        """
    )
    return col is not None


def resolve_latest_complete_month(
    query_port: CalendarQueryPort,
    as_of_date: date,
) -> PeriodContext:
    """Resolve latest complete month using Gold monthly coverage and calendar bounds."""
    row: TabularRow | None = None
    if gold_has_monthly_dates(query_port):
        row = query_port.fetch_one(
            """
            SELECT DISTINCT
                c."Start_of_Month" AS s_date,
                c."End_of_Month" AS e_date,
                c."Financial_Year" AS fy,
                c."Month_Year" AS m_label
            FROM silver.dim_calendar c
            WHERE c."End_of_Month" <= ?
              AND c."Start_of_Month" IN (
                  SELECT DISTINCT "MONTH_START_DATE" FROM gold.core_monthly_fact
              )
            ORDER BY c."Start_of_Month" DESC
            LIMIT 1;
            """,
            (as_of_date,),
        )

    if row is None:
        row = query_port.fetch_one(
            """
            SELECT DISTINCT
                "Start_of_Month" AS s_date,
                "End_of_Month" AS e_date,
                "Financial_Year" AS fy,
                "Month_Year" AS m_label
            FROM silver.dim_calendar
            WHERE "End_of_Month" <= ?
              AND NOT COALESCE("Is_Future_Date", FALSE)
            ORDER BY "Start_of_Month" DESC
            LIMIT 1;
            """,
            (as_of_date,),
        )

    if row is None:
        return empty_context(PeriodPreset.LATEST_COMPLETE_MONTH, as_of_date)

    s_date = coerce_date(row["s_date"])
    e_date = coerce_date(row["e_date"])
    label = (
        str(row["m_label"])
        if row.get("m_label")
        else (s_date.strftime("%b %Y") if s_date else "Latest Complete Month")
    )
    return PeriodContext(
        start_date=s_date,
        end_date=e_date,
        label=label,
        preset=PeriodPreset.LATEST_COMPLETE_MONTH,
        financial_year=str(row["fy"]) if row.get("fy") else None,
        as_of_date=as_of_date,
        is_empty=s_date is None or e_date is None,
    )


def _resolve_current_month_mtd(
    query_port: CalendarQueryPort,
    as_of_date: date,
) -> PeriodContext:
    """Resolve month-to-date window containing ``as_of_date``."""
    row = query_port.fetch_one(
        """
        SELECT "Start_of_Month" AS s_date, "Financial_Year" AS fy, "Month_Year" AS m_label
        FROM silver.dim_calendar
        WHERE "Date" = ?
        LIMIT 1;
        """,
        (as_of_date,),
    )
    if row is None:
        return empty_context(PeriodPreset.CURRENT_MONTH_MTD, as_of_date)
    s_date = coerce_date(row.get("s_date"))
    label = f"{row['m_label']} (MTD)" if row.get("m_label") else "Current Month (MTD)"
    return PeriodContext(
        start_date=s_date,
        end_date=as_of_date,
        label=label,
        preset=PeriodPreset.CURRENT_MONTH_MTD,
        financial_year=str(row["fy"]) if row.get("fy") else None,
        as_of_date=as_of_date,
        is_empty=s_date is None,
    )


def _resolve_last_completed_fy(
    query_port: CalendarQueryPort,
    as_of_date: date,
) -> PeriodContext:
    """Resolve the most recent completed Financial Year prior to ``as_of_date``'s FY."""
    curr_row = query_port.fetch_one(
        'SELECT "Financial_Year" AS fy FROM silver.dim_calendar WHERE "Date" = ? LIMIT 1;',
        (as_of_date,),
    )
    curr_fy = str(curr_row["fy"]) if curr_row and curr_row.get("fy") else None
    if curr_fy is None:
        return empty_context(PeriodPreset.LAST_COMPLETED_FY, as_of_date)
    prev_row = query_port.fetch_one(
        """
        SELECT "Financial_Year" AS fy, MIN("Date") AS s_date, MAX("Date") AS e_date
        FROM silver.dim_calendar
        WHERE "Date" < ? AND "Financial_Year" <> ? AND "Financial_Year" IS NOT NULL
        GROUP BY "Financial_Year"
        ORDER BY e_date DESC
        LIMIT 1;
        """,
        (as_of_date, curr_fy),
    )
    if prev_row is None or prev_row.get("s_date") is None:
        return empty_context(PeriodPreset.LAST_COMPLETED_FY, as_of_date)
    s_date = coerce_date(prev_row["s_date"])
    e_date = coerce_date(prev_row["e_date"])
    fy = str(prev_row["fy"])
    return PeriodContext(
        start_date=s_date,
        end_date=e_date,
        label=f"FY {fy}",
        preset=PeriodPreset.LAST_COMPLETED_FY,
        financial_year=fy,
        as_of_date=as_of_date,
        is_empty=s_date is None or e_date is None,
    )


def _resolve_selected_month(
    query_port: CalendarQueryPort,
    req: PeriodRequest,
    as_of_date: date,
) -> PeriodContext:
    """Resolve an explicit ``YYYY-MM`` month (or latest non-future month when omitted)."""
    if req.selected_month:
        year, month = parse_year_month(req.selected_month)
        row = query_port.fetch_one(
            """
            SELECT DISTINCT
                "Start_of_Month" AS s_date,
                "End_of_Month" AS e_date,
                "Financial_Year" AS fy,
                "Month_Year" AS m_label
            FROM silver.dim_calendar
            WHERE "Year" = ? AND "Month" = ?
            LIMIT 1;
            """,
            (year, month),
        )
        fallback_label = req.selected_month
    else:
        row = query_port.fetch_one(
            """
            SELECT DISTINCT
                "Start_of_Month" AS s_date,
                "End_of_Month" AS e_date,
                "Financial_Year" AS fy,
                "Month_Year" AS m_label
            FROM silver.dim_calendar
            WHERE "Date" = ?
            LIMIT 1;
            """,
            (as_of_date,),
        )
        fallback_label = "Selected Month"

    if row is None:
        return empty_context(PeriodPreset.SELECTED_MONTH, as_of_date, fallback_label)

    s_date = coerce_date(row["s_date"])
    e_date = coerce_date(row["e_date"])
    label = str(row["m_label"]) if row.get("m_label") else fallback_label
    return PeriodContext(
        start_date=s_date,
        end_date=e_date,
        label=label,
        preset=PeriodPreset.SELECTED_MONTH,
        financial_year=str(row["fy"]) if row.get("fy") else None,
        as_of_date=as_of_date,
        is_empty=s_date is None or e_date is None,
    )


def _resolve_calendar_quarter(
    query_port: CalendarQueryPort,
    req: PeriodRequest,
    as_of_date: date,
) -> PeriodContext:
    """Resolve calendar quarter bounds via ``Quarter_Year`` or ``as_of_date``."""
    if req.quarter_year:
        row = query_port.fetch_one(
            """
            SELECT DISTINCT
                "Start_of_Quarter" AS s_date,
                "End_of_Quarter" AS e_date,
                "Quarter_Year" AS q_label,
                "Financial_Year" AS fy
            FROM silver.dim_calendar
            WHERE "Quarter_Year" = ?
            ORDER BY "Date" DESC
            LIMIT 1;
            """,
            (req.quarter_year.strip(),),
        )
        fallback_label = req.quarter_year.strip()
    else:
        row = query_port.fetch_one(
            """
            SELECT
                "Start_of_Quarter" AS s_date,
                "End_of_Quarter" AS e_date,
                "Quarter_Year" AS q_label,
                "Financial_Year" AS fy
            FROM silver.dim_calendar
            WHERE "Date" = ?
            LIMIT 1;
            """,
            (as_of_date,),
        )
        fallback_label = "Calendar Quarter"

    if row is None:
        return empty_context(PeriodPreset.CALENDAR_QUARTER, as_of_date, fallback_label)

    s_date = coerce_date(row["s_date"])
    e_date = coerce_date(row["e_date"])
    return PeriodContext(
        start_date=s_date,
        end_date=e_date,
        label=str(row["q_label"]) if row.get("q_label") else fallback_label,
        preset=PeriodPreset.CALENDAR_QUARTER,
        financial_year=str(row["fy"]) if row.get("fy") else None,
        as_of_date=as_of_date,
        is_empty=s_date is None or e_date is None,
    )


def _resolve_fy_quarter(
    query_port: CalendarQueryPort,
    req: PeriodRequest,
    as_of_date: date,
) -> PeriodContext:
    """Resolve configured Financial Year quarter via ``FY_Quarter_Year``."""
    if req.fy_quarter_year:
        row = query_port.fetch_one(
            """
            SELECT DISTINCT
                "FY_Start_of_Quarter" AS s_date,
                "FY_End_of_Quarter" AS e_date,
                "FY_Quarter_Year" AS q_label,
                "Financial_Year" AS fy
            FROM silver.dim_calendar
            WHERE "FY_Quarter_Year" = ?
            ORDER BY "Date" DESC
            LIMIT 1;
            """,
            (req.fy_quarter_year.strip(),),
        )
        fallback_label = req.fy_quarter_year.strip()
    else:
        row = query_port.fetch_one(
            """
            SELECT
                "FY_Start_of_Quarter" AS s_date,
                "FY_End_of_Quarter" AS e_date,
                "FY_Quarter_Year" AS q_label,
                "Financial_Year" AS fy
            FROM silver.dim_calendar
            WHERE "Date" = ?
            LIMIT 1;
            """,
            (as_of_date,),
        )
        fallback_label = "FY Quarter"

    if row is None:
        return empty_context(PeriodPreset.FY_QUARTER, as_of_date, fallback_label)

    s_date = coerce_date(row["s_date"])
    e_date = coerce_date(row["e_date"])
    return PeriodContext(
        start_date=s_date,
        end_date=e_date,
        label=str(row["q_label"]) if row.get("q_label") else fallback_label,
        preset=PeriodPreset.FY_QUARTER,
        financial_year=str(row["fy"]) if row.get("fy") else None,
        as_of_date=as_of_date,
        is_empty=s_date is None or e_date is None,
    )


def _resolve_calendar_ytd(
    query_port: CalendarQueryPort,
    as_of_date: date,
) -> PeriodContext:
    """Resolve Year-to-Date range capped at ``as_of_date`` (excluding future dates)."""
    row = query_port.fetch_one(
        """
        SELECT
            MIN(c."Date") AS s_date,
            MAX(c."Date") AS e_date,
            MAX(c."Year") AS cal_year,
            MAX(c."Financial_Year") AS fy
        FROM silver.dim_calendar c
        WHERE c."Year" = (SELECT "Year" FROM silver.dim_calendar WHERE "Date" = ? LIMIT 1)
          AND c."Date" <= ?
          AND NOT COALESCE(c."Is_Future_Date", FALSE);
        """,
        (as_of_date, as_of_date),
    )
    if row is None or row.get("s_date") is None:
        return empty_context(PeriodPreset.CALENDAR_YTD, as_of_date)

    s_date = coerce_date(row["s_date"])
    e_date = coerce_date(row["e_date"])
    cal_year = row.get("cal_year")
    return PeriodContext(
        start_date=s_date,
        end_date=e_date,
        label=f"YTD {cal_year}" if cal_year else "Calendar YTD",
        preset=PeriodPreset.CALENDAR_YTD,
        financial_year=str(row["fy"]) if row.get("fy") else None,
        as_of_date=as_of_date,
        is_empty=s_date is None or e_date is None,
    )


def _resolve_fytd(
    query_port: CalendarQueryPort,
    as_of_date: date,
) -> PeriodContext:
    """Resolve Financial-Year-to-Date range capped at ``as_of_date``."""
    row = query_port.fetch_one(
        """
        SELECT
            MIN(c."Date") AS s_date,
            MAX(c."Date") AS e_date,
            MAX(c."Financial_Year") AS fy
        FROM silver.dim_calendar c
        WHERE c."Financial_Year" = (
            SELECT "Financial_Year" FROM silver.dim_calendar WHERE "Date" = ? LIMIT 1
        )
          AND c."Date" <= ?
          AND NOT COALESCE(c."Is_Future_Date", FALSE);
        """,
        (as_of_date, as_of_date),
    )
    if row is None or row.get("s_date") is None:
        return empty_context(PeriodPreset.FYTD, as_of_date)

    s_date = coerce_date(row["s_date"])
    e_date = coerce_date(row["e_date"])
    fy = str(row["fy"]) if row.get("fy") else None
    return PeriodContext(
        start_date=s_date,
        end_date=e_date,
        label=f"FYTD {fy}" if fy else "FYTD",
        preset=PeriodPreset.FYTD,
        financial_year=fy,
        as_of_date=as_of_date,
        is_empty=s_date is None or e_date is None,
    )


def _resolve_selected_fy(
    query_port: CalendarQueryPort,
    req: PeriodRequest,
    as_of_date: date,
) -> PeriodContext:
    """Resolve full Financial Year bounds from ``silver.dim_calendar``."""
    target_fy = req.financial_year.strip() if req.financial_year else None
    if target_fy is None:
        fy_row = query_port.fetch_one(
            'SELECT "Financial_Year" AS fy FROM silver.dim_calendar WHERE "Date" = ? LIMIT 1;',
            (as_of_date,),
        )
        target_fy = str(fy_row["fy"]) if fy_row and fy_row.get("fy") else None

    if target_fy is None:
        return empty_context(PeriodPreset.SELECTED_FY, as_of_date)

    row = query_port.fetch_one(
        """
        SELECT MIN("Date") AS s_date, MAX("Date") AS e_date
        FROM silver.dim_calendar
        WHERE "Financial_Year" = ?;
        """,
        (target_fy,),
    )
    if row is None or row.get("s_date") is None:
        return empty_context(PeriodPreset.SELECTED_FY, as_of_date, f"FY {target_fy}")

    s_date = coerce_date(row["s_date"])
    e_date = coerce_date(row["e_date"])
    return PeriodContext(
        start_date=s_date,
        end_date=e_date,
        label=f"FY {target_fy}",
        preset=PeriodPreset.SELECTED_FY,
        financial_year=target_fy,
        as_of_date=as_of_date,
        is_empty=s_date is None or e_date is None,
    )


def _resolve_rolling(
    query_port: CalendarQueryPort,
    preset: PeriodPreset,
    months: int,
    as_of_date: date,
) -> PeriodContext:
    """Resolve N-month rolling window anchored to latest complete month."""
    anchor = resolve_latest_complete_month(query_port, as_of_date)
    anchor_start = anchor.start_date
    if anchor_start is None:
        return empty_context(preset, as_of_date)

    rows = query_port.fetch_all(
        """
        SELECT DISTINCT "Start_of_Month" AS s_date, "End_of_Month" AS e_date, "Financial_Year" AS fy
        FROM silver.dim_calendar
        WHERE "Start_of_Month" <= ?
        ORDER BY "Start_of_Month" DESC
        LIMIT ?;
        """,
        (anchor_start, months),
    )
    if not rows:
        return empty_context(preset, as_of_date)

    start_date = coerce_date(rows[-1]["s_date"])
    end_date = coerce_date(rows[0]["e_date"])
    fy = str(rows[0]["fy"]) if rows[0].get("fy") else anchor.financial_year
    return PeriodContext(
        start_date=start_date,
        end_date=end_date,
        label=preset_display_name(preset),
        preset=preset,
        financial_year=fy,
        as_of_date=as_of_date,
        is_empty=start_date is None or end_date is None,
    )


def _resolve_since_inception(
    query_port: CalendarQueryPort,
    as_of_date: date,
) -> PeriodContext:
    """Resolve earliest recorded warehouse/calendar date through ``as_of_date``."""
    row = query_port.fetch_one(
        """
        SELECT MIN("Date") AS s_date, MAX("Date") AS e_date, MAX("Financial_Year") AS fy
        FROM silver.dim_calendar
        WHERE NOT COALESCE("Is_Future_Date", FALSE);
        """
    )
    if row is None or row.get("s_date") is None:
        return empty_context(PeriodPreset.SINCE_INCEPTION, as_of_date)

    s_date = coerce_date(row["s_date"])
    e_date = coerce_date(row["e_date"])
    if gold_has_monthly_dates(query_port):
        g_row = query_port.fetch_one(
            'SELECT MIN("MONTH_START_DATE") AS g_min FROM gold.core_monthly_fact;'
        )
        g_min = coerce_date(g_row["g_min"]) if g_row else None
        if g_min is not None and (s_date is None or g_min > s_date):
            s_date = g_min

    return PeriodContext(
        start_date=s_date,
        end_date=e_date,
        label="Since Inception",
        preset=PeriodPreset.SINCE_INCEPTION,
        financial_year=str(row["fy"]) if row.get("fy") else None,
        as_of_date=as_of_date,
        is_empty=s_date is None or e_date is None,
    )


def _resolve_custom(
    query_port: CalendarQueryPort,
    req: PeriodRequest,
    as_of_date: date,
) -> PeriodContext:
    """Resolve an explicit inclusive custom date window with FY context."""
    assert req.custom_start is not None and req.custom_end is not None
    fy_row = query_port.fetch_one(
        """
        SELECT "Financial_Year" AS fy
        FROM silver.dim_calendar
        WHERE "Date" = ?
        LIMIT 1;
        """,
        (req.custom_end,),
    )
    fy = str(fy_row["fy"]) if fy_row and fy_row.get("fy") else None
    return PeriodContext(
        start_date=req.custom_start,
        end_date=req.custom_end,
        label="Custom Range",
        preset=PeriodPreset.CUSTOM,
        financial_year=fy,
        as_of_date=as_of_date,
        is_empty=False,
    )


def resolve_primary_period(
    query_port: CalendarQueryPort,
    req: PeriodRequest,
    as_of_date: date,
) -> PeriodContext:
    """Dispatch primary window resolution by ``req.preset``."""
    rolling_months: dict[PeriodPreset, int] = {
        PeriodPreset.ROLLING_3M: 3,
        PeriodPreset.ROLLING_6M: 6,
        PeriodPreset.ROLLING_12M: 12,
        PeriodPreset.ROLLING_24M: 24,
        PeriodPreset.ROLLING_36M: 36,
    }
    if req.preset in rolling_months:
        return _resolve_rolling(query_port, req.preset, rolling_months[req.preset], as_of_date)
    if req.preset == PeriodPreset.LATEST_COMPLETE_MONTH:
        return resolve_latest_complete_month(query_port, as_of_date)
    if req.preset == PeriodPreset.CURRENT_MONTH_MTD:
        return _resolve_current_month_mtd(query_port, as_of_date)
    if req.preset == PeriodPreset.SELECTED_MONTH:
        return _resolve_selected_month(query_port, req, as_of_date)
    if req.preset == PeriodPreset.CALENDAR_QUARTER:
        return _resolve_calendar_quarter(query_port, req, as_of_date)
    if req.preset == PeriodPreset.FY_QUARTER:
        return _resolve_fy_quarter(query_port, req, as_of_date)
    if req.preset == PeriodPreset.CALENDAR_YTD:
        return _resolve_calendar_ytd(query_port, as_of_date)
    if req.preset == PeriodPreset.FYTD:
        return _resolve_fytd(query_port, as_of_date)
    if req.preset == PeriodPreset.SELECTED_FY:
        return _resolve_selected_fy(query_port, req, as_of_date)
    if req.preset == PeriodPreset.LAST_COMPLETED_FY:
        return _resolve_last_completed_fy(query_port, as_of_date)
    if req.preset == PeriodPreset.SINCE_INCEPTION:
        return _resolve_since_inception(query_port, as_of_date)
    return _resolve_custom(query_port, req, as_of_date)


__all__ = [
    "coerce_date",
    "coerce_int",
    "empty_context",
    "gold_has_monthly_dates",
    "resolve_as_of_date",
    "resolve_latest_complete_month",
    "resolve_primary_period",
]
