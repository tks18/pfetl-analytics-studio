"""Core report registry types shared by `reports/registry.py` and `reports/templates/`.

Owns
----
- `DuplicateReportRegistrationError`, `ReportSourceKind`, `ReportSourceContext`,
  `BlockSourceExecutor`, `RegisteredBlockSource`, and `ReportRegistry`.

Does not own
------------
- Built-in template registration (`reports/templates/`) or `OverviewService` queries.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.context import AppContext
from pfetl_analytics_studio.data import QueryCache
from pfetl_analytics_studio.reports.models import (
    RenderedChartBlock,
    RenderedKPIGroupBlock,
    RenderedTableBlock,
    ReportContext,
    ReportDefinition,
)


class DuplicateReportRegistrationError(ValueError):
    """Raised when attempting to register a duplicate report source or template ID."""


class ReportSourceKind(StrEnum):
    """Supported analytical block source categories."""

    KPI_GROUP = "kpi_group"
    CHART = "chart"
    TABLE = "table"


@dataclass(frozen=True)
class ReportSourceContext:
    """Execution parameters passed to a registered analytical block source."""

    app_context: AppContext
    report_context: ReportContext
    cache: QueryCache
    title_override: str = ""
    max_rows: int = 200


BlockSourceExecutor = Callable[
    [ReportSourceContext, str],
    RenderedKPIGroupBlock | RenderedChartBlock | RenderedTableBlock,
]


class RegisteredBlockSource(BaseModel):
    """Metadata and callable binding for a single registered report block source."""

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    source_id: str
    kind: ReportSourceKind
    title: str
    description: str = ""
    source_tables: tuple[str, ...] = ()
    executor: BlockSourceExecutor


class ReportRegistry:
    """Thread-safe registry of analytical block sources and built-in report definitions."""

    def __init__(self) -> None:
        self._sources: dict[str, RegisteredBlockSource] = {}
        self._definitions: dict[str, ReportDefinition] = {}

    def register_source(self, source: RegisteredBlockSource) -> None:
        """Register an analytical block source, rejecting duplicate `source_id`."""
        if source.source_id in self._sources:
            raise DuplicateReportRegistrationError(
                f"Report source '{source.source_id}' is already registered."
            )
        self._sources[source.source_id] = source

    def get_source(self, source_id: str) -> RegisteredBlockSource | None:
        """Return registered block source by `source_id`, or `None` if unknown."""
        return self._sources.get(source_id)

    def list_sources(
        self, kind: ReportSourceKind | None = None
    ) -> tuple[RegisteredBlockSource, ...]:
        """List all registered block sources, optionally filtered by kind."""
        items = list(self._sources.values())
        if kind is not None:
            items = [s for s in items if s.kind == kind]
        return tuple(sorted(items, key=lambda s: s.source_id))

    def list_editor_catalog(self) -> dict[ReportSourceKind, tuple[RegisteredBlockSource, ...]]:
        """Return registered block sources grouped by `ReportSourceKind` for the editor."""
        return {kind: self.list_sources(kind) for kind in ReportSourceKind}

    def register_definition(self, definition: ReportDefinition) -> None:
        """Register a built-in/fixture `ReportDefinition`, rejecting duplicate `id`."""
        if definition.id in self._definitions:
            raise DuplicateReportRegistrationError(
                f"Report definition '{definition.id}' is already registered."
            )
        self._definitions[definition.id] = definition

    def get_definition(self, definition_id: str) -> ReportDefinition | None:
        """Return registered `ReportDefinition` by `id`, or `None` if unknown."""
        return self._definitions.get(definition_id)

    def list_definitions(self, *, builtin_only: bool = False) -> tuple[ReportDefinition, ...]:
        """List registered report definitions sorted by narrative display order then name."""
        items = list(self._definitions.values())
        if builtin_only:
            items = [d for d in items if d.builtin]
        return tuple(sorted(items, key=lambda d: (d.display_order, d.name)))
