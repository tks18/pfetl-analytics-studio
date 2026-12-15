"""Reusable presentation components for Studio analytical workspaces.

Owns
----
- Typed view models (`KpiViewModel`, `ComparisonViewModel`, `InsightItem`,
  `ChartPanelModel`, `MethodologyInfo`, `ProvenanceSummary`).
- Standardized KPI cards, comparison cards, KPI/insight strips (`cards`).
- Chart panels and semantic chart grids (`charts`).
- Bounded tables and table panels (`tables`), filter bars (`filters`), dialogs (`dialogs`).
- Six-state lifecycle views (`states`), headers/disclosures (`headers`), event narrowing
  (`events`), and async loading hooks (`async_loader`).

Does not own
------------
- Domain-specific layouts (`presentation.pages.*`) or DuckDB/SQLite queries.
"""

from __future__ import annotations

from pfetl_analytics_studio.presentation.components.async_loader import (
    AsyncSectionStatus,
    LazyTabController,
    LoadingPhase,
    SectionLoadOptions,
    SectionTask,
    run_async_section,
    run_progressive_sections,
)
from pfetl_analytics_studio.presentation.components.cards import (
    BadgeTone,
    kpi_card,
    render_comparison_kpi_card,
    render_insight_strip,
    render_kpi_card,
    render_kpi_strip,
    status_badge,
)
from pfetl_analytics_studio.presentation.components.charts import (
    chart_panel,
    render_chart_grid,
    render_chart_panel,
    render_figure_spec,
)
from pfetl_analytics_studio.presentation.components.dialogs import render_detail_dialog
from pfetl_analytics_studio.presentation.components.events import (
    VisualSelection,
    extract_event_value,
    extract_row_payload,
    extract_select_value,
    extract_tab_id,
    extract_text_value,
    normalize_plotly_click_event,
)
from pfetl_analytics_studio.presentation.components.filters import (
    FilterBarSpec,
    FilterChoiceSpec,
    render_filter_bar,
)
from pfetl_analytics_studio.presentation.components.headers import (
    SectionMeta,
    render_methodology_disclosure,
    render_provenance_bar,
    render_provenance_strip,
    render_section_header,
    render_workspace_header,
)
from pfetl_analytics_studio.presentation.components.interaction import (
    InteractionDispatcher,
    LocalInteractionState,
    ScopedSelection,
    render_interaction_chips,
)
from pfetl_analytics_studio.presentation.components.models import (
    ChartGridLayout,
    ChartHeightRole,
    ChartPanelModel,
    ComparisonViewModel,
    ComponentDensity,
    InsightItem,
    KpiViewModel,
    MethodologyInfo,
    ProvenanceSummary,
    VisualActionKind,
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
    render_table_panel,
)

__all__ = [
    "AsyncSectionStatus",
    "BadgeTone",
    "ChartGridLayout",
    "ChartHeightRole",
    "ChartPanelModel",
    "ComparisonViewModel",
    "ComponentDensity",
    "EmptyStateReason",
    "FilterBarSpec",
    "FilterChoiceSpec",
    "InsightItem",
    "InteractionDispatcher",
    "KpiViewModel",
    "LazyTabController",
    "LoadingPhase",
    "LocalInteractionState",
    "MethodologyInfo",
    "PageStateKind",
    "ProvenanceSummary",
    "ScopedSelection",
    "SectionLoadOptions",
    "SectionMeta",
    "SectionTask",
    "TableColumnSpec",
    "TableConfig",
    "VisualActionKind",
    "VisualSelection",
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
    "normalize_plotly_click_event",
    "render_chart_grid",
    "render_chart_panel",
    "render_comparison_kpi_card",
    "render_data_table",
    "render_detail_dialog",
    "render_figure_spec",
    "render_filter_bar",
    "render_insight_strip",
    "render_interaction_chips",
    "render_kpi_card",
    "render_kpi_strip",
    "render_methodology_disclosure",
    "render_provenance_bar",
    "render_provenance_strip",
    "render_section_header",
    "render_state_view",
    "render_table_panel",
    "render_workspace_header",
    "run_async_section",
    "run_progressive_sections",
    "status_badge",
    "unavailable_state_panel",
]
