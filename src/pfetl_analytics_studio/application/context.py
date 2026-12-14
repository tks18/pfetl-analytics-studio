"""Immutable global application context contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from pfetl_analytics_studio.application.profile import PFETLProfile
from pfetl_analytics_studio.data import (
    CatalogSnapshot,
    CompatibilityReport,
    CompatibilityStatus,
    DriftCheckResult,
    RunProvenance,
    WarehouseState,
)
from pfetl_analytics_studio.semantic import (
    FilterCatalogOptions,
    FilterSet,
    PeriodCatalogOptions,
    PeriodContext,
    PeriodRequest,
)


class RunSelectionMode(StrEnum):
    """Mode determining which PFETL execution run supplies provenance and cache scope."""

    LATEST_SUCCESSFUL = "latest_successful"
    HISTORICAL_RUN = "historical_run"


@dataclass(frozen=True)
class RunOption:
    """Selectable PFETL run summary shown in the shell run selector."""

    run_id: str
    label: str
    status: str | None
    commit_state: str | None
    started_at: str | None


class AppContext(BaseModel):
    """Immutable presentation context snapshot shared across shell and page renderers."""

    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    profile: PFETLProfile | None = None
    run_mode: RunSelectionMode = RunSelectionMode.LATEST_SUCCESSFUL
    selected_run_id: str | None = None
    analytical_run_id: str | None = None
    analytical_provenance: RunProvenance | None = None
    available_runs: tuple[RunOption, ...] = ()
    provenance: RunProvenance | None = None
    compatibility: CompatibilityReport | None = None
    catalog_snapshot: CatalogSnapshot | None = None
    drift: DriftCheckResult | None = None
    period_request: PeriodRequest = PeriodRequest()
    period_context: PeriodContext | None = None
    period_options: PeriodCatalogOptions | None = None
    filters: FilterSet = FilterSet()
    filter_options: FilterCatalogOptions | None = None
    active_tabs: dict[str, str] = Field(default_factory=dict)
    sidebar_collapsed: bool = False
    refresh_token: int = 0

    @property
    def profile_id(self) -> str | None:
        """Return active profile identifier, or ``None`` when no profile is loaded."""
        return self.profile.profile_id if self.profile is not None else None

    @property
    def historical_inspection_run_id(self) -> str | None:
        """Return run ID currently pinned for Operations/Forensics historical inspection."""
        if self.run_mode == RunSelectionMode.HISTORICAL_RUN and self.selected_run_id:
            return self.selected_run_id
        return self.effective_run_id

    @property
    def effective_run_id(self) -> str | None:
        """Return latest committed analytical PFETL run ID bound to current DuckDB state."""
        if self.analytical_run_id:
            return self.analytical_run_id
        if self.analytical_provenance is not None:
            return self.analytical_provenance.run_id
        return self.provenance.run_id if self.provenance is not None else None

    @property
    def is_warehouse_locked(self) -> bool:
        """Return True if PFETL ``pipeline.lock`` currently guards DuckDB."""
        if self.compatibility is not None:
            if self.compatibility.warehouse_state == WarehouseState.LOCKED:
                return True
        return self.profile.lock_path.exists() if self.profile is not None else False

    @property
    def is_incompatible(self) -> bool:
        """Return True when upstream schema compatibility failed structurally."""
        return (
            self.compatibility is not None
            and self.compatibility.status == CompatibilityStatus.INCOMPATIBLE
        )

    @property
    def cache_namespace(self) -> tuple[str, str]:
        """Return ``(profile_id, effective_run_id)`` cache namespace tuple."""
        return (self.profile_id or "none", self.effective_run_id or "none")


__all__ = [
    "AppContext",
    "RunOption",
    "RunSelectionMode",
]
