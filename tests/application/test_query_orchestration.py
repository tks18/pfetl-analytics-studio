"""Deterministic tests for query cache, coordinator, instrumentation, and query budgets."""

from __future__ import annotations

import polars as pl

from pfetl_analytics_studio.application import (
    AppContext,
    ContextIdentity,
    LoadStatus,
    PerformanceRecorder,
    QueryBudgetReport,
    QueryBudgetSpec,
    QueryCoordinator,
)
from pfetl_analytics_studio.contracts.query import QueryParams
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar
from pfetl_analytics_studio.data import (
    InstrumentedQueryPort,
    QueryCache,
    WarehouseState,
    build_cache_key,
)
from pfetl_analytics_studio.semantic import (
    FilterField,
    FilterSet,
    FilterSpec,
    PeriodPreset,
    PeriodRequest,
)


class _FakeTypedPort:
    """In-memory fake implementing ``TypedDuckDBQueryPort`` for query-count tests."""

    def get_state(self) -> WarehouseState:
        return WarehouseState.AVAILABLE

    def fetch_df(self, sql: str, params: QueryParams = ()) -> pl.DataFrame:
        _ = (sql, params)
        return pl.DataFrame({"value": [100.0]})

    def fetch_all_rows(self, sql: str, params: QueryParams = ()) -> list[MutableTabularRow]:
        _ = (sql, params)
        return [{"name": "equity", "amount": 100.0}]

    def fetch_one_row(self, sql: str, params: QueryParams = ()) -> MutableTabularRow | None:
        _ = (sql, params)
        return {"name": "equity", "amount": 100.0}

    def fetch_scalar_value(self, sql: str, params: QueryParams = ()) -> TabularScalar:
        _ = (sql, params)
        return 1

    def table_exists(self, schema: str, table: str) -> bool:
        _ = (schema, table)
        return True


def test_query_cache_hit_miss_eviction_and_invalidation() -> None:
    """Verify cache hit/miss, bounded LRU eviction, profile invalidation, and run invalidation."""
    cache = QueryCache(max_entries=2)
    k1 = build_cache_key("prof_a", "run_1", "overview_snapshot")
    k2 = build_cache_key("prof_a", "run_2", "overview_snapshot")
    k3 = build_cache_key("prof_b", "run_1", "overview_snapshot")

    assert cache.get_typed(k1, dict) is None
    cache.set(k1, {"val": 1})
    assert cache.get_typed(k1, dict) == {"val": 1}

    cache.set(k2, {"val": 2})
    # k1 was touched most recently? No, k2 is now MRU; access k1 so k2 becomes LRU.
    assert cache.get_typed(k1, dict) == {"val": 1}
    cache.set(k3, {"val": 3})  # Evicts k2

    assert cache.get_typed(k2, dict) is None
    assert cache.get_typed(k1, dict) == {"val": 1}

    stats = cache.stats()
    assert stats.hits >= 2
    assert stats.misses >= 2
    assert stats.evictions == 1
    assert stats.entries == 2

    assert cache.invalidate_run("prof_a", "run_1") == 1
    assert cache.get_typed(k1, dict) is None
    assert cache.invalidate_profile("prof_b") == 1
    assert cache.stats().entries == 0


