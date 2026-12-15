"""Typed visualization interaction intent contracts.

Owns
----
- `SelectionMode`, `ClickAction`, `ResetBehavior`, and `InteractionSpec`.
- Declarative interaction validation ensuring drill/navigate/filter targets are explicit.

Does not own
------------
- NiceGUI event callbacks, application session mutation, or SQL filter compilation.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, model_validator


class SelectionMode(StrEnum):
    """Supported point/range selection modes on an interactive visual."""

    NONE = "none"
    SINGLE = "single"
    MULTI = "multi"
    LASSO = "lasso"
    RANGE = "range"


class ClickAction(StrEnum):
    """Declarative click intent executed by presentation or application handlers."""

    NONE = "none"
    FILTER = "filter"
    DRILL = "drill"
    NAVIGATE = "navigate"


class ResetBehavior(StrEnum):
    """Declarative double-click or reset control behavior."""

    NONE = "none"
    RESET_FILTERS = "reset_filters"
    RESET_SELECTION = "reset_selection"
    CLEAR_DRILL = "clear_drill"


class InteractionSpec(BaseModel):
    """Framework-neutral interaction contract declared by visualization builders."""

    model_config = ConfigDict(frozen=True)

    selection_mode: SelectionMode = SelectionMode.NONE
    click_action: ClickAction = ClickAction.NONE
    cross_filter: bool = False
    drill_target: str | None = None
    semantic_key: str | None = None
    route_target: str | None = None
    reset_behavior: ResetBehavior = ResetBehavior.NONE

    @model_validator(mode="after")
    def _validate_targets(self) -> InteractionSpec:
        """Ensure click actions declare their required target or key."""
        if self.click_action == ClickAction.DRILL and not (
            self.drill_target and self.drill_target.strip()
        ):
            raise ValueError("ClickAction.DRILL requires a non-empty 'drill_target'.")
        if self.click_action == ClickAction.NAVIGATE and not (
            self.route_target and self.route_target.strip()
        ):
            raise ValueError("ClickAction.NAVIGATE requires a non-empty 'route_target'.")
        if self.click_action == ClickAction.FILTER and not (
            self.semantic_key and self.semantic_key.strip()
        ):
            raise ValueError("ClickAction.FILTER requires a non-empty 'semantic_key'.")
        return self


__all__ = [
    "ClickAction",
    "InteractionSpec",
    "ResetBehavior",
    "SelectionMode",
]
