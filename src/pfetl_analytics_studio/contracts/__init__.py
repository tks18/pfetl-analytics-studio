"""Shared typed contract foundation for PFETL Analytics Studio.

Owns
----
- Cross-cutting JSON, tabular, query-parameter, semantic identifier, callback,
  narrowing, and suppression-allowlist contracts.

Does not own
-------------
- Domain-specific analytics DTOs, SQL queries, NiceGUI components, or
  presentation view models.
"""

from __future__ import annotations

from pfetl_analytics_studio.contracts.allowlist import (
    SuppressionAllowlist,
    SuppressionAllowlistEntry,
    SuppressionCategory,
    SuppressionChecker,
)
from pfetl_analytics_studio.contracts.callbacks import AsyncVoidHandler, SyncVoidHandler
from pfetl_analytics_studio.contracts.identifiers import (
    BlockId,
    CurrencyCode,
    DatasetId,
    MetricId,
    MonetaryAmount,
    PercentageValue,
    ProfileId,
    RatioValue,
    ReportId,
    RunId,
    SavedViewId,
    SurfaceId,
    VisualId,
)
from pfetl_analytics_studio.contracts.json import JsonObject, JsonScalar, JsonValue
from pfetl_analytics_studio.contracts.query import QueryParams, QueryScalar
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularRow, TabularScalar

__all__ = [
    "AsyncVoidHandler",
    "BlockId",
    "CurrencyCode",
    "DatasetId",
    "JsonObject",
    "JsonScalar",
    "JsonValue",
    "MetricId",
    "MonetaryAmount",
    "MutableTabularRow",
    "PercentageValue",
    "ProfileId",
    "QueryParams",
    "QueryScalar",
    "VisualId",
    "RatioValue",
    "ReportId",
    "RunId",
    "SavedViewId",
    "SuppressionAllowlist",
    "SuppressionAllowlistEntry",
    "SuppressionCategory",
    "SuppressionChecker",
    "SurfaceId",
    "SyncVoidHandler",
    "TabularRow",
    "TabularScalar",
]
