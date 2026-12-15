"""Read-only DuckDB query-count and table-scan instrumentation wrapper.

Owns
----
- ``QueryExecutionMetric`` capturing per-query table references and timing.
- ``InstrumentedQueryPort`` wrapping any ``TypedDuckDBQueryPort`` for deterministic
  query-budget and N+1 scan verification without modifying SQL logic.

Does not own
------------
- Concrete DuckDB driver connections, query caching, or budget policy thresholds.
"""

from __future__ import annotations

import re
import time
from collections import Counter
from dataclasses import dataclass

import polars as pl

from pfetl_analytics_studio.contracts.query import QueryParams
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar
from pfetl_analytics_studio.data.duckdb.contracts import TypedDuckDBQueryPort
from pfetl_analytics_studio.data.errors import WarehouseState

_TABLE_REF_PATTERN = re.compile(
    r"\b(?:FROM|JOIN)\s+([A-Za-z_][A-Za-z0-9_]*\.[A-Za-z_][A-Za-z0-9_]*)",
    re.IGNORECASE,
)


def _extract_table_refs(sql: str) -> tuple[str, ...]:
    """Extract normalized ``schema.table`` references from a SQL statement."""
    return tuple(match.lower() for match in _TABLE_REF_PATTERN.findall(sql))


@dataclass(frozen=True)
class QueryExecutionMetric:
    """Execution telemetry for a single SQL call observed on ``InstrumentedQueryPort``."""

    method: str
    tables: tuple[str, ...]
    duration_ms: float


class InstrumentedQueryPort:
    """Delegating ``TypedDuckDBQueryPort`` wrapper recording query count, scans, and latency."""

    def __init__(self, inner: TypedDuckDBQueryPort) -> None:
        self._inner = inner
        self._metrics: list[QueryExecutionMetric] = []

    @property
    def query_count(self) -> int:
        """Return total number of executed SQL read calls."""
        return len(self._metrics)

    @property
    def total_query_ms(self) -> float:
        """Return cumulative SQL execution time in milliseconds."""
        return sum(metric.duration_ms for metric in self._metrics)

    @property
    def table_scans(self) -> dict[str, int]:
        """Return scan count keyed by ``schema.table`` across recorded queries."""
        counts: Counter[str] = Counter()
        for metric in self._metrics:
            counts.update(metric.tables)
        return dict(counts)

    @property
    def metrics(self) -> tuple[QueryExecutionMetric, ...]:
        """Return immutable tuple of recorded query metrics."""
        return tuple(self._metrics)

    def reset(self) -> None:
        """Clear all recorded query execution metrics."""
        self._metrics.clear()

    def get_state(self) -> WarehouseState:
        """Delegate warehouse availability check to wrapped port."""
        return self._inner.get_state()

    def fetch_df(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> pl.DataFrame:
        """Execute ``fetch_df`` on inner port while recording execution metrics."""
        started = time.perf_counter()
        result = self._inner.fetch_df(sql, params)
        self._record("fetch_df", sql, started)
        return result

    def fetch_all_rows(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[MutableTabularRow]:
        """Execute ``fetch_all_rows`` on inner port while recording execution metrics."""
        started = time.perf_counter()
        result = self._inner.fetch_all_rows(sql, params)
        self._record("fetch_all_rows", sql, started)
        return result

    def fetch_one_row(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> MutableTabularRow | None:
        """Execute ``fetch_one_row`` on inner port while recording execution metrics."""
        started = time.perf_counter()
        result = self._inner.fetch_one_row(sql, params)
        self._record("fetch_one_row", sql, started)
        return result

    def fetch_scalar_value(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> TabularScalar:
        """Execute ``fetch_scalar_value`` on inner port while recording execution metrics."""
        started = time.perf_counter()
        result = self._inner.fetch_scalar_value(sql, params)
        self._record("fetch_scalar_value", sql, started)
        return result

    def table_exists(self, schema: str, table: str) -> bool:
        """Delegate table existence check to wrapped port."""
        return self._inner.table_exists(schema, table)

    def _record(self, method: str, sql: str, started: float) -> None:
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        self._metrics.append(
            QueryExecutionMetric(
                method=method,
                tables=_extract_table_refs(sql),
                duration_ms=elapsed_ms,
            )
        )


__all__ = ["InstrumentedQueryPort", "QueryExecutionMetric"]
