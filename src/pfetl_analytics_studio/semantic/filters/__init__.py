"""Whitelisted filter contracts, normalization, UI chips, and bound SQL compilation.

Owns
----
- ``FilterField``, ``FilterOperator``, ``FilterSpec``, ``FilterSet``, and
  ``FilterChip`` immutable models.
- Stable canonical cache key serialization for filter sets.
- Parameterized SQL ``WHERE`` clause compilation restricted strictly to
  whitelisted columns.
- Read-only distinct filter option discovery via ``FilterCatalogResolver``.

Does not own
------------
- Arbitrary user SQL generation or database connections.
"""

from __future__ import annotations

from pfetl_analytics_studio.semantic.filters.catalog import (
    FilterCatalogOptions,
    FilterCatalogResolver,
)
from pfetl_analytics_studio.semantic.filters.compiler import compile_filter_clause
from pfetl_analytics_studio.semantic.filters.models import (
    FilterChip,
    FilterField,
    FilterOperator,
    FilterScalar,
    FilterSet,
    FilterSpec,
)

__all__ = [
    "FilterCatalogOptions",
    "FilterCatalogResolver",
    "FilterChip",
    "FilterField",
    "FilterOperator",
    "FilterScalar",
    "FilterSet",
    "FilterSpec",
    "compile_filter_clause",
]
