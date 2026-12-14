"""Unit tests for ``semantic.filters`` normalization, chips, and SQL compilation."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from pfetl_analytics_studio.semantic.filters import (
    FilterField,
    FilterOperator,
    FilterSet,
    FilterSpec,
    compile_filter_clause,
)


def test_filter_set_canonical_sorting_and_chips() -> None:
    """Permuted filters produce identical canonical cache keys and readable chips."""
    f1 = FilterSpec(
        field=FilterField.SECTOR,
        operator=FilterOperator.IN,
        value=("IT", "Finance", "IT"),
    )
    f2 = FilterSpec(
        field=FilterField.IS_CORE_EXPENSE,
        operator=FilterOperator.EQ,
        value=True,
    )
    set_a = FilterSet(filters=(f1, f2))
    set_b = FilterSet(filters=(f2, f1))

    assert set_a.cache_key() == set_b.cache_key()
    assert len(set_a.to_chips()) == 2
    assert set_a.without_field(FilterField.SECTOR).filters == (f2,)


def test_filter_spec_rejects_invalid_arities() -> None:
    """Reject incompatible value arities per operator."""
    with pytest.raises(ValidationError, match="does not accept a filter value"):
        FilterSpec(field=FilterField.SECTOR, operator=FilterOperator.IS_NULL, value="IT")
    with pytest.raises(ValidationError, match="2-tuple"):
        FilterSpec(field=FilterField.FY, operator=FilterOperator.BETWEEN, value=("2024",))


def test_compile_filter_clause_whitelist_and_operators() -> None:
    """Compile parameterized SQL safely and reject unsafe column names."""
    empty_sql, empty_params = compile_filter_clause(FilterSet(), {FilterField.SECTOR: "SECTOR"})
    assert empty_sql == "1 = 1"
    assert empty_params == []

    fset = FilterSet(
        filters=(
            FilterSpec(field=FilterField.SECTOR, operator=FilterOperator.CONTAINS, value="Tech"),
            FilterSpec(
                field=FilterField.FY,
                operator=FilterOperator.BETWEEN,
                value=(date(2024, 4, 1), date(2025, 3, 31)),
            ),
        )
    )
    sql, params = compile_filter_clause(
        fset,
        {FilterField.SECTOR: "p.SECTOR", FilterField.FY: "FY"},
    )
    assert '"FY" BETWEEN ? AND ?' in sql
    assert 'LOWER(CAST("p"."SECTOR" AS VARCHAR)) LIKE ?' in sql
    assert params == [date(2024, 4, 1), date(2025, 3, 31), "%tech%"]

    with pytest.raises(ValueError, match="Unsafe SQL column reference"):
        compile_filter_clause(
            FilterSet(filters=(FilterSpec(field=FilterField.SECTOR, value="IT"),)),
            {FilterField.SECTOR: "SECTOR; DROP TABLE"},
        )
