"""Read-only gateway adapter wrapping `duckdb` for PFETL DuckDB warehouses."""

from __future__ import annotations

import contextlib
from collections.abc import Generator
from pathlib import Path
from typing import Any, NoReturn

import duckdb
import polars as pl

from pfetl_analytics_studio.contracts.query import QueryParams
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar
from pfetl_analytics_studio.data.duckdb.contracts import validate_identifier
from pfetl_analytics_studio.data.duckdb.session import DuckDBSession
from pfetl_analytics_studio.data.errors import (
    DatabaseCorruptedError,
    DatabaseNotFoundError,
    PFETLDataAccessError,
    PFETLLockedError,
    ReadOnlyViolationError,
    WarehouseState,
)
from pfetl_analytics_studio.profile import PFETLProfile


class DuckDBReader:
    """Immutable read-only gateway for querying the PFETL DuckDB warehouse."""

    def __init__(self, profile: PFETLProfile) -> None:
        """Initialize DuckDB reader handle bound to an active profile.

        Parameters
        ----------
        profile : PFETLProfile
            Resolved immutable PFETL profile.
        """
        self.profile = profile

    @property
    def profile_id(self) -> str:
        """Return deterministic profile identifier."""
        return self.profile.profile_id

    @property
    def db_path(self) -> Path:
        """Return resolved DuckDB file path."""
        return self.profile.duckdb_path

    @property
    def lock_path(self) -> Path:
        """Return resolved PFETL pipeline lock file path."""
        return self.profile.lock_path

    def get_state(self) -> WarehouseState:
        """Evaluate current availability state of the DuckDB warehouse."""
        if self.is_locked():
            return WarehouseState.LOCKED
        if not self.db_path.exists() or not self.db_path.is_file():
            return WarehouseState.UNAVAILABLE
        return WarehouseState.AVAILABLE

    def is_locked(self) -> bool:
        """Check whether PFETL is actively executing and pipeline.lock exists."""
        return self.lock_path.exists()

    def is_available(self) -> bool:
        """Check whether the warehouse is unlocked and ready for queries."""
        return self.get_state() == WarehouseState.AVAILABLE

    def _open_connection(self) -> duckdb.DuckDBPyConnection:
        """Open a single read-only DuckDB connection."""
        if self.is_locked():
            raise PFETLLockedError(
                f"DuckDB warehouse access blocked: active pipeline lock at '{self.lock_path}'.",
                path=self.lock_path,
                profile_id=self.profile_id,
            )
        if not self.db_path.exists() or not self.db_path.is_file():
            raise DatabaseNotFoundError(
                f"DuckDB warehouse file not found: '{self.db_path}'.",
                path=self.db_path,
                profile_id=self.profile_id,
            )

        try:
            return duckdb.connect(database=str(self.db_path), read_only=True)
        except duckdb.Error as exc:
            msg = str(exc)
            if "corrupt" in msg.lower() or "not a valid" in msg.lower():
                raise DatabaseCorruptedError(
                    f"DuckDB database appears corrupted: {exc}",
                    path=self.db_path,
                    profile_id=self.profile_id,
                ) from exc
            raise PFETLDataAccessError(
                f"Failed to connect to DuckDB warehouse: {exc}",
                path=self.db_path,
                profile_id=self.profile_id,
            ) from exc

    @contextlib.contextmanager
    def session(self) -> Generator[DuckDBSession]:
        """Open a short-lived read-only DuckDB session for one analytical snapshot."""
        with contextlib.closing(self._open_connection()) as conn:
            yield DuckDBSession(self, conn)

    def translate_query_error(self, exc: duckdb.Error) -> NoReturn:
        """Translate DuckDB query errors into typed Studio domain exceptions."""
        self._handle_query_error(exc)

    def fetch_df(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> pl.DataFrame:
        """Execute a read-only query and return results as a Polars DataFrame."""
        with self.session() as db:
            return db.fetch_df(sql, params)

    def fetch_all(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[dict[str, Any]]:
        """Execute query and return all rows as column-keyed dictionaries."""
        with self.session() as db:
            return db.fetch_all(sql, params)

    def fetch_all_rows(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[MutableTabularRow]:
        """Execute query and return all rows as normalized ``MutableTabularRow`` dicts."""
        with self.session() as db:
            return db.fetch_all_rows(sql, params)

    def fetch_one(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> dict[str, Any] | None:
        """Execute query and return the first row as a dictionary, or None."""
        with self.session() as db:
            return db.fetch_one(sql, params)

    def fetch_one_row(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> MutableTabularRow | None:
        """Execute query and return the first normalized ``MutableTabularRow`` or None."""
        with self.session() as db:
            return db.fetch_one_row(sql, params)

    def fetch_scalar(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> Any:
        """Execute query and return a single scalar value."""
        with self.session() as db:
            return db.fetch_scalar(sql, params)

    def fetch_scalar_value(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> TabularScalar:
        """Execute query and return a single normalized ``TabularScalar``."""
        with self.session() as db:
            return db.fetch_scalar_value(sql, params)

    def export_csv_file(
        self,
        sql: str,
        target_path: Path,
        params: QueryParams = (),
    ) -> int:
        """Export a read-only query to `target_path` without materializing full bytes."""
        with self.session() as db:
            return db.export_csv_file(sql, target_path, params)

    def table_exists(self, schema: str, table: str) -> bool:
        """Verify whether a table exists in the specified warehouse schema."""
        valid_schema = validate_identifier(schema)
        valid_table = validate_identifier(table)
        query = """
            SELECT 1 FROM information_schema.tables
            WHERE table_schema = ? AND table_name = ?
            LIMIT 1;
        """
        return self.fetch_scalar(query, (valid_schema, valid_table)) is not None

    def bounded_preview(
        self,
        schema: str,
        table: str,
        limit: int = 100,
    ) -> pl.DataFrame:
        """Fetch bounded preview of rows for evidence and catalog views."""
        valid_schema = validate_identifier(schema)
        valid_table = validate_identifier(table)
        safe_limit = max(1, min(limit, 500))
        sql = f'SELECT * FROM "{valid_schema}"."{valid_table}" LIMIT ?;'
        return self.fetch_df(sql, (safe_limit,))

    def _handle_query_error(self, exc: duckdb.Error) -> NoReturn:
        """Translate DuckDB query errors into typed Studio domain exceptions."""
        msg = str(exc)
        lower_msg = msg.lower()
        if (
            "read-only" in lower_msg
            or "permission" in lower_msg
            or "cannot execute statement of type" in lower_msg
        ):
            raise ReadOnlyViolationError(
                f"Security violation: Write statement rejected on read-only warehouse: {exc}",
                path=self.db_path,
                profile_id=self.profile_id,
            ) from exc
        raise PFETLDataAccessError(
            f"DuckDB query execution error: {exc}",
            path=self.db_path,
            profile_id=self.profile_id,
        ) from exc


__all__ = ["DuckDBReader"]
