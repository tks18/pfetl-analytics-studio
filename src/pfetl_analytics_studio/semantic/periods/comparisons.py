"""Comparison period window resolution relative to an active ``PeriodContext``."""

from __future__ import annotations

from datetime import date, timedelta

from pfetl_analytics_studio.semantic.periods.models import (
    CalendarQueryPort,
    ComparisonMode,
    ComparisonPeriod,
    PeriodContext,
    PeriodRequest,
)
from pfetl_analytics_studio.semantic.periods.presets import coerce_date, coerce_int


def shift_year_safe(target: date, years: int) -> date:
    """Shift a calendar date by ``years``, clamping Feb 29 to Feb 28 in non-leap years."""
    new_year = target.year + years
    try:
        return target.replace(year=new_year)
    except ValueError:
        return target.replace(year=new_year, day=28)


def _resolve_custom_comparison(
    query_port: CalendarQueryPort,
    req: PeriodRequest,
) -> ComparisonPeriod:
    """Resolve explicit custom comparison boundaries."""
    assert req.custom_comparison_start is not None
    assert req.custom_comparison_end is not None
    fy_row = query_port.fetch_one(
        'SELECT "Financial_Year" AS fy FROM silver.dim_calendar WHERE "Date" = ? LIMIT 1;',
        (req.custom_comparison_end,),
    )
    return ComparisonPeriod(
        mode=ComparisonMode.CUSTOM,
        start_date=req.custom_comparison_start,
        end_date=req.custom_comparison_end,
        label="Custom Comparison",
        financial_year=str(fy_row["fy"]) if fy_row and fy_row.get("fy") else None,
    )


def _resolve_same_period_previous_year(
    query_port: CalendarQueryPort,
    primary_start: date,
    primary_end: date,
) -> ComparisonPeriod:
    """Resolve one-year-shifted equivalent window."""
    comp_start = shift_year_safe(primary_start, -1)
    comp_end = shift_year_safe(primary_end, -1)
    fy_row = query_port.fetch_one(
        'SELECT "Financial_Year" AS fy FROM silver.dim_calendar WHERE "Date" = ? LIMIT 1;',
        (comp_end,),
    )
    if fy_row is None:
        return ComparisonPeriod(
            mode=ComparisonMode.SAME_PERIOD_PREVIOUS_YEAR,
            start_date=None,
            end_date=None,
            label="Prior Year Unavailable",
            is_empty=True,
        )
    return ComparisonPeriod(
        mode=ComparisonMode.SAME_PERIOD_PREVIOUS_YEAR,
        start_date=comp_start,
        end_date=comp_end,
        label="Same Period Previous Year",
        financial_year=str(fy_row["fy"]) if fy_row.get("fy") else None,
    )


def _resolve_fy_start_month(
    query_port: CalendarQueryPort,
    target_fy: str | None,
) -> ComparisonPeriod:
    """Resolve opening month of the primary context's Financial Year."""
    row = (
        query_port.fetch_one(
            """
            SELECT
                MIN("Start_of_Month") AS s_date,
                MIN("End_of_Month") AS e_date
            FROM silver.dim_calendar
            WHERE "Financial_Year" = ?;
            """,
            (target_fy,),
        )
        if target_fy
        else None
    )
    s_date = coerce_date(row.get("s_date")) if row else None
    e_date = coerce_date(row.get("e_date")) if row else None
    if s_date is None or e_date is None:
        return ComparisonPeriod(
            mode=ComparisonMode.FY_START_MONTH,
            start_date=None,
            end_date=None,
            label="FY Start Month Unavailable",
            is_empty=True,
        )
    return ComparisonPeriod(
        mode=ComparisonMode.FY_START_MONTH,
        start_date=s_date,
        end_date=e_date,
        label=f"FY {target_fy} Opening Month",
        financial_year=target_fy,
    )


def _resolve_prior_completed_fy(
    query_port: CalendarQueryPort,
    primary_end: date,
    target_fy: str | None,
) -> ComparisonPeriod:
    """Resolve full completed Financial Year preceding ``target_fy``."""
    prev_fy_row = (
        query_port.fetch_one(
            """
            SELECT "Financial_Year" AS fy, MIN("Date") AS s_date, MAX("Date") AS e_date
            FROM silver.dim_calendar
            WHERE "Date" < ? AND "Financial_Year" <> ? AND "Financial_Year" IS NOT NULL
            GROUP BY "Financial_Year"
            ORDER BY e_date DESC
            LIMIT 1;
            """,
            (primary_end, target_fy),
        )
        if target_fy
        else None
    )
    if prev_fy_row is None or prev_fy_row.get("s_date") is None:
        return ComparisonPeriod(
            mode=ComparisonMode.PRIOR_COMPLETED_FY,
            start_date=None,
            end_date=None,
            label="Prior FY Unavailable",
            is_empty=True,
        )
    fy_lbl = str(prev_fy_row["fy"])
    return ComparisonPeriod(
        mode=ComparisonMode.PRIOR_COMPLETED_FY,
        start_date=coerce_date(prev_fy_row["s_date"]),
        end_date=coerce_date(prev_fy_row["e_date"]),
        label=f"Prior FY {fy_lbl}",
        financial_year=fy_lbl,
    )


