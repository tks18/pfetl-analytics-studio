"""Warehouse & SQL Explorer analytics service, DTOs, and query helpers.

Owns
----
- `ExplorerAnalytics` and explorer DTOs (`CatalogFilter`, `CatalogCoverageSummary`,
  `CatalogBrowseResult`, `SurfaceColumnFilter`, `TablePreviewResult`,
  `GuidedSortSpec`, `ChartRecommendation`, `ChartSuggestion`, `GuidedQuery`,
  `GuidedQueryResult`, `SqlQueryRequest`, `SqlQueryResult`).
- Read-only catalog browsing, guided query compilation, and SQL execution helpers.

Does not own
------------
- NiceGUI explorer view components (`pages/explorer.py`, `pages/explorer_views.py`).
"""

from __future__ import annotations

from pfetl_analytics_studio.analytics.explorer.models import (
    CatalogBrowseResult,
    CatalogCoverageSummary,
    CatalogFilter,
    ChartRecommendation,
    ChartSuggestion,
    GuidedQuery,
    GuidedQueryResult,
    GuidedSortSpec,
    SqlQueryRequest,
    SqlQueryResult,
    SurfaceColumnFilter,
    TablePreviewResult,
)
from pfetl_analytics_studio.analytics.explorer.service import ExplorerAnalytics

__all__ = [
    "CatalogBrowseResult",
    "CatalogCoverageSummary",
    "CatalogFilter",
    "ChartRecommendation",
    "ChartSuggestion",
    "ExplorerAnalytics",
    "GuidedQuery",
    "GuidedQueryResult",
    "GuidedSortSpec",
    "SqlQueryRequest",
    "SqlQueryResult",
    "SurfaceColumnFilter",
    "TablePreviewResult",
]
