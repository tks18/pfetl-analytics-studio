"""Semantic dataset registry subpackage for approved analytical surfaces.

Owns
----
- ``DatasetSpec`` frozen metadata contract defining safe grain, date column,
  dimensions, and filter mappings.
- ``DatasetRegistry``, ``FOUNDATIONAL_DATASETS``, and ``DEFAULT_DATASETS`` across
  Household, Wealth, Investments, and Tax domains.

Does not own
------------
- Physical table schema discovery (owned by ``data/catalog``).
- Metric definitions and additivity rules (owned by ``semantic/metrics``).
"""

from __future__ import annotations

from pfetl_analytics_studio.semantic.datasets.contracts import DatasetSpec
from pfetl_analytics_studio.semantic.datasets.registry import (
    DEFAULT_DATASETS,
    FOUNDATIONAL_DATASETS,
    DatasetRegistry,
)

__all__ = [
    "DEFAULT_DATASETS",
    "FOUNDATIONAL_DATASETS",
    "DatasetRegistry",
    "DatasetSpec",
]
