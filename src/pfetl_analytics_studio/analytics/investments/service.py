"""Investment Analytics service backed strictly by Gold marts & Silver instrument dims.

Owns
----
- `InvestmentAnalytics.portfolio_snapshot(...)`
- `InvestmentAnalytics.allocation(...)`
- `InvestmentAnalytics.instrument_detail(...)`

Does not own
------------
- NiceGUI widgets (`pages/investments.py`, `ui/charts_investments.py`) or PFETL methodology.
"""

from __future__ import annotations

from collections.abc import Callable, Generator, Sequence
from datetime import date
from pathlib import Path
from typing import Any

from pfetl_analytics_studio.analytics.investments.allocation.queries import (
    build_investment_kpis,
    query_allocation,
    query_instrument_detail,
    query_portfolio_header,
    query_portfolio_holdings,
)
from pfetl_analytics_studio.analytics.investments.evidence.queries import (
    query_market_evidence,
    query_trace_lineage,
)
from pfetl_analytics_studio.analytics.investments.lots.queries import (
    query_lot_detail,
    query_lot_rows,
    query_lot_summary_and_kpis,
    resolve_lot_closing_date,
    stream_lot_rows,
)
from pfetl_analytics_studio.analytics.investments.models import (
    AllocationDimension,
    AllocationSnapshot,
    InstrumentDetailSnapshot,
    InvestmentPerformanceSnapshot,
    InvestmentPortfolioSnapshot,
    LotDetailSnapshot,
    LotFilter,
    LotPageSnapshot,
    MarketEvidenceSnapshot,
    RealizedEventFilter,
    RealizedReconciliationSnapshot,
    TradeLineageTrace,
)
from pfetl_analytics_studio.analytics.investments.performance.queries import (
    build_performance_kpis,
    query_portfolio_performance_history,
)
from pfetl_analytics_studio.analytics.investments.realized.queries import (
    build_realized_recon_kpis,
    query_realized_events,
    query_reconciliation_events,
)
from pfetl_analytics_studio.analytics.investments.risk.queries import (
    query_fx_exposure,
)
from pfetl_analytics_studio.analytics.overview import OverviewService
from pfetl_analytics_studio.analytics.shared import (
    as_date,
    as_float,
    enrich_meta_counts,
    reset_catalog_snapshot,
    use_catalog_snapshot,
)
from pfetl_analytics_studio.data import (
    CatalogSnapshot,
    CompatibilityReport,
    DuckDBReader,
    QueryCache,
    RunProvenance,
    WarehouseState,
    build_cache_key,
)
from pfetl_analytics_studio.data.exports import create_temp_export_path, write_rows_csv_file
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.semantic import FilterField, FilterSet, PeriodContext


