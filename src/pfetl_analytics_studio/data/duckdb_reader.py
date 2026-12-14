"""Deprecated compatibility re-export for ``pfetl_analytics_studio.data.duckdb``.

Import ``DuckDBQueryPort``, ``TypedDuckDBQueryPort``, ``DuckDBReader``,
``DuckDBSession``, and ``validate_identifier`` from ``pfetl_analytics_studio.data.duckdb``
in all new and migrated modules.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.duckdb import (
    IDENTIFIER_PATTERN,
    DuckDBQueryPort,
    DuckDBReader,
    DuckDBSession,
    DuckDBSessionPort,
    validate_identifier,
)

__all__ = [
    "IDENTIFIER_PATTERN",
    "DuckDBQueryPort",
    "DuckDBReader",
    "DuckDBSession",
    "DuckDBSessionPort",
    "validate_identifier",
]
