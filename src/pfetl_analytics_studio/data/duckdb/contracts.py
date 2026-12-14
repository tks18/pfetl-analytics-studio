"""Typed DuckDB query ports and SQL identifier validation contracts.

Owns
----
- ``DuckDBQueryPort`` and ``DuckDBSessionPort`` structural protocols.
- Strict SQL identifier validation (``validate_identifier``).

Does not own
-------------
- Concrete DuckDB driver connections or SQLite Control Plane reads.
"""

from __future__ import annotations

import re
from collections.abc import Generator
from pathlib import Path
from typing import Any, Protocol

import polars as pl

from pfetl_analytics_studio.contracts.query import QueryParams
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar
from pfetl_analytics_studio.data.errors import WarehouseState

IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def validate_identifier(name: str) -> str:
    """Validate that a SQL identifier contains only alphanumeric characters and underscores.

    Parameters
    ----------
    name : str
        Schema, table, or column identifier.

    Returns
    -------
    str
        Validated identifier string.

    Raises
    ------
    ValueError
        If the identifier contains illegal characters or is empty.
    """
    clean_name = name.strip()
    if not clean_name or not IDENTIFIER_PATTERN.match(clean_name):
        raise ValueError(f"Security violation: Invalid SQL identifier '{name}'.")
    return clean_name


class DuckDBQueryPort(Protocol):
    """Read-only DuckDB query protocol satisfied by ``DuckDBReader`` and ``DuckDBSession``.

    Notes
    -----
    - Expected store: PFETL DuckDB warehouse (``read_only=True``).
    - Legacy row return shape (``dict[str, Any]``) is retained temporarily for
      existing domain query callers; typed consumers should depend on
      ``TypedDuckDBQueryPort``.
    """

    def get_state(self) -> WarehouseState:
        """Return warehouse availability state."""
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
        """Execute read-only SQL returning a single scalar value."""
        ...

    def table_exists(self, schema: str, table: str) -> bool:
        """Check whether ``schema.table`` exists in DuckDB."""
        ...


class TypedDuckDBQueryPort(Protocol):
    """Strict zero-``Any`` read-only DuckDB query protocol for typed consumers.

    Notes
    -----
    - Expected store: PFETL DuckDB warehouse (``read_only=True``).
    - Error behaviour: raises ``PFETLLockedError``, ``DatabaseNotFoundError``,
      ``DatabaseCorruptedError``, ``ReadOnlyViolationError``, or ``PFETLDataAccessError``.
    """

    def get_state(self) -> WarehouseState:
        """Return warehouse availability state."""
        ...

    def fetch_df(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> pl.DataFrame:
        """Execute read-only SQL returning a Polars DataFrame."""
        ...

    def fetch_all_rows(
        self,
        sql: str,
        params: QueryParams = (),
    ) -> list[MutableTabularRow]:
        """Execute read-only SQL returning normalized ``MutableTabularRow`` rows."""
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
        """Execute read-only SQL returning a single normalized ``TabularScalar``."""
        ...

    def table_exists(self, schema: str, table: str) -> bool:
        """Check whether ``schema.table`` exists in DuckDB."""
        ...


class DuckDBSessionPort(DuckDBQueryPort, Protocol):
    """Extended read-only session protocol supporting chunked streaming and CSV export."""

    def iter_dict_chunks(
        self,
        sql: str,
        params: QueryParams = (),
        *,
        chunk_size: int = 2000,
    ) -> Generator[list[dict[str, Any]]]:
        """Stream query rows in bounded chunks."""
        ...

    def export_csv_file(
        self,
        sql: str,
        target_path: Path,
        params: QueryParams = (),
    ) -> int:
        """Export a read-only query to CSV on disk."""
        ...


__all__ = [
    "IDENTIFIER_PATTERN",
    "DuckDBQueryPort",
    "DuckDBSessionPort",
    "TypedDuckDBQueryPort",
    "validate_identifier",
]
