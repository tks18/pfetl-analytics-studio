"""Minimal data-boundary coercion helpers for DB driver rows and scalars.

Owns
----
- Normalizing raw driver scalar values (NaN/non-finite floats, dates, text)
  into ``TabularScalar`` and ``MutableTabularRow`` at the adapter boundary.

Does not own
-------------
- Domain analytical semantics, completeness rules, or financial calculations.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import date, datetime
from decimal import Decimal

from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar


def normalize_db_scalar(value: object) -> TabularScalar:
    """Normalize a raw database driver cell value into ``TabularScalar``.

    Parameters
    ----------
    value : object
        Raw scalar cell emitted by DuckDB or SQLite.

    Returns
    -------
    TabularScalar
        Normalized scalar with non-finite floats coerced to ``None``.
    """
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, (int, str, date, datetime, Decimal)):
        return value
    return str(value)


def normalize_driver_row(
    columns: Sequence[str],
    values: Sequence[object],
) -> MutableTabularRow:
    """Map column names and raw driver values into a ``MutableTabularRow``.

    Parameters
    ----------
    columns : Sequence[str]
        Ordered column names from cursor/relation description.
    values : Sequence[object]
        Ordered raw driver cell values for one row.

    Returns
    -------
    MutableTabularRow
        Column-keyed row containing normalized ``TabularScalar`` values.
    """
    return {col: normalize_db_scalar(val) for col, val in zip(columns, values, strict=True)}


def normalize_text(value: object) -> str | None:
    """Normalize a raw scalar to stripped non-empty text or ``None``."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def normalize_iso_date(value: object) -> date | None:
    """Normalize a raw ``date``, ``datetime``, or ISO-8601 string to ``date``."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        cleaned = value.strip()
        if not cleaned:
            return None
        try:
            return date.fromisoformat(cleaned[:10])
        except ValueError:
            return None
    return None


__all__ = [
    "normalize_db_scalar",
    "normalize_driver_row",
    "normalize_iso_date",
    "normalize_text",
]
