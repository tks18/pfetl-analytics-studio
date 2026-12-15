"""Shared catalog-snapshot capability probes and metadata query helpers."""

from __future__ import annotations

from contextvars import ContextVar, Token

from pfetl_analytics_studio.analytics.shared.models import OverviewRunHealth
from pfetl_analytics_studio.data import CatalogSnapshot, DuckDBQueryPort

_ACTIVE_CATALOG_SNAPSHOT: ContextVar[CatalogSnapshot | None] = ContextVar(
    "_ACTIVE_CATALOG_SNAPSHOT", default=None
)


def use_catalog_snapshot(snapshot: CatalogSnapshot | None) -> Token[CatalogSnapshot | None]:
    """Bind an immutable `CatalogSnapshot` for zero-probe capability checks."""
    return _ACTIVE_CATALOG_SNAPSHOT.set(snapshot)


def reset_catalog_snapshot(token: Token[CatalogSnapshot | None]) -> None:
    """Restore previous `CatalogSnapshot` binding."""
    _ACTIVE_CATALOG_SNAPSHOT.reset(token)


def table_exists(
    duck_reader: DuckDBQueryPort,
    schema: str,
    table: str,
) -> bool:
    """Check surface existence via `CatalogSnapshot` when active, else DuckDB."""
    snap = _ACTIVE_CATALOG_SNAPSHOT.get()
    if snap is not None:
        return snap.has_surface(f"{schema}.{table}")
    return duck_reader.table_exists(schema, table)


def enrich_meta_counts(
    duck_reader: DuckDBQueryPort,
    run_health: OverviewRunHealth,
) -> OverviewRunHealth:
    """Populate row-count aggregates from `meta.m_Table_Row_Counts` safely."""
    if not table_exists(duck_reader, "meta", "m_Table_Row_Counts"):
        return run_health
    row = duck_reader.fetch_one(
        """
        SELECT
            COALESCE(SUM(COALESCE(TRY_CAST("row_count" AS BIGINT), 0)), 0) AS total_rows,
            SUM(
                CASE
                    WHEN schema_name = 'gold'
                     AND COALESCE(TRY_CAST("row_count" AS BIGINT), 0) > 0
                    THEN 1
                    ELSE 0
                END
            ) AS gold_populated
        FROM meta.m_Table_Row_Counts;
        """
    )
    if row is None:
        return run_health
    return run_health.model_copy(
        update={
            "warehouse_rows_total": int(row.get("total_rows") or 0),
            "gold_tables_populated": int(row.get("gold_populated") or 0),
        }
    )


def table_has_column(duck_reader: DuckDBQueryPort, schema: str, table: str, column: str) -> bool:
    """Check column existence via `CatalogSnapshot` when active, else `information_schema`."""
    snap = _ACTIVE_CATALOG_SNAPSHOT.get()
    if snap is not None:
        return snap.has_column(f"{schema}.{table}", column)
    hit = duck_reader.fetch_one(
        """
        SELECT 1 AS ok
        FROM information_schema.columns
        WHERE table_schema = ? AND table_name = ? AND column_name = ?
        LIMIT 1;
        """,
        (schema, table, column),
    )
    return hit is not None
