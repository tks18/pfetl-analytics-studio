"""Typed visualization interaction intent contracts.

Owns
----
- `SelectionMode`, `SelectionScope`, `PersistenceScope`, `ClickAction`, `ResetBehavior`.
- `FilterMappingSpec`, `DrillTargetSpec`, and `InteractionSpec`.
- Declarative interaction validation ensuring drill/navigate/filter targets are explicit.

Does not own
------------
- NiceGUI event callbacks, application session mutation, or SQL filter compilation.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

from pfetl_analytics_studio.contracts import VisualId
from pfetl_analytics_studio.semantic import FilterField


class SelectionMode(StrEnum):
    """Supported point/range selection modes on an interactive visual."""

    NONE = "none"
    SINGLE = "single"
    MULTI = "multi"
    LASSO = "lasso"
    RANGE = "range"


class SelectionScope(StrEnum):
    """Blast radius of a visual point/category selection."""

    LOCAL_VISUAL = "local_visual"
    SECTION = "section"
    TAB = "tab"
    PAGE = "page"


class PersistenceScope(StrEnum):
    """Retention lifetime of local selection state."""

    TRANSIENT = "transient"
    TAB_SESSION = "tab_session"
    PAGE_SESSION = "page_session"


class ClickAction(StrEnum):
    """Declarative click intent executed by presentation or application handlers."""

    NONE = "none"
    SELECT = "select"
    FILTER = "filter"
    DRILL = "drill"
    NAVIGATE = "navigate"


class ResetBehavior(StrEnum):
    """Declarative double-click or reset control behavior."""

    NONE = "none"
    RESET_FILTERS = "reset_filters"
    RESET_SELECTION = "reset_selection"
    CLEAR_DRILL = "clear_drill"


class FilterMappingSpec(BaseModel):
    """Explicit cross-filter mapping from a visual dimension to a semantic filter field."""

    model_config = ConfigDict(frozen=True)

    source_dimension: str
    target_field: FilterField
    normalize_case: bool = True
    affected_visuals: tuple[VisualId, ...] = ()


class DrillTargetSpec(BaseModel):
    """Explicit drill destination and inherited context policy."""

    model_config = ConfigDict(frozen=True)

    destination_kind: Literal["dialog", "page", "table"]
    destination_id: str
    id_fields: tuple[str, ...] = ()
    inherit_period: bool = True
    inherit_global_filters: bool = True
    inherit_comparison: bool = False
    row_limit: int = 200


class InteractionSpec(BaseModel):
    """Framework-neutral interaction contract declared by visualization builders."""

    model_config = ConfigDict(frozen=True)

    selection_mode: SelectionMode = SelectionMode.NONE
    selection_scope: SelectionScope = SelectionScope.LOCAL_VISUAL
    persistence_scope: PersistenceScope = PersistenceScope.TRANSIENT
    click_action: ClickAction = ClickAction.NONE
    cross_filter: bool = False
    drill_target: str | None = None
    drill_spec: DrillTargetSpec | None = None
    semantic_key: str | None = None
    filter_mapping: FilterMappingSpec | None = None
    route_target: str | None = None
    route_id: str | None = None
    reset_behavior: ResetBehavior = ResetBehavior.NONE

    @model_validator(mode="after")
    def _validate_targets(self) -> InteractionSpec:
        """Ensure click actions declare their required target or key."""
        if self.click_action == ClickAction.DRILL and not (
            (self.drill_target and self.drill_target.strip()) or self.drill_spec is not None
        ):
            raise ValueError(
                "ClickAction.DRILL requires a non-empty 'drill_target' or 'drill_spec'."
            )
        if self.click_action == ClickAction.NAVIGATE and not (
            (self.route_target and self.route_target.strip())
            or (self.route_id and self.route_id.strip())
        ):
            raise ValueError(
                "ClickAction.NAVIGATE requires a non-empty 'route_target' or 'route_id'."
            )
        if self.click_action == ClickAction.FILTER and not (
            (self.semantic_key and self.semantic_key.strip()) or self.filter_mapping is not None
        ):
            raise ValueError(
                "ClickAction.FILTER requires a non-empty 'semantic_key' or 'filter_mapping'."
            )
        return self


__all__ = [
    "ClickAction",
    "DrillTargetSpec",
    "FilterMappingSpec",
    "InteractionSpec",
    "PersistenceScope",
    "ResetBehavior",
    "SelectionMode",
    "SelectionScope",
]
