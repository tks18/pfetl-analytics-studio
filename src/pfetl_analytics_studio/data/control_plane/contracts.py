"""Typed Control Plane SQLite query port contract.

Owns
----
- ``ControlPlaneQueryPort`` structural protocol for read-only Control Plane reads.

Does not own
-------------
- DuckDB warehouse connections or concrete SQLite connection management.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Protocol

import polars as pl

from pfetl_analytics_studio.contracts.query import QueryParams
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar
from pfetl_analytics_studio.data.errors import ControlPlaneState


class ControlPlaneQueryPort(Protocol):
    """Read-only SQLite Control Plane query protocol.

    Notes
    -----
    - Expected store: PFETL SQLite Control Plane opened in ``?mode=ro`` with
      ``PRAGMA query_only = ON;``.
    - Error behaviour: raises ``DatabaseNotFoundError``, ``DatabaseCorruptedError``,
      ``ReadOnlyViolationError``, or ``PFETLDataAccessError``.
    """

    def get_state(self) -> ControlPlaneState:
        """Return Control Plane availability state."""
        ...

    def is_available(self) -> bool:
        """Return True if Control Plane database is readable."""
        ...

    def fetch_df(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> pl.DataFrame:
        """Execute read-only SQL returning a Polars DataFrame."""
        ...

    def fetch_all(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[dict[str, Any]]:
        """Execute read-only SQL returning column-keyed dicts."""
        ...

    def fetch_one(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> dict[str, Any] | None:
        """Execute read-only SQL returning the first row dict or None."""
        ...

    def fetch_scalar(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> Any:
        """Execute read-only SQL returning a single scalar."""
        ...

    def fetch_all_rows(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[MutableTabularRow]:
        """Execute read-only SQL returning normalized tabular rows."""
        ...

    def fetch_one_row(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> MutableTabularRow | None:
        """Execute read-only SQL returning the first normalized row or None."""
        ...

    def fetch_scalar_value(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> TabularScalar:
        """Execute read-only SQL returning a single normalized scalar."""
        ...

    def table_exists(self, table: str) -> bool:
        """Check whether ``table`` exists in the Control Plane SQLite database."""
        ...

    def export_csv_file(
        self,
        sql: str,
        target_path: Path,
        params: QueryParams = (),
    ) -> int:
        """Stream a read-only Control Plane query to CSV on disk."""
        ...

    def bounded_preview(
        self,
        table: str,
        limit: int = 100,
    ) -> pl.DataFrame:
        """Fetch a bounded preview DataFrame for a Control Plane table."""
        ...


class TypedControlPlaneQueryPort(Protocol):
    """Strict zero-``Any`` SQLite Control Plane query protocol for typed consumers."""

    def get_state(self) -> ControlPlaneState:
        """Return Control Plane availability state."""
        ...

    def is_available(self) -> bool:
        """Return True if Control Plane database is readable."""
        ...

    def fetch_df(self, sql: str, params: QueryParams = ()) -> pl.DataFrame:
        """Execute read-only SQL returning a Polars DataFrame."""
        ...

    def fetch_all_rows(self, sql: str, params: QueryParams = ()) -> list[MutableTabularRow]:
        """Execute read-only SQL returning normalized ``MutableTabularRow`` rows."""
        ...

    def fetch_one_row(self, sql: str, params: QueryParams = ()) -> MutableTabularRow | None:
        """Execute read-only SQL returning the first normalized row or None."""
        ...

    def fetch_scalar_value(self, sql: str, params: QueryParams = ()) -> TabularScalar:
        """Execute read-only SQL returning a single normalized ``TabularScalar``."""
        ...

    def table_exists(self, table: str) -> bool:
        """Check whether ``table`` exists in the Control Plane SQLite database."""
        ...


__all__ = ["ControlPlaneQueryPort", "TypedControlPlaneQueryPort"]
