"""Parameterized SQL ``WHERE`` clause compilation for whitelisted filters."""

from __future__ import annotations

import re
from collections.abc import Mapping

from pfetl_analytics_studio.semantic.filters.models import (
    FilterField,
    FilterOperator,
    FilterScalar,
    FilterSet,
)

_COLUMN_IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _quote_column_reference(col_ref: str) -> str:
    """Safely quote a validated ``col`` or ``alias.col`` SQL column expression."""
    parts = col_ref.split(".")
    if len(parts) == 1:
        col = parts[0]
        if not _COLUMN_IDENTIFIER_RE.match(col):
            raise ValueError(f"Unsafe SQL column reference rejected: {col_ref!r}")
        return f'"{col}"'
    if len(parts) == 2:
        alias, col = parts
        if not _COLUMN_IDENTIFIER_RE.match(alias) or not _COLUMN_IDENTIFIER_RE.match(col):
            raise ValueError(f"Unsafe SQL column reference rejected: {col_ref!r}")
        return f'"{alias}"."{col}"'
    raise ValueError(f"Unsupported SQL column reference format: {col_ref!r}")


def compile_filter_clause(
    filter_set: FilterSet,
    column_map: Mapping[FilterField, str],
) -> tuple[str, list[FilterScalar]]:
    """Compile a ``FilterSet`` into a parameterized SQL predicate and parameter list.

    Parameters
    ----------
    filter_set : FilterSet
        Normalized active filters to compile.
    column_map : Mapping[FilterField, str]
        Whitelisted mapping from ``FilterField`` to target table column names.

    Returns
    -------
    tuple[str, list[FilterScalar]]
        Tuple of ``(sql_where_fragment_without_WHERE, bound_params)``. Returns
        ``("1 = 1", [])`` when no filters are active.
    """
    if not filter_set.filters:
        return "1 = 1", []

    filter_set.validate_for(column_map.keys())
    clauses: list[str] = []
    params: list[FilterScalar] = []

    for spec in filter_set.filters:
        quoted_col = _quote_column_reference(column_map[spec.field])
        if spec.operator == FilterOperator.IS_NULL:
            clauses.append(f"{quoted_col} IS NULL")
        elif spec.operator == FilterOperator.IS_NOT_NULL:
            clauses.append(f"{quoted_col} IS NOT NULL")
        elif (
            spec.operator == FilterOperator.EQ
            and spec.value is not None
            and not isinstance(spec.value, tuple)
        ):
            clauses.append(f"{quoted_col} = ?")
            params.append(spec.value)
        elif (
            spec.operator == FilterOperator.GTE
            and spec.value is not None
            and not isinstance(spec.value, tuple)
        ):
            clauses.append(f"{quoted_col} >= ?")
            params.append(spec.value)
        elif (
            spec.operator == FilterOperator.LTE
            and spec.value is not None
            and not isinstance(spec.value, tuple)
        ):
            clauses.append(f"{quoted_col} <= ?")
            params.append(spec.value)
        elif (
            spec.operator == FilterOperator.CONTAINS
            and spec.value is not None
            and not isinstance(spec.value, tuple)
        ):
            clauses.append(f"LOWER(CAST({quoted_col} AS VARCHAR)) LIKE ?")
            params.append(f"%{str(spec.value).lower()}%")
        elif spec.operator == FilterOperator.BETWEEN and isinstance(spec.value, tuple):
            clauses.append(f"{quoted_col} BETWEEN ? AND ?")
            params.extend([spec.value[0], spec.value[1]])
        elif spec.operator == FilterOperator.IN and isinstance(spec.value, tuple):
            placeholders = ", ".join("?" for _ in spec.value)
            clauses.append(f"{quoted_col} IN ({placeholders})")
            params.extend(spec.value)

    return " AND ".join(clauses), params


__all__ = ["compile_filter_clause"]
