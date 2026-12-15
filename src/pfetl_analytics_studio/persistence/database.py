"""Centralized SQLite connection and transaction management for ``studio.sqlite``."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from types import TracebackType

from platformdirs import user_data_dir

from pfetl_analytics_studio.persistence.errors import (
    PersistenceIntegrityError,
    PersistenceUnavailableError,
)


def get_studio_state_path() -> Path:
    """Resolve destination path for Studio state database.

    Returns
    -------
    Path
        Path to ``studio.sqlite`` in user data directory.
    """
    data_dir = Path(user_data_dir("PFETL Analytics Studio"))
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "studio.sqlite"


class StudioDatabase:
    """Centralized SQLite connection and transaction boundary for ``studio.sqlite``.

    Owns connection lifecycle, deterministic ``sqlite3.Row`` row mapping, WAL mode,
    explicit transactional writes, and persistence exception translation.
    """

    def __init__(self, db_path: Path | None = None) -> None:
        """Initialize database handle pointing to ``db_path`` or default user store."""
        self.db_path = db_path or get_studio_state_path()
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise PersistenceUnavailableError(
                f"Unable to prepare Studio state directory '{self.db_path.parent}': {exc}"
            ) from exc
        self._conn: sqlite3.Connection | None = None

    @property
    def connection(self) -> sqlite3.Connection:
        """Return active SQLite connection, opening it lazily on first access."""
        if self._conn is None:
            try:
                conn = sqlite3.connect(
                    self.db_path,
                    timeout=30.0,
                    autocommit=True,
                )
                conn.row_factory = sqlite3.Row
                conn.execute("PRAGMA journal_mode=WAL;")
                conn.execute("PRAGMA busy_timeout=5000;")
                self._conn = conn
            except sqlite3.Error as exc:
                raise PersistenceUnavailableError(
                    f"Unable to open Studio SQLite database '{self.db_path}': {exc}"
                ) from exc
        return self._conn

    @contextmanager
    def transaction(self) -> Generator[sqlite3.Cursor]:
        """Yield a SQLite cursor wrapped in an explicit write transaction."""
        conn = self.connection
        cursor = conn.cursor()
        try:
            cursor.execute("BEGIN;")
            yield cursor
            cursor.execute("COMMIT;")
        except sqlite3.IntegrityError as exc:
            if conn.in_transaction:
                cursor.execute("ROLLBACK;")
            raise PersistenceIntegrityError(str(exc)) from exc
        except sqlite3.Error as exc:
            if conn.in_transaction:
                cursor.execute("ROLLBACK;")
            raise PersistenceUnavailableError(f"SQLite write transaction failed: {exc}") from exc
        except Exception:
            if conn.in_transaction:
                cursor.execute("ROLLBACK;")
            raise

    def fetch_one(
        self,
        sql: str,
        params: tuple[object, ...] = (),
    ) -> sqlite3.Row | None:
        """Execute a read-only single-row query safely."""
        try:
            row: sqlite3.Row | None = self.connection.execute(sql, params).fetchone()
            return row
        except sqlite3.Error as exc:
            raise PersistenceUnavailableError(f"SQLite read query failed: {exc}") from exc

    def fetch_all(
        self,
        sql: str,
        params: tuple[object, ...] = (),
    ) -> list[sqlite3.Row]:
        """Execute a read-only multi-row query safely."""
        try:
            return list(self.connection.execute(sql, params).fetchall())
        except sqlite3.Error as exc:
            raise PersistenceUnavailableError(f"SQLite read query failed: {exc}") from exc

    def close(self) -> None:
        """Close the active SQLite connection cleanly."""
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def __enter__(self) -> StudioDatabase:
        """Enter context manager returning ``self``."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Close database connection cleanly upon context exit."""
        self.close()


__all__ = [
    "StudioDatabase",
    "get_studio_state_path",
]
