"""Canonical period and comparison resolver backed by ``silver.dim_calendar``."""

from __future__ import annotations

from datetime import date

from pfetl_analytics_studio.semantic.periods.comparisons import resolve_comparison_period
from pfetl_analytics_studio.semantic.periods.formatting import preset_display_name
from pfetl_analytics_studio.semantic.periods.models import (
    CalendarQueryPort,
    ComparisonMode,
    PeriodCatalogOptions,
    PeriodContext,
    PeriodRequest,
)
from pfetl_analytics_studio.semantic.periods.presets import (
    coerce_date,
    coerce_int,
    gold_has_monthly_dates,
    resolve_as_of_date,
    resolve_latest_complete_month,
    resolve_primary_period,
)


class PeriodResolver:
    """Resolves ``PeriodRequest`` presets against ``silver.dim_calendar`` and Gold boundaries."""

    def __init__(self, query_port: CalendarQueryPort) -> None:
        """Initialize resolver with a read-only SQL query executor.

        Parameters
        ----------
        query_port : CalendarQueryPort
            Read-only database gateway supporting ``fetch_one``, ``fetch_all``, and ``table_exists``.
        """
        self.query_port = query_port

    def resolve(self, request: PeriodRequest | None = None) -> PeriodContext:
        """Resolve a ``PeriodRequest`` into concrete start/end dates and optional comparison.

        Parameters
        ----------
        request : PeriodRequest | None, optional
            Requested preset, parameters, and comparison mode; defaults to
            ``PeriodPreset.LATEST_COMPLETE_MONTH``.

        Returns
        -------
        PeriodContext
            Resolved immutable date range and display metadata.
        """
        req = request if request is not None else PeriodRequest()
        if not self.query_port.table_exists("silver", "dim_calendar"):
            return PeriodContext(
                start_date=None,
                end_date=None,
                label=preset_display_name(req.preset),
                preset=req.preset,
                is_empty=True,
            )

        as_of_date = resolve_as_of_date(self.query_port)
        if as_of_date is None:
            return PeriodContext(
                start_date=None,
                end_date=None,
                label=preset_display_name(req.preset),
                preset=req.preset,
                is_empty=True,
            )

        ctx = resolve_primary_period(self.query_port, req, as_of_date)
        if req.comparison_mode != ComparisonMode.NONE:
            comp = resolve_comparison_period(self.query_port, req, ctx)
            return ctx.model_copy(update={"comparison": comp})
        return ctx

    def list_available_options(self) -> PeriodCatalogOptions:
        """Enumerate valid months, quarters, FYs, and date bounds from ``silver.dim_calendar``.

        Returns
        -------
        PeriodCatalogOptions
            Descending selectable options and safe initial defaults for UI controls.
        """
        if not self.query_port.table_exists("silver", "dim_calendar"):
            return PeriodCatalogOptions()

        as_of_date = resolve_as_of_date(self.query_port)
        if as_of_date is None:
            return PeriodCatalogOptions()

        gold_months: set[date] = set()
        if gold_has_monthly_dates(self.query_port):
            g_rows = self.query_port.fetch_all(
                'SELECT DISTINCT "MONTH_START_DATE" AS m_start FROM gold.core_monthly_fact;'
            )
            for row in g_rows:
                parsed = coerce_date(row.get("m_start"))
                if parsed is not None:
                    gold_months.add(parsed)

        bounds_row = self.query_port.fetch_one(
            """
            SELECT MIN("Date") AS min_d, MAX("Date") AS max_d
            FROM silver.dim_calendar
            WHERE NOT COALESCE("Is_Future_Date", FALSE);
            """
        )
        min_date = coerce_date(bounds_row["min_d"]) if bounds_row else None
        max_date = coerce_date(bounds_row["max_d"]) if bounds_row else as_of_date

        month_rows = self.query_port.fetch_all(
            """
            SELECT DISTINCT
                "Start_of_Month" AS s_date,
                "Year" AS yr,
                "Month" AS mo,
                "Month_Year" AS m_label
            FROM silver.dim_calendar
            WHERE "Start_of_Month" <= ?
            ORDER BY "Start_of_Month" DESC;
            """,
            (as_of_date,),
        )
        months: list[tuple[str, str]] = []
        for row in month_rows:
            yr = coerce_int(row.get("yr"))
            mo = coerce_int(row.get("mo"))
            if yr is None or mo is None:
                continue
            ym_key = f"{yr:04d}-{mo:02d}"
            base_lbl = str(row.get("m_label") or ym_key)
            s_dt = coerce_date(row.get("s_date"))
            if gold_months and s_dt is not None and s_dt not in gold_months:
                display = f"{base_lbl} ({ym_key}, Partial)"
            else:
                display = f"{base_lbl} ({ym_key})"
            months.append((ym_key, display))

        fy_rows = self.query_port.fetch_all(
            """
            SELECT "Financial_Year" AS fy, MAX("Date") AS max_d
            FROM silver.dim_calendar
            WHERE "Date" <= ? AND "Financial_Year" IS NOT NULL
            GROUP BY "Financial_Year"
            ORDER BY max_d DESC;
            """,
            (as_of_date,),
        )
        fys = tuple(str(r["fy"]) for r in fy_rows if r.get("fy"))

        cq_rows = self.query_port.fetch_all(
            """
            SELECT "Quarter_Year" AS q, MAX("Date") AS max_d
            FROM silver.dim_calendar
            WHERE "Date" <= ? AND "Quarter_Year" IS NOT NULL
            GROUP BY "Quarter_Year"
            ORDER BY max_d DESC;
            """,
            (as_of_date,),
        )
        cqs = tuple(str(r["q"]) for r in cq_rows if r.get("q"))

        fq_rows = self.query_port.fetch_all(
            """
            SELECT "FY_Quarter_Year" AS q, MAX("Date") AS max_d
            FROM silver.dim_calendar
            WHERE "Date" <= ? AND "FY_Quarter_Year" IS NOT NULL
            GROUP BY "FY_Quarter_Year"
            ORDER BY max_d DESC;
            """,
            (as_of_date,),
        )
        fqs = tuple(str(r["q"]) for r in fq_rows if r.get("q"))

        latest_complete = resolve_latest_complete_month(self.query_port, as_of_date)
        default_ym = (
            f"{latest_complete.start_date.year:04d}-{latest_complete.start_date.month:02d}"
            if latest_complete.start_date is not None
            else (months[0][0] if months else None)
        )
        return PeriodCatalogOptions(
            months=tuple(months),
            financial_years=fys,
            calendar_quarters=cqs,
            fy_quarters=fqs,
            min_date=min_date,
            max_date=max_date,
            default_selected_month=default_ym,
            default_financial_year=latest_complete.financial_year or (fys[0] if fys else None),
            default_calendar_quarter=cqs[0] if cqs else None,
            default_fy_quarter=fqs[0] if fqs else None,
            default_custom_start=latest_complete.start_date or min_date,
            default_custom_end=latest_complete.end_date or max_date,
        )


__all__ = ["PeriodResolver"]
