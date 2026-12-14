"""Bounded SQL query parameter contracts for Studio data-access ports.

Represents
----------
- ``QueryScalar``: exact bound-parameter scalar values accepted by DuckDB and
  SQLite readers.
- ``QueryParams``: positional sequence or named mapping of ``QueryScalar``.

May be used for
---------------
- ``DuckDBQueryPort``, ``ControlPlaneReader``, and typed query helper signatures.

Must not be used for
--------------------
- Unvalidated user-controlled SQL strings or arbitrary Python objects.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date, datetime
from decimal import Decimal

type QueryScalar = str | int | float | bool | date | datetime | Decimal | None
type QueryParams = Sequence[QueryScalar] | Mapping[str, QueryScalar]

__all__ = [
    "QueryParams",
    "QueryScalar",
]
