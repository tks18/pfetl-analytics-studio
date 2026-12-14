"""Typed models, enums, and structured diagnostics for the PFETL surface catalog."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts.json import JsonObject
from pfetl_analytics_studio.data.errors import ControlPlaneState, WarehouseState
from pfetl_analytics_studio.profile import ProfileDriftStatus


def _empty_str_list() -> list[str]:
    """Create a typed empty list of strings."""
    return []


def _empty_structured_diag_list() -> list[CompatibilityDiagnostic]:
    """Create a typed empty list of structured compatibility diagnostics."""
    return []


class SurfaceLayer(StrEnum):
    """Architectural storage layer for an upstream PFETL table."""

    BRONZE = "bronze"
    SILVER = "silver"
    GOLD = "gold"
    META = "meta"
    CONTROL_PLANE = "control_plane"


class SurfaceUsageCategory(StrEnum):
    """Explicit Studio consumer classification for upstream surfaces."""

    ANALYTICAL = "ANALYTICAL"
    DRILL = "DRILL"
    OPERATIONS = "OPERATIONS"
    EVIDENCE = "EVIDENCE"
    NOT_USED_WITH_REASON = "NOT_USED_WITH_REASON"


class CompatibilityStatus(StrEnum):
    """Overall Studio compatibility evaluation against the upstream PFETL surface."""

    COMPATIBLE = "COMPATIBLE"
    DEGRADED = "DEGRADED"
    INCOMPATIBLE = "INCOMPATIBLE"


@dataclass(frozen=True)
class CompatibilityDiagnostic:
    """Machine-readable compatibility finding for presentation and telemetry."""

    code: str
    status: CompatibilityStatus
    surface: str
    column: str | None = None
    message: str = ""


class SurfaceSpec(BaseModel):
    """Authoritative metadata classification specification for one upstream PFETL surface."""

    model_config = ConfigDict(frozen=True)

    physical_name: str
    layer: SurfaceLayer
    domain: str
    grain: str
    producer: str
    usage: SurfaceUsageCategory
    purpose: str
    required_columns: tuple[str, ...] = ()
    primary_filters: tuple[str, ...] = ()
    required: bool = True


@dataclass(frozen=True)
class ColumnInfo:
    """Physical database column metadata discovered at runtime."""

    name: str
    data_type: str
    nullable: bool = True


@dataclass(frozen=True)
class CatalogEntry:
    """Discovered upstream table entry merged with runtime contracts and classification."""

    schema_name: str
    table_name: str
    physical_name: str
    layer: SurfaceLayer
    domain: str
    grain: str
    producer: str
    columns: list[ColumnInfo]
    row_count: int | None
    classification: SurfaceUsageCategory | None
    spec: SurfaceSpec | None


@dataclass(frozen=True)
class CatalogSnapshot:
    """Lightweight immutable session capability read model built from discovery."""

    surfaces: frozenset[str]
    columns: Mapping[str, frozenset[str]]
    row_counts: Mapping[str, int | None]

    @classmethod
    def from_entries(cls, entries: Mapping[str, CatalogEntry]) -> CatalogSnapshot:
        """Construct an immutable ``CatalogSnapshot`` from discovered ``CatalogEntry`` rows."""
        surfaces = frozenset(entries.keys())
        columns = {
            phys: frozenset(col.name for col in entry.columns) for phys, entry in entries.items()
        }
        row_counts = {phys: entry.row_count for phys, entry in entries.items()}
        return cls(surfaces=surfaces, columns=columns, row_counts=row_counts)

    def has_surface(self, physical_name: str) -> bool:
        """Return True if ``physical_name`` (e.g. ``gold.core_monthly_fact``) was discovered."""
        return physical_name in self.surfaces

    def has_column(self, physical_name: str, column_name: str) -> bool:
        """Return True if ``column_name`` exists on ``physical_name`` in this snapshot."""
        return column_name in self.columns.get(physical_name, frozenset())

    def row_count(self, physical_name: str) -> int | None:
        """Return cached row count for ``physical_name`` if available."""
        return self.row_counts.get(physical_name)


@dataclass(frozen=True)
class CompatibilityReport:
    """Structured compatibility report distinguishing missing, unexpected, and degraded surfaces."""

    status: CompatibilityStatus
    is_compatible: bool
    warehouse_state: WarehouseState
    control_plane_state: ControlPlaneState
    total_expected: int
    total_discovered: int
    layer_counts: dict[SurfaceLayer, int]
    supported_surfaces: list[str]
    missing_required_surfaces: list[str]
    unexpected_new_surfaces: list[str]
    missing_required_columns: dict[str, list[str]]
    extra_columns: dict[str, list[str]]
    diagnostics: list[str]
    structured_diagnostics: list[CompatibilityDiagnostic] = field(
        default_factory=_empty_structured_diag_list
    )


@dataclass(frozen=True)
class RunProvenance:
    """Immutable run execution provenance and parsed configuration/rules snapshots."""

    run_id: str
    started_at: datetime | None
    finished_at: datetime | None
    status: str | None
    commit_state: str | None
    application_version: str | None
    schema_version: str | None
    settings_snapshot_id: str | None
    rules_snapshot_id: str | None
    settings_payload: JsonObject | None
    rules_payload: JsonObject | None
    has_settings_snapshot: bool
    has_rules_snapshot: bool
    has_execution_log: bool
    is_complete: bool
    diagnostics: list[str] = field(default_factory=_empty_str_list)


@dataclass(frozen=True)
class DriftCheckResult:
    """Comparison outcome between current profile TOMLs and historical run snapshots."""

    status: ProfileDriftStatus
    details: list[str] = field(default_factory=_empty_str_list)


__all__ = [
    "CatalogEntry",
    "CatalogSnapshot",
    "ColumnInfo",
    "CompatibilityDiagnostic",
    "CompatibilityReport",
    "CompatibilityStatus",
    "DriftCheckResult",
    "RunProvenance",
    "SurfaceLayer",
    "SurfaceSpec",
    "SurfaceUsageCategory",
]
