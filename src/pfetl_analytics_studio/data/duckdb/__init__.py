"""Read-only DuckDB warehouse query ports, sessions, and adapter.

Owns
----
- ``DuckDBQueryPort``, ``DuckDBSessionPort``, ``DuckDBReader``, ``DuckDBSession``,
  and ``validate_identifier``.

Does not own
-------------
- SQLite Control Plane connections, query caching, or domain analytical semantics.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.duckdb.contracts import (
    IDENTIFIER_PATTERN,
    DuckDBQueryPort,
    DuckDBSessionPort,
    TypedDuckDBQueryPort,
    validate_identifier,
)
from pfetl_analytics_studio.data.duckdb.instrumentation import (
    InstrumentedQueryPort,
    QueryExecutionMetric,
)
from pfetl_analytics_studio.data.duckdb.reader import DuckDBReader
from pfetl_analytics_studio.data.duckdb.session import DuckDBSession

__all__ = [
    "IDENTIFIER_PATTERN",
    "DuckDBQueryPort",
    "DuckDBReader",
    "DuckDBSession",
    "DuckDBSessionPort",
    "InstrumentedQueryPort",
    "QueryExecutionMetric",
    "TypedDuckDBQueryPort",
    "validate_identifier",
]
