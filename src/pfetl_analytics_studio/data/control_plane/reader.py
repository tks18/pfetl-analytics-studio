"""Read-only gateway adapter wrapping `sqlite3` for PFETL Control Plane databases."""

from __future__ import annotations

import contextlib
import sqlite3
from collections.abc import Generator, Mapping
from pathlib import Path
from typing import Any, NoReturn

import polars as pl

from pfetl_analytics_studio.contracts.query import QueryParams
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar
from pfetl_analytics_studio.data.coercion import normalize_db_scalar, normalize_driver_row
from pfetl_analytics_studio.data.duckdb.contracts import validate_identifier
from pfetl_analytics_studio.data.errors import (
    ControlPlaneState,
    DatabaseCorruptedError,
    DatabaseNotFoundError,
    PFETLDataAccessError,
    ReadOnlyViolationError,
)
from pfetl_analytics_studio.data.exports.csv import write_rows_csv_file
from pfetl_analytics_studio.profile import PFETLProfile


def _bind_sqlite_params(params: QueryParams) -> list[TabularScalar] | dict[str, TabularScalar]:
    """Convert ``QueryParams`` into a concrete list or dict accepted by ``sqlite3``."""
    if isinstance(params, Mapping):
        return dict(params)
    return list(params)


class ControlPlaneReader:
    """Immutable read-only gateway for querying the PFETL SQLite Control Plane."""

    def __init__(self, profile: PFETLProfile) -> None:
        """Initialize Control Plane reader handle bound to an active profile.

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
        """Return resolved Control Plane SQLite file path."""
        return self.profile.control_plane_path

    def get_state(self) -> ControlPlaneState:
        """Evaluate current availability state of the Control Plane SQLite store."""
        if not self.db_path.exists() or not self.db_path.is_file():
            return ControlPlaneState.UNAVAILABLE
        return ControlPlaneState.AVAILABLE

    def is_available(self) -> bool:
        """Check whether the Control Plane SQLite database is available."""
        return self.get_state() == ControlPlaneState.AVAILABLE

    def open_connection(self) -> sqlite3.Connection:
        """Open a read-only SQLite connection using URI mode."""
        return self._open_connection()

    def _open_connection(self) -> sqlite3.Connection:
        """Open a read-only SQLite connection using URI mode."""
        if not self.db_path.exists() or not self.db_path.is_file():
            raise DatabaseNotFoundError(
                f"Control Plane SQLite database file not found: '{self.db_path}'.",
                path=self.db_path,
                profile_id=self.profile_id,
            )

        try:
            posix_path = self.db_path.resolve().as_posix()
            uri = f"file:{posix_path}?mode=ro"
            conn = sqlite3.connect(
                uri,
                uri=True,
                timeout=15.0,
                autocommit=True,
            )
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA query_only = ON;")
            conn.execute("PRAGMA busy_timeout = 5000;")
            return conn
        except sqlite3.DatabaseError as exc:
            msg = str(exc).lower()
            if "malformed" in msg or "not a database" in msg or "corrupt" in msg:
                raise DatabaseCorruptedError(
                    f"Control Plane SQLite database appears corrupted: {exc}",
                    path=self.db_path,
                    profile_id=self.profile_id,
                ) from exc
            raise PFETLDataAccessError(
                f"Failed to open Control Plane SQLite database: {exc}",
                path=self.db_path,
                profile_id=self.profile_id,
            ) from exc

    def fetch_df(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> pl.DataFrame:
        """Execute a read-only query and return results as a Polars DataFrame."""
        with contextlib.closing(self._open_connection()) as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(sql, _bind_sqlite_params(params))
                rows = cursor.fetchall()
                cols = [desc[0] for desc in cursor.description or []]
                if not rows:
                    return pl.DataFrame(schema=cols)
                return pl.DataFrame([dict(row) for row in rows])
            except sqlite3.Error as exc:
                self._handle_query_error(exc)

    def fetch_all(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[dict[str, Any]]:
        """Execute query and return all rows as column-keyed dictionaries."""
        with contextlib.closing(self._open_connection()) as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(sql, _bind_sqlite_params(params))
                return [dict(row) for row in cursor.fetchall()]
            except sqlite3.Error as exc:
                self._handle_query_error(exc)

    def fetch_all_rows(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[MutableTabularRow]:
        """Execute query and return all rows as normalized ``MutableTabularRow`` dicts."""
        with contextlib.closing(self._open_connection()) as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(sql, _bind_sqlite_params(params))
                cols = [desc[0] for desc in cursor.description or []]
                return [normalize_driver_row(cols, tuple(row)) for row in cursor.fetchall()]
            except sqlite3.Error as exc:
                self._handle_query_error(exc)

    def fetch_one(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> dict[str, Any] | None:
        """Execute query and return the first row as a dictionary, or None."""
        with contextlib.closing(self._open_connection()) as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(sql, _bind_sqlite_params(params))
                row = cursor.fetchone()
                return dict(row) if row is not None else None
            except sqlite3.Error as exc:
                self._handle_query_error(exc)

    def fetch_one_row(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> MutableTabularRow | None:
        """Execute query and return the first normalized ``MutableTabularRow`` or None."""
        with contextlib.closing(self._open_connection()) as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(sql, _bind_sqlite_params(params))
                cols = [desc[0] for desc in cursor.description or []]
                row = cursor.fetchone()
                return normalize_driver_row(cols, tuple(row)) if row is not None else None
            except sqlite3.Error as exc:
                self._handle_query_error(exc)

    def export_csv_file(
        self,
        sql: str,
        target_path: Path,
        params: QueryParams = (),
    ) -> int:
        """Stream a read-only Control Plane SQLite query to `target_path` as CSV."""
        with contextlib.closing(self._open_connection()) as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(sql, _bind_sqlite_params(params))
                cols = [desc[0] for desc in cursor.description or []]

                def _iter_chunks() -> Generator[list[tuple[object, ...]]]:
                    while True:
                        chunk = cursor.fetchmany(4096)
                        if not chunk:
                            break
                        yield [tuple(row) for row in chunk]

                return write_rows_csv_file(cols, _iter_chunks(), target_path)
            except sqlite3.Error as exc:
                self._handle_query_error(exc)

    def fetch_scalar(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> Any:
        """Execute query and return a single scalar value."""
        with contextlib.closing(self._open_connection()) as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(sql, _bind_sqlite_params(params))
                row = cursor.fetchone()
                return row[0] if row is not None else None
            except sqlite3.Error as exc:
                self._handle_query_error(exc)

    def fetch_scalar_value(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> TabularScalar:
        """Execute query and return a single normalized ``TabularScalar``."""
        with contextlib.closing(self._open_connection()) as conn:
            try:
                cursor = conn.cursor()
                cursor.execute(sql, _bind_sqlite_params(params))
                row = cursor.fetchone()
                return normalize_db_scalar(row[0]) if row is not None else None
            except sqlite3.Error as exc:
                self._handle_query_error(exc)

    def table_exists(self, table: str) -> bool:
        """Verify whether a table exists in the Control Plane database."""
        valid_table = validate_identifier(table)
        query = "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ? LIMIT 1;"
        return self.fetch_scalar(query, (valid_table,)) is not None

    def bounded_preview(
        self,
        table: str,
        limit: int = 100,
    ) -> pl.DataFrame:
        """Fetch bounded preview of rows from a Control Plane table."""
        valid_table = validate_identifier(table)
        safe_limit = max(1, min(limit, 500))
        sql = f'SELECT * FROM "{valid_table}" LIMIT ?;'
        return self.fetch_df(sql, (safe_limit,))

    def _handle_query_error(self, exc: sqlite3.Error) -> NoReturn:
        """Translate SQLite query errors into typed Studio domain exceptions."""
        msg = str(exc)
        lower_msg = msg.lower()
        if (
            "readonly" in lower_msg
            or "read-only" in lower_msg
            or "attempt to write a readonly database" in lower_msg
            or "cannot modify" in lower_msg
        ):
            raise ReadOnlyViolationError(
                f"Security violation: Write statement rejected on read-only Control Plane: {exc}",
                path=self.db_path,
                profile_id=self.profile_id,
            ) from exc
        raise PFETLDataAccessError(
            f"Control Plane SQLite query execution error: {exc}",
            path=self.db_path,
            profile_id=self.profile_id,
        ) from exc


__all__ = ["ControlPlaneReader"]
