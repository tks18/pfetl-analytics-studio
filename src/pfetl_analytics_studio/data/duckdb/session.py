"""Short-lived read-only DuckDB session adapter for consistent multi-query snapshots."""

from __future__ import annotations

from collections.abc import Generator, Mapping
from pathlib import Path
from typing import Any, NoReturn, Protocol

import duckdb
import polars as pl

from pfetl_analytics_studio.contracts.query import QueryParams
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar
from pfetl_analytics_studio.data.coercion import normalize_db_scalar, normalize_driver_row
from pfetl_analytics_studio.data.duckdb.contracts import validate_identifier
from pfetl_analytics_studio.data.errors import WarehouseState
from pfetl_analytics_studio.data.exports.csv import write_rows_csv_file


class _DuckDBSessionParent(Protocol):
    """Minimal parent capability required by ``DuckDBSession``."""

    def get_state(self) -> WarehouseState:
        """Return warehouse availability state."""
        ...

    def translate_query_error(self, exc: duckdb.Error) -> NoReturn:
        """Translate DuckDB driver errors into typed Studio exceptions."""
        ...


def _bind_params(params: QueryParams) -> object:
    """Convert ``QueryParams`` into a DuckDB-accepted positional or mapping payload."""
    if isinstance(params, Mapping):
        return dict(params)
    return list(params)


class DuckDBSession:
    """Short-lived read-only DuckDB session reusing one connection for a single snapshot."""

    def __init__(self, reader: _DuckDBSessionParent, conn: duckdb.DuckDBPyConnection) -> None:
        self._reader = reader
        self._conn = conn

    def get_state(self) -> WarehouseState:
        """Delegate warehouse availability state to the parent reader."""
        return self._reader.get_state()

    def fetch_df(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> pl.DataFrame:
        """Execute a read-only query on the open session connection as a Polars DataFrame."""
        try:
            rel = self._conn.execute(sql, _bind_params(params))
            cols = [desc[0] for desc in rel.description or []]
            rows = rel.fetchall()
            if not rows:
                return pl.DataFrame(schema=cols)
            return pl.DataFrame(rows, schema=cols, orient="row")
        except duckdb.Error as exc:
            self._reader.translate_query_error(exc)
            raise

    def fetch_all(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[dict[str, Any]]:
        """Execute a read-only query on the open session connection as dicts."""
        try:
            rel = self._conn.execute(sql, _bind_params(params))
            columns = [desc[0] for desc in rel.description or []]
            rows = rel.fetchall()
            return [dict(zip(columns, row, strict=True)) for row in rows]
        except duckdb.Error as exc:
            self._reader.translate_query_error(exc)
            raise

    def fetch_all_rows(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[MutableTabularRow]:
        """Execute a read-only query on the open session connection as normalized rows."""
        try:
            rel = self._conn.execute(sql, _bind_params(params))
            columns = [desc[0] for desc in rel.description or []]
            rows = rel.fetchall()
            return [normalize_driver_row(columns, row) for row in rows]
        except duckdb.Error as exc:
            self._reader.translate_query_error(exc)
            raise

    def iter_dict_chunks(
        self,
        sql: str,
        params: QueryParams = (),
        *,
        chunk_size: int = 2000,
    ) -> Generator[list[dict[str, Any]]]:
        """Execute a read-only query on the open session and yield dict chunks."""
        try:
            rel = self._conn.execute(sql, _bind_params(params))
            columns = [desc[0] for desc in rel.description or []]
            while True:
                chunk = rel.fetchmany(chunk_size)
                if not chunk:
                    break
                yield [dict(zip(columns, row, strict=True)) for row in chunk]
        except duckdb.Error as exc:
            self._reader.translate_query_error(exc)
            raise

    def fetch_one(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> dict[str, Any] | None:
        """Execute a read-only query on the open session connection returning one row."""
        try:
            rel = self._conn.execute(sql, _bind_params(params))
            columns = [desc[0] for desc in rel.description or []]
            row = rel.fetchone()
            if row is None:
                return None
            return dict(zip(columns, row, strict=True))
        except duckdb.Error as exc:
            self._reader.translate_query_error(exc)
            raise

    def fetch_one_row(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> MutableTabularRow | None:
        """Execute a read-only query returning one normalized ``MutableTabularRow``."""
        try:
            rel = self._conn.execute(sql, _bind_params(params))
            columns = [desc[0] for desc in rel.description or []]
            row = rel.fetchone()
            if row is None:
                return None
            return normalize_driver_row(columns, row)
        except duckdb.Error as exc:
            self._reader.translate_query_error(exc)
            raise

    def fetch_scalar(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> Any:
        """Execute a read-only query on the open session connection returning a scalar."""
        try:
            rel = self._conn.execute(sql, _bind_params(params))
            row = rel.fetchone()
            return row[0] if row is not None else None
        except duckdb.Error as exc:
            self._reader.translate_query_error(exc)
            raise

    def fetch_scalar_value(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> TabularScalar:
        """Execute a read-only query returning a normalized ``TabularScalar``."""
        try:
            rel = self._conn.execute(sql, _bind_params(params))
            row = rel.fetchone()
            return normalize_db_scalar(row[0]) if row is not None else None
        except duckdb.Error as exc:
            self._reader.translate_query_error(exc)
            raise

    def export_csv_file(
        self,
        sql: str,
        target_path: Path,
        params: QueryParams = (),
    ) -> int:
        """Export a read-only query to `target_path` via DuckDB COPY or chunked streaming."""
        target_path.parent.mkdir(parents=True, exist_ok=True)
        clean_sql = sql.strip().rstrip(";").strip()
        try:
            if not params:
                escaped = target_path.resolve().as_posix().replace("'", "''")
                rel = self._conn.execute(
                    f"COPY ({clean_sql}) TO '{escaped}' (HEADER, DELIMITER ',')"
                )
                row = rel.fetchone()
                return int(row[0]) if row is not None and row[0] is not None else 0

            rel = self._conn.execute(sql, _bind_params(params))
            cols = [desc[0] for desc in rel.description or []]

            def _iter_chunks() -> Generator[list[tuple[object, ...]]]:
                while True:
                    chunk = rel.fetchmany(4096)
                    if not chunk:
                        break
                    yield chunk

            return write_rows_csv_file(cols, _iter_chunks(), target_path)
        except duckdb.Error as exc:
            self._reader.translate_query_error(exc)
            raise

    def table_exists(self, schema: str, table: str) -> bool:
        """Verify whether `schema.table` exists using this session connection."""
        valid_schema = validate_identifier(schema)
        valid_table = validate_identifier(table)
        query = """
            SELECT 1 FROM information_schema.tables
            WHERE table_schema = ? AND table_name = ?
            LIMIT 1;
        """
        return self.fetch_scalar(query, (valid_schema, valid_table)) is not None


__all__ = ["DuckDBSession"]
