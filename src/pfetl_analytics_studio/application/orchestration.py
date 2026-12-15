"""Typed query orchestration, context identity, budget evaluation, and timing contracts.

Owns
----
- ``ContextIdentity`` for stale-response rejection across profile, run, period, and filters.
- ``LoadStatus`` and ``LoadOutcome`` typed execution envelopes.
- ``QueryTimingRecord``, ``PerformanceSummary``, and ``PerformanceRecorder``.
- ``QueryBudgetSpec``, ``QueryBudgetViolation``, and ``QueryBudgetReport``.
- ``QueryCoordinator`` executing cached analytical loads with context-identity checks.

Does not own
------------
- NiceGUI widgets, async UI scheduling, or persistent/distributed caches.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from threading import Lock

from pfetl_analytics_studio.application.context import AppContext
from pfetl_analytics_studio.data import CacheKey, QueryCache, build_cache_key

_logger = logging.getLogger(__name__)


def _period_request_token(context: AppContext) -> str:
    """Return canonical string token representing the unresolved ``PeriodRequest``."""
    return context.period_request.model_dump_json()


@dataclass(frozen=True)
class ContextIdentity:
    """Stable identity fingerprint used to detect and discard stale analytical loads."""

    profile_id: str
    run_id: str
    period_key: str
    filter_fingerprint: str
    refresh_token: int

    @classmethod
    def from_context(cls, context: AppContext) -> ContextIdentity:
        """Capture deterministic ``ContextIdentity`` from an immutable ``AppContext``."""
        period_key = (
            context.period_context.cache_key()
            if context.period_context is not None
            else _period_request_token(context)
        )
        return cls(
            profile_id=context.profile_id or "none",
            run_id=context.effective_run_id or "none",
            period_key=period_key,
            filter_fingerprint=context.filters.cache_key(),
            refresh_token=context.refresh_token,
        )

    def matches(self, other: ContextIdentity | None) -> bool:
        """Return True when ``other`` matches every dimension of this identity."""
        return other is not None and self == other


class LoadStatus(StrEnum):
    """Outcome classification of a coordinated analytical load."""

    CACHED_HIT = "cached_hit"
    LOADED = "loaded"
    STALE_IGNORED = "stale_ignored"
    FAILED = "failed"


@dataclass(frozen=True)
class LoadOutcome[T]:
    """Typed result envelope returned by ``QueryCoordinator``."""

    status: LoadStatus
    value: T | None
    context_identity: ContextIdentity
    duration_ms: float
    error_message: str | None = None

    @property
    def is_usable(self) -> bool:
        """Return True when the outcome carries a non-stale, non-failed value."""
        return self.status in {LoadStatus.CACHED_HIT, LoadStatus.LOADED}


@dataclass(frozen=True)
class QueryTimingRecord:
    """Lightweight timing and query-count telemetry for one analytical load."""

    operation: str
    cache_hit: bool
    query_count: int
    query_duration_ms: float
    assembly_duration_ms: float
    total_duration_ms: float
    context_identity: ContextIdentity


@dataclass(frozen=True)
class PerformanceSummary:
    """Aggregated operational telemetry across recorded analytical operations."""

    total_operations: int
    cache_hits: int
    cache_misses: int
    total_queries: int
    avg_duration_ms: float
    max_duration_ms: float


class PerformanceRecorder:
    """Thread-safe bounded in-memory recorder for analytical load timings."""

    def __init__(self, max_records: int = 256) -> None:
        if max_records < 1:
            raise ValueError(f"max_records must be >= 1, got {max_records}.")
        self._max_records = max_records
        self._lock = Lock()
        self._records: deque[QueryTimingRecord] = deque(maxlen=max_records)

    def record(self, entry: QueryTimingRecord) -> None:
        """Append a completed ``QueryTimingRecord`` to the bounded ring."""
        with self._lock:
            self._records.append(entry)

    def records(self) -> tuple[QueryTimingRecord, ...]:
        """Return immutable snapshot of recorded timing entries."""
        with self._lock:
            return tuple(self._records)

    def clear(self) -> None:
        """Clear all recorded timing entries."""
        with self._lock:
            self._records.clear()

    def summary(self) -> PerformanceSummary:
        """Compute aggregate hit/miss, query count, and latency statistics."""
        with self._lock:
            snapshot = tuple(self._records)
        if not snapshot:
            return PerformanceSummary(
                total_operations=0,
                cache_hits=0,
                cache_misses=0,
                total_queries=0,
                avg_duration_ms=0.0,
                max_duration_ms=0.0,
            )
        hits = sum(1 for item in snapshot if item.cache_hit)
        total_queries = sum(item.query_count for item in snapshot)
        durations = [item.total_duration_ms for item in snapshot]
        return PerformanceSummary(
            total_operations=len(snapshot),
            cache_hits=hits,
            cache_misses=len(snapshot) - hits,
            total_queries=total_queries,
            avg_duration_ms=sum(durations) / len(snapshot),
            max_duration_ms=max(durations),
        )


@dataclass(frozen=True)
class QueryBudgetSpec:
    """Declarative query and latency budget for a workspace or snapshot operation."""

    workspace_id: str
    max_query_groups: int
    max_repeated_table_scans: int = 2
    max_query_duration_ms: float = 2500.0
    max_snapshot_build_ms: float = 3000.0


@dataclass(frozen=True)
class QueryBudgetViolation:
    """Single budget threshold exceedance detected during evaluation."""

    dimension: str
    observed: float
    limit: float
    detail: str


@dataclass(frozen=True)
class QueryBudgetReport:
    """Evaluation result comparing observed execution metrics to ``QueryBudgetSpec``."""

    workspace_id: str
    passed: bool
    query_count: int
    max_table_scans: int
    query_duration_ms: float
    snapshot_build_ms: float
    violations: tuple[QueryBudgetViolation, ...] = ()

    @classmethod
    def evaluate(
        cls,
        spec: QueryBudgetSpec,
        *,
        query_count: int,
        table_scans: Mapping[str, int],
        query_duration_ms: float,
        snapshot_build_ms: float,
    ) -> QueryBudgetReport:
        """Evaluate observed query counts, table scans, and durations against ``spec``."""
        violations: list[QueryBudgetViolation] = []
        if query_count > spec.max_query_groups:
            violations.append(
                QueryBudgetViolation(
                    dimension="query_groups",
                    observed=float(query_count),
                    limit=float(spec.max_query_groups),
                    detail=(
                        f"Executed {query_count} queries, exceeding budget {spec.max_query_groups}."
                    ),
                )
            )
        max_scans = max(table_scans.values(), default=0)
        if max_scans > spec.max_repeated_table_scans:
            worst_table = max(table_scans, key=lambda name: table_scans[name])
            violations.append(
                QueryBudgetViolation(
                    dimension="repeated_table_scans",
                    observed=float(max_scans),
                    limit=float(spec.max_repeated_table_scans),
                    detail=(
                        f"Table '{worst_table}' scanned {max_scans} times, "
                        f"exceeding budget {spec.max_repeated_table_scans}."
                    ),
                )
            )
        if query_duration_ms > spec.max_query_duration_ms:
            violations.append(
                QueryBudgetViolation(
                    dimension="query_duration_ms",
                    observed=query_duration_ms,
                    limit=spec.max_query_duration_ms,
                    detail=(
                        f"Query duration {query_duration_ms:.1f}ms exceeded "
                        f"{spec.max_query_duration_ms:.1f}ms."
                    ),
                )
            )
        if snapshot_build_ms > spec.max_snapshot_build_ms:
            violations.append(
                QueryBudgetViolation(
                    dimension="snapshot_build_ms",
                    observed=snapshot_build_ms,
                    limit=spec.max_snapshot_build_ms,
                    detail=(
                        f"Snapshot build {snapshot_build_ms:.1f}ms exceeded "
                        f"{spec.max_snapshot_build_ms:.1f}ms."
                    ),
                )
            )
        return cls(
            workspace_id=spec.workspace_id,
            passed=not violations,
            query_count=query_count,
            max_table_scans=max_scans,
            query_duration_ms=query_duration_ms,
            snapshot_build_ms=snapshot_build_ms,
            violations=tuple(violations),
        )


class QueryCoordinator:
    """Lightweight coordinator for cached analytical loads with stale-result suppression."""

    def __init__(
        self,
        cache: QueryCache,
        recorder: PerformanceRecorder | None = None,
    ) -> None:
        self._cache = cache
        self._recorder = recorder if recorder is not None else PerformanceRecorder()

    @property
    def cache(self) -> QueryCache:
        """Return bounded ``QueryCache`` managed by this coordinator."""
        return self._cache

    @property
    def recorder(self) -> PerformanceRecorder:
        """Return ``PerformanceRecorder`` capturing load timings."""
        return self._recorder

    @staticmethod
    def build_key(
        context: AppContext,
        query_name: str,
        *,
        extra: Mapping[str, object] | None = None,
    ) -> CacheKey:
        """Build deterministic ``CacheKey`` scoped to ``context``."""
        merged_extra = dict(extra) if extra else {}
        if context.period_context is None:
            merged_extra["_period_request"] = _period_request_token(context)
        return build_cache_key(
            profile_id=context.profile_id or "none",
            run_id=context.effective_run_id or "none",
            query_name=query_name,
            period=context.period_context,
            filters=context.filters,
            extra=merged_extra or None,
        )

    def execute[T](
        self,
        *,
        context: AppContext,
        query_name: str,
        expected_type: type[T],
        loader: Callable[[], T],
        extra: Mapping[str, object] | None = None,
        current_context_provider: Callable[[], AppContext] | None = None,
        query_count_provider: Callable[[], int] | None = None,
    ) -> LoadOutcome[T]:
        """Execute a cached analytical load and discard stale results if context changed."""
        expected_id = ContextIdentity.from_context(context)
        cache_key = self.build_key(context, query_name, extra=extra)
        started = time.perf_counter()

        cached = self._cache.get_typed(cache_key, expected_type)
        if cached is not None:
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            self._recorder.record(
                QueryTimingRecord(
                    operation=query_name,
                    cache_hit=True,
                    query_count=0,
                    query_duration_ms=0.0,
                    assembly_duration_ms=elapsed_ms,
                    total_duration_ms=elapsed_ms,
                    context_identity=expected_id,
                )
            )
            return LoadOutcome(
                status=LoadStatus.CACHED_HIT,
                value=cached,
                context_identity=expected_id,
                duration_ms=elapsed_ms,
            )

        try:
            payload = loader()
        except Exception as exc:  # coordinator boundary translates load failure cleanly
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            _logger.warning("Coordinated query '%s' failed: %s", query_name, exc)
            return LoadOutcome(
                status=LoadStatus.FAILED,
                value=None,
                context_identity=expected_id,
                duration_ms=elapsed_ms,
                error_message=str(exc) or "Analytical query failed.",
            )

        elapsed_ms = (time.perf_counter() - started) * 1000.0
        executed_queries = query_count_provider() if query_count_provider is not None else 1
        self._cache.set(cache_key, payload)
        self._recorder.record(
            QueryTimingRecord(
                operation=query_name,
                cache_hit=False,
                query_count=executed_queries,
                query_duration_ms=elapsed_ms,
                assembly_duration_ms=elapsed_ms,
                total_duration_ms=elapsed_ms,
                context_identity=expected_id,
            )
        )

        if current_context_provider is not None:
            latest_id = ContextIdentity.from_context(current_context_provider())
            if not expected_id.matches(latest_id):
                return LoadOutcome(
                    status=LoadStatus.STALE_IGNORED,
                    value=None,
                    context_identity=expected_id,
                    duration_ms=elapsed_ms,
                )

        return LoadOutcome(
            status=LoadStatus.LOADED,
            value=payload,
            context_identity=expected_id,
            duration_ms=elapsed_ms,
        )


__all__ = [
    "ContextIdentity",
    "LoadOutcome",
    "LoadStatus",
    "PerformanceRecorder",
    "PerformanceSummary",
    "QueryBudgetReport",
    "QueryBudgetSpec",
    "QueryBudgetViolation",
    "QueryCoordinator",
    "QueryTimingRecord",
]