class InvestmentAnalytics:
    """Read-only analytical query service for the Investments workspace."""

    @classmethod
    def portfolio_snapshot(
        cls,
        profile: PFETLProfile,
        period_context: PeriodContext | None,
        *,
        run_id: str | None = None,
        provenance: RunProvenance | None = None,
        compatibility: CompatibilityReport | None = None,
        catalog_snapshot: CatalogSnapshot | None = None,
        filters: FilterSet | None = None,
        cache: QueryCache | None = None,
    ) -> InvestmentPortfolioSnapshot:
        """Return latest portfolio state, class allocation, and ISIN holdings."""
        currency_id = OverviewService.resolve_currency_id(profile, provenance)
        run_health, has_success = OverviewService.load_run_health(
            profile,
            run_id=run_id,
            provenance=provenance,
            compatibility=compatibility,
        )
        if not has_success:
            return InvestmentPortfolioSnapshot(
                state="no_run",
                currency_id=currency_id,
                period_label=period_context.label if period_context else "",
                run_health=run_health,
                diagnostics=("No completed PFETL run found in Control Plane.",),
            )

        duck_reader = DuckDBReader(profile)
        wh_state = duck_reader.get_state()
        if wh_state == WarehouseState.LOCKED:
            return InvestmentPortfolioSnapshot(
                state="locked",
                currency_id=currency_id,
                period_label=period_context.label if period_context else "",
                run_health=run_health,
                diagnostics=("PFETL pipeline.lock is active on DuckDB.",),
            )
        if (
            wh_state != WarehouseState.AVAILABLE
            or period_context is None
            or period_context.is_empty
        ):
            return InvestmentPortfolioSnapshot(
                state="empty",
                currency_id=currency_id,
                period_label=period_context.label if period_context else "",
                run_health=run_health,
                diagnostics=("DuckDB warehouse or period boundaries are unavailable.",),
            )

        assert period_context.start_date is not None and period_context.end_date is not None
        active_filters = filters or FilterSet()
        eff_run = run_id or (provenance.run_id if provenance else "latest")
        cache_key = build_cache_key(
            profile.profile_id,
            eff_run,
            "investments_portfolio_v1",
            period=period_context,
            filters=active_filters,
        )
        if cache is not None:
            cached = cache.get(cache_key)
            if isinstance(cached, InvestmentPortfolioSnapshot):
                return cached

        start_dt = period_context.start_date
        end_dt = period_context.end_date

        comp = period_context.comparison
        prior_header: dict[str, Any] | None = None
        comp_label = "vs Prior"
        holdings_available = False
        with duck_reader.session() as session_reader:
            tok = use_catalog_snapshot(catalog_snapshot)
            try:
                holdings_available = session_reader.table_exists(
                    "gold", "investment_portfolio_summary"
                )
                header = query_portfolio_header(session_reader, start_dt, end_dt)
                if comp is not None and not comp.is_empty and comp.start_date and comp.end_date:
                    prior_header = query_portfolio_header(
                        session_reader, comp.start_date, comp.end_date
                    )
                    comp_label = f"vs {comp.label}"
                holdings = query_portfolio_holdings(
                    session_reader, start_dt, end_dt, filters=active_filters
                )
                class_alloc = query_allocation(
                    session_reader,
                    AllocationDimension.CLASS,
                    start_dt,
                    end_dt,
                    filters=active_filters,
                )
                run_health = enrich_meta_counts(session_reader, run_health)
            finally:
                reset_catalog_snapshot(tok)

        is_filtered = bool(active_filters.filters)
        if header is None and not holdings and not (is_filtered and holdings_available):
            return InvestmentPortfolioSnapshot(
                state="empty",
                currency_id=currency_id,
                period_label=period_context.label,
                run_health=run_health,
                diagnostics=("No investment portfolio rows match the active period.",),
            )

        as_of = (
            (holdings[0].closing_date if (is_filtered and holdings) else None)
            or (as_date(header.get("Closing_Date")) if header else None)
            or (holdings[0].closing_date if holdings else None)
        )
        auth_xirr: float | None = None
        auth_bm_xirr: float | None = None
        auth_act_ret: float | None = None
        single_class_filter = (
            is_filtered
            and len(active_filters.filters) == 1
            and active_filters.filters[0].field == FilterField.INSTRUMENT_CLASS
        )
        if single_class_filter and len(class_alloc) == 1:
            if as_of is None or class_alloc[0].closing_date == as_of:
                auth_xirr = class_alloc[0].xirr
                auth_bm_xirr = class_alloc[0].bm_xirr
                auth_act_ret = class_alloc[0].active_return

        h_dict = header or {}
        snap = InvestmentPortfolioSnapshot(
            state="ready",
            currency_id=currency_id,
            as_of_date=as_of,
            period_label=period_context.label,
            kpis=build_investment_kpis(
                header,
                holdings,
                prior_header=prior_header,
                comp_label=comp_label,
                is_filtered=is_filtered,
                holdings_available=holdings_available,
                authoritative_xirr=auth_xirr,
                authoritative_bm_xirr=auth_bm_xirr,
                authoritative_active_return=auth_act_ret,
            ),
            holdings=holdings,
            class_allocation=class_alloc,
            total_invested=(
                sum(r.book_value for r in holdings)
                if is_filtered
                else (as_float(h_dict.get("Total_Invested_Value")) or 0.0)
            ),
            total_current=(
                sum(r.market_value for r in holdings)
                if is_filtered
                else (as_float(h_dict.get("Total_Current_Value")) or 0.0)
            ),
            unrealized_pl=(
                sum(r.unrealized_pnl for r in holdings)
                if is_filtered
                else (as_float(h_dict.get("Unrealized_PL")) or 0.0)
            ),
            ltcg_tax_if_sold=None if is_filtered else as_float(h_dict.get("LTCG_Tax_If_Sold")),
            stcg_tax_if_sold=None if is_filtered else as_float(h_dict.get("STCG_Tax_If_Sold")),
            total_tax_if_sold=None if is_filtered else as_float(h_dict.get("Total_Tax_If_Sold")),
            ltcg_maturing_30d=as_float(h_dict.get("LTCG_Maturing_30D")),
            ltcg_maturing_90d=as_float(h_dict.get("LTCG_Maturing_90D")),
            ltcg_maturing_180d=as_float(h_dict.get("LTCG_Maturing_180D")),
            ltcg_maturing_365d=as_float(h_dict.get("LTCG_Maturing_365D")),
            ltcg_mature_value=as_float(h_dict.get("LTCG_Mature_Value")),
            run_health=run_health,
        )
        if cache is not None:
            cache.set(cache_key, snap)
        return snap

    @classmethod
    def allocation(
        cls,
        profile: PFETLProfile,
        dimension: AllocationDimension,
        period_context: PeriodContext | None,
        *,
        run_id: str | None = None,
        provenance: RunProvenance | None = None,
        catalog_snapshot: CatalogSnapshot | None = None,
        filters: FilterSet | None = None,
        cache: QueryCache | None = None,
    ) -> AllocationSnapshot:
        """Query one of the 9 whitelisted Gold investment allocation marts."""
        currency_id = OverviewService.resolve_currency_id(profile, provenance)
        duck_reader = DuckDBReader(profile)
        if (
            duck_reader.get_state() != WarehouseState.AVAILABLE
            or period_context is None
            or period_context.is_empty
        ):
            return AllocationSnapshot(
                state="empty",
                dimension=dimension,
                currency_id=currency_id,
                period_label=period_context.label if period_context else "",
            )
        assert period_context.start_date is not None and period_context.end_date is not None
        active_filters = filters or FilterSet()
        eff_run = run_id or (provenance.run_id if provenance else "latest")
        cache_key = build_cache_key(
            profile.profile_id,
            eff_run,
            f"investments_alloc_{dimension.value}_v1",
            period=period_context,
            filters=active_filters,
        )
        if cache is not None:
            cached = cache.get(cache_key)
            if isinstance(cached, AllocationSnapshot):
                return cached

        with duck_reader.session() as session_reader:
            tok = use_catalog_snapshot(catalog_snapshot)
            try:
                rows = query_allocation(
                    session_reader,
                    dimension,
                    period_context.start_date,
                    period_context.end_date,
                    filters=active_filters,
                )
            finally:
                reset_catalog_snapshot(tok)

        snap = AllocationSnapshot(
            state="ready" if rows else "empty",
            dimension=dimension,
            currency_id=currency_id,
            as_of_date=rows[0].closing_date if rows else None,
            period_label=period_context.label,
            rows=rows,
        )
        if cache is not None:
            cache.set(cache_key, snap)
        return snap

    @classmethod
    def instrument_detail(
        cls,
        profile: PFETLProfile,
        isin: str,
        period_context: PeriodContext | None,
        *,
        catalog_snapshot: CatalogSnapshot | None = None,
    ) -> InstrumentDetailSnapshot | None:
        """Fetch `silver.dim_instrument_master` metadata and monthly history for one ISIN."""
        duck_reader = DuckDBReader(profile)
        if (
            duck_reader.get_state() != WarehouseState.AVAILABLE
            or period_context is None
            or period_context.is_empty
        ):
            return None
        assert period_context.start_date is not None and period_context.end_date is not None
        with duck_reader.session() as session_reader:
            tok = use_catalog_snapshot(catalog_snapshot)
            try:
                return query_instrument_detail(
                    session_reader,
                    isin,
                    period_context.start_date,
                    period_context.end_date,
                )
            finally:
                reset_catalog_snapshot(tok)

    @classmethod
    def performance(
        cls,
        profile: PFETLProfile,
        dimension: AllocationDimension,
        period_context: PeriodContext | None,
        *,
        run_id: str | None = None,
        provenance: RunProvenance | None = None,
        catalog_snapshot: CatalogSnapshot | None = None,
        filters: FilterSet | None = None,
        cache: QueryCache | None = None,
    ) -> InvestmentPerformanceSnapshot:
        """Return portfolio performance history, benchmark, FX exposure, and concentration."""
        currency_id = OverviewService.resolve_currency_id(profile, provenance)
        _, has_success = OverviewService.load_run_health(
            profile,
            run_id=run_id,
            provenance=provenance,
            compatibility=None,
        )
        if not has_success:
            return InvestmentPerformanceSnapshot(
                state="no_run",
                currency_id=currency_id,
                period_label=period_context.label if period_context else "",
                dimension=dimension,
                diagnostics=("No completed PFETL run found in Control Plane.",),
            )
        duck_reader = DuckDBReader(profile)
        if duck_reader.get_state() == WarehouseState.LOCKED:
            return InvestmentPerformanceSnapshot(
                state="locked",
                currency_id=currency_id,
                period_label=period_context.label if period_context else "",
                dimension=dimension,
                diagnostics=("PFETL pipeline.lock is active on DuckDB.",),
            )
        if period_context is None or period_context.is_empty:
            return InvestmentPerformanceSnapshot(
                state="empty",
                currency_id=currency_id,
                dimension=dimension,
                diagnostics=("No active period selected.",),
            )
        assert period_context.start_date is not None and period_context.end_date is not None
        active_run_id = run_id or (provenance.run_id if provenance else "unknown")

        def _execute() -> InvestmentPerformanceSnapshot:
            assert period_context.start_date is not None and period_context.end_date is not None
            with duck_reader.session() as session_reader:
                tok = use_catalog_snapshot(catalog_snapshot)
                try:
                    header = query_portfolio_header(
                        session_reader, period_context.start_date, period_context.end_date
                    )
                    comp = period_context.comparison
                    prior_header = (
                        query_portfolio_header(
                            session_reader,
                            comp.start_date,
                            comp.end_date,
                        )
                        if comp is not None
                        and not comp.is_empty
                        and comp.start_date is not None
                        and comp.end_date is not None
                        else None
                    )
                    history, concentration = query_portfolio_performance_history(
                        session_reader,
                        period_context.start_date,
                        period_context.end_date,
                    )
                    seg_rows = query_allocation(
                        session_reader,
                        dimension,
                        period_context.start_date,
                        period_context.end_date,
                        filters=filters,
                    )
                    isin_perf_rows = (
                        seg_rows
                        if dimension == AllocationDimension.ISIN
                        else query_allocation(
                            session_reader,
                            AllocationDimension.ISIN,
                            period_context.start_date,
                            period_context.end_date,
                            filters=filters,
                        )
                    )
                    fx_country = query_fx_exposure(
                        session_reader,
                        "investment_by_country",
                        "COUNTRY",
                        period_context.end_date,
                    )
                    fx_currency = query_fx_exposure(
                        session_reader,
                        "investment_by_currency",
                        "CURRENCY_ID",
                        period_context.end_date,
                    )
                finally:
                    reset_catalog_snapshot(tok)

            as_of = (
                (as_date(header.get("Closing_Date")) if header else None)
                or (seg_rows[0].closing_date if seg_rows else None)
                or (history[-1].closing_date if history else None)
            )
            kpis = build_performance_kpis(
                header, concentration, isin_rows=isin_perf_rows, prior_header=prior_header
            )
            return InvestmentPerformanceSnapshot(
                state="ready" if (header or history or seg_rows) else "empty",
                currency_id=currency_id,
                as_of_date=as_of,
                period_label=period_context.label,
                dimension=dimension,
                kpis=kpis,
                history=history,
                concentration=concentration,
                segment_rows=seg_rows,
                isin_perf_rows=isin_perf_rows,
                fx_country_rows=fx_country,
                fx_currency_rows=fx_currency,
            )

        key = build_cache_key(
            "inv_performance",
            profile.profile_id,
            active_run_id,
            period_context,
            filters,
            {"dimension": dimension.value},
        )
        if cache is not None:
            cached = cache.get(key)
            if isinstance(cached, InvestmentPerformanceSnapshot):
                return cached
        snap = _execute()
        if cache is not None:
            cache.set(key, snap)
        return snap

    @classmethod
    def lot_rows(
        cls,
        profile: PFETLProfile,
        lot_filter: LotFilter,
        period_context: PeriodContext | None = None,
        *,
        limit: int = 25,
        offset: int = 0,
        run_id: str | None = None,
        provenance: RunProvenance | None = None,
        catalog_snapshot: CatalogSnapshot | None = None,
        cache: QueryCache | None = None,
    ) -> LotPageSnapshot:
        """Return paginated `silver.fact_investment_lot_analytics` rows and KPIs."""
        currency_id = OverviewService.resolve_currency_id(profile, provenance)
        _, has_success = OverviewService.load_run_health(
            profile,
            run_id=run_id,
            provenance=provenance,
            compatibility=None,
        )
        if not has_success:
            return LotPageSnapshot(
                state="no_run",
                currency_id=currency_id,
                diagnostics=("No completed PFETL run found in Control Plane.",),
            )
        duck_reader = DuckDBReader(profile)
        if duck_reader.get_state() == WarehouseState.LOCKED:
            return LotPageSnapshot(
                state="locked",
                currency_id=currency_id,
                diagnostics=("PFETL pipeline.lock is active on DuckDB.",),
            )
        end_bound = period_context.end_date if period_context else None
        active_run_id = run_id or (provenance.run_id if provenance else "unknown")

        def _execute() -> LotPageSnapshot:
            with duck_reader.session() as session_reader:
                tok = use_catalog_snapshot(catalog_snapshot)
                try:
                    resolved_dt, nearest = resolve_lot_closing_date(
                        session_reader, lot_filter.closing_date, end_bound
                    )
                    if resolved_dt is None:
                        return LotPageSnapshot(
                            state="empty",
                            currency_id=currency_id,
                            nearest_dates=nearest,
                            diagnostics=("No lot snapshots exist for the requested closing date.",),
                        )
                    prior_summary = None
                    comp = period_context.comparison if period_context else None
                    if comp is not None and not comp.is_empty and comp.end_date is not None:
                        prior_dt, _ = resolve_lot_closing_date(session_reader, None, comp.end_date)
                        if prior_dt is not None:
                            prior_summary, _ = query_lot_summary_and_kpis(
                                session_reader, lot_filter, prior_dt
                            )
                    summary, kpis = query_lot_summary_and_kpis(
                        session_reader, lot_filter, resolved_dt, prior_summary=prior_summary
                    )
                    total, rows = query_lot_rows(
                        session_reader,
                        lot_filter,
                        resolved_dt,
                        limit=limit,
                        offset=offset,
                    )
                    _, chart_rows = query_lot_rows(
                        session_reader,
                        lot_filter,
                        resolved_dt,
                        limit=500,
                        offset=0,
                    )
                finally:
                    reset_catalog_snapshot(tok)

            return LotPageSnapshot(
                state="ready" if total > 0 else "empty",
                currency_id=currency_id,
                closing_date=resolved_dt,
                total_count=total,
                kpis=kpis,
                summary=summary,
                rows=rows,
                chart_rows=chart_rows,
            )

        if cache is None:
            return _execute()
        key = build_cache_key(
            "inv_lots",
            profile.profile_id,
            active_run_id,
            period_context,
            None,
            {
                "filter": lot_filter.model_dump(mode="json"),
                "limit": limit,
                "offset": offset,
            },
        )
        cached = cache.get(key)
        if isinstance(cached, LotPageSnapshot):
            return cached
        snap = _execute()
        cache.set(key, snap)
        return snap

    @classmethod
    def export_lots_csv_file(
        cls,
        profile: PFETLProfile,
        lot_filter: LotFilter,
        period_context: PeriodContext | None = None,
        *,
        columns: Sequence[str],
        row_formatter: Callable[[Sequence[Any], str], Sequence[Sequence[Any]]],
        target_path: Path | None = None,
        provenance: RunProvenance | None = None,
        catalog_snapshot: CatalogSnapshot | None = None,
        chunk_size: int = 2000,
    ) -> tuple[Path, int]:
        """Stream all matching Silver investment lots directly to a temporary CSV file."""
        out_path = target_path or create_temp_export_path(
            "investment_lots.csv", default_stem="investment_lots"
        )
        currency_id = OverviewService.resolve_currency_id(profile, provenance)
        duck_reader = DuckDBReader(profile)
        if duck_reader.get_state() != WarehouseState.AVAILABLE:
            write_rows_csv_file(columns, [], out_path)
            return out_path, 0

        end_bound = period_context.end_date if period_context else None
        with duck_reader.session() as session_reader:
            tok = use_catalog_snapshot(catalog_snapshot)
            try:
                resolved_dt, _ = resolve_lot_closing_date(
                    session_reader, lot_filter.closing_date, end_bound
                )
                if resolved_dt is None:
                    write_rows_csv_file(columns, [], out_path)
                    return out_path, 0

                def _iter_formatted() -> Generator[Sequence[Sequence[Any]]]:
                    for chunk in stream_lot_rows(
                        session_reader, lot_filter, resolved_dt, chunk_size=chunk_size
                    ):
                        yield row_formatter(chunk, currency_id)

                count = write_rows_csv_file(columns, _iter_formatted(), out_path)
                return out_path, count
            finally:
                reset_catalog_snapshot(tok)

    @classmethod
    def lot_detail(
        cls,
        profile: PFETLProfile,
        lot_id: str,
        closing_date: date,
        *,
        catalog_snapshot: CatalogSnapshot | None = None,
    ) -> LotDetailSnapshot | None:
        """Fetch all 88 columns for one `(Lot_ID, Closing_Date)` snapshot."""
        duck_reader = DuckDBReader(profile)
        if duck_reader.get_state() != WarehouseState.AVAILABLE:
            return None
        with duck_reader.session() as session_reader:
            tok = use_catalog_snapshot(catalog_snapshot)
            try:
                return query_lot_detail(session_reader, lot_id, closing_date)
            finally:
                reset_catalog_snapshot(tok)

    @classmethod
    def realized_and_reconciliation(
        cls,
        profile: PFETLProfile,
        realized_filter: RealizedEventFilter | None = None,
        *,
        period_context: PeriodContext | None = None,
        recon_search: str | None = None,
        run_id: str | None = None,
        provenance: RunProvenance | None = None,
        catalog_snapshot: CatalogSnapshot | None = None,
        cache: QueryCache | None = None,
    ) -> RealizedReconciliationSnapshot:
        """Return FIFO realized events and broker reconciliation evidence."""
        currency_id = OverviewService.resolve_currency_id(profile, provenance)
        _, has_success = OverviewService.load_run_health(
            profile,
            run_id=run_id,
            provenance=provenance,
            compatibility=None,
        )
        if not has_success:
            return RealizedReconciliationSnapshot(
                state="no_run",
                currency_id=currency_id,
                diagnostics=("No completed PFETL run found in Control Plane.",),
            )
        duck_reader = DuckDBReader(profile)
        if duck_reader.get_state() == WarehouseState.LOCKED:
            return RealizedReconciliationSnapshot(
                state="locked",
                currency_id=currency_id,
                diagnostics=("PFETL pipeline.lock is active on DuckDB.",),
            )
        rf = realized_filter or RealizedEventFilter()
        active_run_id = run_id or (provenance.run_id if provenance else "unknown")

        def _execute() -> RealizedReconciliationSnapshot:
            with duck_reader.session() as session_reader:
                tok = use_catalog_snapshot(catalog_snapshot)
                try:
                    realized_rows, avail_fys = query_realized_events(session_reader, rf)
                    if (
                        period_context is not None
                        and not period_context.is_empty
                        and period_context.start_date is not None
                        and period_context.end_date is not None
                        and not rf.fy
                    ):
                        s_dt = period_context.start_date
                        e_dt = period_context.end_date
                        realized_rows = tuple(
                            r
                            for r in realized_rows
                            if r.disposal_date is not None and s_dt <= r.disposal_date <= e_dt
                        )
                    recon_groups, recon_events = query_reconciliation_events(
                        session_reader, recon_search
                    )
                finally:
                    reset_catalog_snapshot(tok)
            kpis = build_realized_recon_kpis(realized_rows, recon_groups, recon_events)
            return RealizedReconciliationSnapshot(
                state="ready" if (realized_rows or recon_events) else "empty",
                currency_id=currency_id,
                kpis=kpis,
                realized_rows=realized_rows,
                reconciliation_rows=recon_events,
                reconciliation_groups=recon_groups,
                available_fys=avail_fys,
            )

        if cache is None:
            return _execute()
        key = build_cache_key(
            "inv_realized_recon",
            profile.profile_id,
            active_run_id,
            period_context,
            None,
            {"filter": rf.model_dump(mode="json"), "recon_search": recon_search or ""},
        )
        cached = cache.get(key)
        if isinstance(cached, RealizedReconciliationSnapshot):
            return cached
        snap = _execute()
        cache.set(key, snap)
        return snap

    @classmethod
    def trace_lineage(
        cls,
        profile: PFETLProfile,
        realized_event_id: str,
        *,
        catalog_snapshot: CatalogSnapshot | None = None,
    ) -> TradeLineageTrace | None:
        """Trace exact IDs: Realized Event -> Sale -> Lot -> Purchase."""
        duck_reader = DuckDBReader(profile)
        if duck_reader.get_state() != WarehouseState.AVAILABLE:
            return None
        with duck_reader.session() as session_reader:
            tok = use_catalog_snapshot(catalog_snapshot)
            try:
                return query_trace_lineage(session_reader, realized_event_id)
            finally:
                reset_catalog_snapshot(tok)

    @classmethod
    def market_evidence(
        cls,
        profile: PFETLProfile,
        period_context: PeriodContext | None,
        *,
        isin: str | None = None,
        benchmark_id: str | None = None,
        currency_id: str | None = None,
        run_id: str | None = None,
        provenance: RunProvenance | None = None,
        catalog_snapshot: CatalogSnapshot | None = None,
        cache: QueryCache | None = None,
    ) -> MarketEvidenceSnapshot:
        """Return Market, Benchmark & FX observations with provenance markers."""
        base_cur = OverviewService.resolve_currency_id(profile, provenance)
        _, has_success = OverviewService.load_run_health(
            profile,
            run_id=run_id,
            provenance=provenance,
            compatibility=None,
        )
        if not has_success:
            return MarketEvidenceSnapshot(
                state="no_run",
                currency_id=base_cur,
                diagnostics=("No completed PFETL run found in Control Plane.",),
            )
        duck_reader = DuckDBReader(profile)
        if duck_reader.get_state() == WarehouseState.LOCKED:
            return MarketEvidenceSnapshot(
                state="locked",
                currency_id=base_cur,
                diagnostics=("PFETL pipeline.lock is active on DuckDB.",),
            )
        if period_context is None or period_context.is_empty:
            return MarketEvidenceSnapshot(
                state="empty",
                currency_id=base_cur,
                diagnostics=("No active period selected.",),
            )
        assert period_context.start_date is not None and period_context.end_date is not None
        active_run_id = run_id or (provenance.run_id if provenance else "unknown")

        def _execute() -> MarketEvidenceSnapshot:
            assert period_context.start_date is not None and period_context.end_date is not None
            with duck_reader.session() as session_reader:
                tok = use_catalog_snapshot(catalog_snapshot)
                try:
                    snap = query_market_evidence(
                        session_reader,
                        isin=isin,
                        benchmark_id=benchmark_id,
                        currency_id=currency_id,
                        start_date=period_context.start_date,
                        end_date=period_context.end_date,
                    )
                finally:
                    reset_catalog_snapshot(tok)
            return snap.model_copy(update={"currency_id": base_cur})

        if cache is None:
            return _execute()
        key = build_cache_key(
            "inv_market_evidence",
            profile.profile_id,
            active_run_id,
            period_context,
            None,
            {
                "isin": isin or "",
                "benchmark_id": benchmark_id or "",
                "currency_id": currency_id or "",
            },
        )
        cached = cache.get(key)
        if isinstance(cached, MarketEvidenceSnapshot):
            return cached
        snap = _execute()
        cache.set(key, snap)
        return snap
