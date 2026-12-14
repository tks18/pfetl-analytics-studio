"""Bounded tabular cell and row contracts for dynamic query/explorer surfaces.

Represents
----------
- ``TabularScalar``: exact scalar types emitted by Studio's DuckDB and SQLite
  readers (``str``, ``int``, ``float``, ``bool``, ``date``, ``datetime``,
  ``Decimal``, ``None``).
- ``TabularRow``: read-only mapping of column names to ``TabularScalar``.
- ``MutableTabularRow``: adapter-boundary mutable row dictionary.

May be used for
---------------
- Explorer arbitrary-surface previews, generic table components, and raw
  adapter-boundary row mapping prior to domain DTO construction.

Must not be used for
--------------------
- Domain analytics service return types where a concrete frozen dataclass
  or Pydantic model belongs.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime
from decimal import Decimal

type TabularScalar = str | int | float | bool | date | datetime | Decimal | None
type TabularRow = Mapping[str, TabularScalar]
type MutableTabularRow = dict[str, TabularScalar]

__all__ = [
    "MutableTabularRow",
    "TabularRow",
    "TabularScalar",
]
