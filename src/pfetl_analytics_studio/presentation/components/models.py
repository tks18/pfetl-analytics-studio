"""Typed view models for standardized presentation components.

Owns
----
- `ComponentDensity`, `ChartHeightRole`, `ChartGridLayout`, and `VisualActionKind`.
- `ComparisonViewModel`, `MethodologyInfo`, `KpiViewModel`, `InsightItem`,
  `ChartPanelModel`, and `ProvenanceSummary`.

Does not own
------------
- Financial calculations, SQL queries, or NiceGUI widget rendering.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import VisualId
from pfetl_analytics_studio.presentation.components.states import PageStateKind
from pfetl_analytics_studio.semantic import MetricFormat
from pfetl_analytics_studio.ui.cards import BadgeTone
from pfetl_analytics_studio.visualization import FigureSpec, PlotlyFigure


class ComponentDensity(StrEnum):
    """Semantic density variants for KPI and summary cards."""

    STANDARD = "standard"
    COMPACT = "compact"


class ChartHeightRole(StrEnum):
    """Semantic chart height roles decoupled from arbitrary pixel overrides."""

    COMPACT = "compact"
    STANDARD = "standard"
    HERO = "hero"


class ChartGridLayout(StrEnum):
    """Semantic responsive grid compositions for analytical chart sections."""

    HERO_SINGLE = "hero_single"
    PAIRED_TWO = "paired_two"
    DIAGNOSTICS_THREE = "diagnostics_three"
    SPLIT_TWO_ONE = "split_two_one"


class VisualActionKind(StrEnum):
    """Standardized action vocabulary exposed on chart panels when supported."""

    EXPAND = "expand"
    EXPORT_IMAGE = "export_image"
    METHODOLOGY = "methodology"
    DRILL = "drill"


class ComparisonViewModel(BaseModel):
    """Explicit comparison metadata avoiding preformatted opaque strings."""

    model_config = ConfigDict(frozen=True)

    current_display: str
    reference_display: str = ""
    delta_absolute_display: str | None = None
    delta_percent_display: str | None = None
    comparison_label: str = ""
    is_favorable: bool | None = None
    unavailable_reason: str | None = None


class MethodologyInfo(BaseModel):
    """Progressive methodology and provenance disclosure for KPIs and visuals."""

    model_config = ConfigDict(frozen=True)

    definition: str
    source_tables: tuple[str, ...] = ()
    period_label: str = ""
    comparison_basis: str = ""
    completeness_caveat: str | None = None
    is_indicative: bool = False


class KpiViewModel(BaseModel):
    """Typed KPI presentation contract consumed by KPI cards and strips."""

    model_config = ConfigDict(frozen=True)

    kpi_id: str
    label: str
    formatted_value: str
    format_semantic: MetricFormat = MetricFormat.CURRENCY
    subtitle: str = ""
    comparison: ComparisonViewModel | None = None
    status_label: str | None = None
    status_tone: BadgeTone = BadgeTone.NEUTRAL
    available: bool = True
    methodology: MethodologyInfo | None = None
    drill_route: str | None = None
    icon: str = "insights"
    density: ComponentDensity = ComponentDensity.STANDARD
    breakups: tuple[tuple[str, str], ...] = ()
    progress_fraction: float | None = None


class InsightItem(BaseModel):
    """Typed diagnostic, completeness, or analytical alert item."""

    model_config = ConfigDict(frozen=True)

    insight_id: str
    severity: BadgeTone = BadgeTone.INFO
    headline: str
    explanation: str
    action_label: str | None = None
    action_route: str | None = None
    source_ref: str | None = None


class ChartPanelModel(BaseModel):
    """Typed container contract wrapping ``PlotlyFigure`` or ``FigureSpec``."""

    model_config = ConfigDict(frozen=True)

    visual_id: VisualId
    title: str
    subtitle: str = ""
    figure: PlotlyFigure | FigureSpec | None = None
    methodology: MethodologyInfo | None = None
    source_surfaces: tuple[str, ...] = ()
    state: PageStateKind | None = None
    actions: tuple[VisualActionKind, ...] = ()
    height_role: ChartHeightRole = ChartHeightRole.STANDARD
    drill_route: str | None = None
    empty_message: str = "No observations available inside this horizon."


class ProvenanceSummary(BaseModel):
    """Compact provenance metadata strip model."""

    model_config = ConfigDict(frozen=True)

    run_id: str | None = None
    core_version: str | None = None
    studio_version: str | None = None
    compatibility_status: str | None = None
    drift_status: str | None = None
    period_label: str = ""
    as_of_label: str | None = None


__all__ = [
    "ChartGridLayout",
    "ChartHeightRole",
    "ChartPanelModel",
    "ComparisonViewModel",
    "ComponentDensity",
    "InsightItem",
    "KpiViewModel",
    "MethodologyInfo",
    "ProvenanceSummary",
    "VisualActionKind",
]