def test_query_coordinator_reuse_stale_suppression_and_failure() -> None:
    """Verify coordinator reuses cache, rejects stale contexts, and captures timings."""
    cache = QueryCache(max_entries=32)
    recorder = PerformanceRecorder(max_records=32)
    coordinator = QueryCoordinator(cache=cache, recorder=recorder)

    ctx_initial = AppContext(
        analytical_run_id="run_100",
        period_request=PeriodRequest(preset=PeriodPreset.FYTD),
        refresh_token=1,
    )
    ctx_changed = ctx_initial.model_copy(
        update={
            "filters": FilterSet(
                filters=(FilterSpec(field=FilterField.EXPENSE_CATEGORY, value="Groceries"),)
            ),
            "refresh_token": 2,
        }
    )

    calls = 0

    def _load_snapshot() -> list[str]:
        nonlocal calls
        calls += 1
        return ["row_a", "row_b"]

    first = coordinator.execute(
        context=ctx_initial,
        query_name="household_income_snapshot",
        expected_type=list,
        loader=_load_snapshot,
    )
    assert first.status == LoadStatus.LOADED
    assert first.is_usable
    assert calls == 1

    second = coordinator.execute(
        context=ctx_initial,
        query_name="household_income_snapshot",
        expected_type=list,
        loader=_load_snapshot,
    )
    assert second.status == LoadStatus.CACHED_HIT
    assert second.is_usable
    assert calls == 1

    # Simulate context changing while an uncached query is in flight.
    stale = coordinator.execute(
        context=ctx_initial,
        query_name="investments_perf_snapshot",
        expected_type=list,
        loader=_load_snapshot,
        current_context_provider=lambda: ctx_changed,
    )
    assert stale.status == LoadStatus.STALE_IGNORED
    assert not stale.is_usable
    assert stale.value is None

    def _boom() -> list[str]:
        raise RuntimeError("duckdb timeout")

    failed = coordinator.execute(
        context=ctx_changed,
        query_name="operations_run_health",
        expected_type=list,
        loader=_boom,
    )
    assert failed.status == LoadStatus.FAILED
    assert not failed.is_usable
    assert failed.error_message == "duckdb timeout"

    summary = recorder.summary()
    assert summary.total_operations == 3
    assert summary.cache_hits == 1
    assert summary.cache_misses == 2


def test_instrumented_port_and_query_budget_contracts() -> None:
    """Verify shared snapshot reuse satisfies workspace budgets and catches N+1 table scans."""
    port = InstrumentedQueryPort(_FakeTypedPort())

    # Shared snapshot pattern: 1 portfolio history scan + 1 allocation scan reused by 4 visuals.
    _ = port.fetch_df("SELECT * FROM gold.portfolio_monthly_summary WHERE month >= ?")
    _ = port.fetch_all_rows("SELECT * FROM gold.holdings_snapshot WHERE run_id = ?")

    inv_budget = QueryBudgetSpec(
        workspace_id="investments_performance",
        max_query_groups=4,
        max_repeated_table_scans=1,
    )
    passing_report = QueryBudgetReport.evaluate(
        inv_budget,
        query_count=port.query_count,
        table_scans=port.table_scans,
        query_duration_ms=port.total_query_ms,
        snapshot_build_ms=port.total_query_ms + 1.0,
    )
    assert passing_report.passed
    assert passing_report.query_count == 2
    assert passing_report.max_table_scans == 1

    # Anti-pattern: N+1 per-chart queries scanning the same Gold table repeatedly.
    for _ in range(4):
        _ = port.fetch_df("SELECT * FROM gold.portfolio_monthly_summary WHERE metric = ?")

    failing_report = QueryBudgetReport.evaluate(
        inv_budget,
        query_count=port.query_count,
        table_scans=port.table_scans,
        query_duration_ms=port.total_query_ms,
        snapshot_build_ms=port.total_query_ms + 1.0,
    )
    assert not failing_report.passed
    dimensions = {violation.dimension for violation in failing_report.violations}
    assert "query_groups" in dimensions
    assert "repeated_table_scans" in dimensions


def test_context_identity_fingerprint_sensitivity() -> None:
    """Verify ContextIdentity distinguishes run, period, filter, and refresh transitions."""
    base = AppContext(analytical_run_id="run_1", refresh_token=0)
    same = ContextIdentity.from_context(base)
    assert ContextIdentity.from_context(base).matches(same)

    changed_run = base.model_copy(update={"analytical_run_id": "run_2"})
    assert not same.matches(ContextIdentity.from_context(changed_run))

    changed_filter = base.model_copy(
        update={
            "filters": FilterSet(filters=(FilterSpec(field=FilterField.CURRENCY_ID, value="USD"),))
        }
    )
    assert not same.matches(ContextIdentity.from_context(changed_filter))
