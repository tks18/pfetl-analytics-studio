"""Reusable presentation components for Studio analytical workspaces.

Owns
----
- Standardized six-state views (`loading`, `empty`, `unavailable`, `locked`, `incompatible`,
  `failed`) and semantically distinct `EmptyStateReason` messages.
- Workspace/section header and provenance strip primitives (`headers`).
- Chart panel and bounded table wrappers (`charts`, `tables`).
- NiceGUI event payload narrowing (`events`) and async section loading (`async_loader`).

Does not own
------------
- Domain-specific layouts (`presentation.pages.*`) or DuckDB/SQLite queries.
"""

from __future__ import annotations

from pfetl_analytics_studio.presentation.components.async_loader import (
    AsyncSectionStatus,
    run_async_section,
)
from pfetl_analytics_studio.presentation.components.charts import chart_panel, render_figure_spec
from pfetl_analytics_studio.presentation.components.events import (
    extract_event_value,
    extract_row_payload,
    extract_select_value,
    extract_tab_id,
    extract_text_value,
)
from pfetl_analytics_studio.presentation.components.headers import (
    BadgeTone,
    SectionMeta,
    kpi_card,
    render_provenance_strip,
    render_section_header,
    render_workspace_header,
    status_badge,
)
from pfetl_analytics_studio.presentation.components.states import (
    EmptyStateReason,
    PageStateKind,
    empty_state_panel,
    error_state_panel,
    incompatible_state_panel,
    loading_state_card,
    locked_state_panel,
    render_state_view,
    unavailable_state_panel,
)
from pfetl_analytics_studio.presentation.components.tables import (
    TableColumnSpec,
    TableConfig,
    render_data_table,
)

__all__ = [
    "AsyncSectionStatus",
    "BadgeTone",
    "EmptyStateReason",
    "PageStateKind",
    "SectionMeta",
    "TableColumnSpec",
    "TableConfig",
    "chart_panel",
    "empty_state_panel",
    "error_state_panel",
    "extract_event_value",
    "extract_row_payload",
    "extract_select_value",
    "extract_tab_id",
    "extract_text_value",
    "incompatible_state_panel",
    "kpi_card",
    "loading_state_card",
    "locked_state_panel",
    "render_data_table",
    "render_figure_spec",
    "render_provenance_strip",
    "render_section_header",
    "render_state_view",
    "render_workspace_header",
    "run_async_section",
    "status_badge",
    "unavailable_state_panel",
]