def _resolve_previous_period(
    query_port: CalendarQueryPort,
    primary_start: date,
    primary_end: date,
) -> ComparisonPeriod:
    """Resolve preceding month-aligned or day-aligned equivalent window."""
    bounds_check = query_port.fetch_one(
        """
        SELECT
            MIN("Start_of_Month") AS first_m_start,
            MAX("End_of_Month") AS last_m_end,
            COUNT(DISTINCT "Start_of_Month") AS month_count
        FROM silver.dim_calendar
        WHERE "Date" BETWEEN ? AND ?;
        """,
        (primary_start, primary_end),
    )
    if (
        bounds_check
        and coerce_date(bounds_check["first_m_start"]) == primary_start
        and coerce_date(bounds_check["last_m_end"]) == primary_end
    ):
        m_count = coerce_int(bounds_check["month_count"]) or 0
        if m_count > 0:
            prior_rows = query_port.fetch_all(
                """
                SELECT DISTINCT
                    "Start_of_Month" AS s_date,
                    "End_of_Month" AS e_date,
                    "Financial_Year" AS fy
                FROM silver.dim_calendar
                WHERE "End_of_Month" < ?
                ORDER BY "Start_of_Month" DESC
                LIMIT ?;
                """,
                (primary_start, m_count),
            )
            if len(prior_rows) == m_count:
                return ComparisonPeriod(
                    mode=ComparisonMode.PREVIOUS_PERIOD,
                    start_date=coerce_date(prior_rows[-1]["s_date"]),
                    end_date=coerce_date(prior_rows[0]["e_date"]),
                    label="Previous Equivalent Period",
                    financial_year=str(prior_rows[0]["fy"]) if prior_rows[0].get("fy") else None,
                )
        return ComparisonPeriod(
            mode=ComparisonMode.PREVIOUS_PERIOD,
            start_date=None,
            end_date=None,
            label="Previous Period Unavailable",
            is_empty=True,
        )

    span_days = (primary_end - primary_start).days
    comp_end = primary_start - timedelta(days=1)
    comp_start = comp_end - timedelta(days=span_days)
    fy_row = query_port.fetch_one(
        'SELECT "Financial_Year" AS fy FROM silver.dim_calendar WHERE "Date" = ? LIMIT 1;',
        (comp_end,),
    )
    return ComparisonPeriod(
        mode=ComparisonMode.PREVIOUS_PERIOD,
        start_date=comp_start,
        end_date=comp_end,
        label="Previous Equivalent Period",
        financial_year=str(fy_row["fy"]) if fy_row and fy_row.get("fy") else None,
        is_empty=fy_row is None,
    )


def resolve_comparison_period(
    query_port: CalendarQueryPort,
    req: PeriodRequest,
    primary: PeriodContext,
) -> ComparisonPeriod:
    """Compute comparison boundaries relative to the resolved primary period."""
    mode = req.comparison_mode
    if mode == ComparisonMode.CUSTOM:
        return _resolve_custom_comparison(query_port, req)

    if primary.is_empty or primary.start_date is None or primary.end_date is None:
        return ComparisonPeriod(
            mode=mode,
            start_date=None,
            end_date=None,
            label="Comparison Unavailable",
            is_empty=True,
        )

    if mode == ComparisonMode.SAME_PERIOD_PREVIOUS_YEAR:
        return _resolve_same_period_previous_year(query_port, primary.start_date, primary.end_date)
    if mode == ComparisonMode.FY_START_MONTH:
        return _resolve_fy_start_month(query_port, primary.financial_year)
    if mode == ComparisonMode.PRIOR_COMPLETED_FY:
        return _resolve_prior_completed_fy(query_port, primary.end_date, primary.financial_year)
    return _resolve_previous_period(query_port, primary.start_date, primary.end_date)


__all__ = [
    "resolve_comparison_period",
    "shift_year_safe",
]
