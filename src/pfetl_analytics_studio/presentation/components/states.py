"""Standardized six-state view components for Studio presentation pages.

Owns
----
- `PageStateKind` (`loading`, `empty`, `unavailable`, `locked`, `incompatible`, `failed`).
- `EmptyStateReason` for semantically distinct empty conditions.
- Typed state panel builders (`loading_state_card`, `empty_state_panel`,
  `unavailable_state_panel`, `locked_state_panel`, `incompatible_state_panel`,
  `error_state_panel`, `render_state_view`).

Does not own
------------
- Domain-specific analytics computations or NiceGUI page routing.
"""

from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum

from nicegui import ui

from pfetl_analytics_studio.ui.cards import (
    empty_state_panel as _ui_empty_state_panel,
)
from pfetl_analytics_studio.ui.cards import (
    error_state_panel as _ui_error_state_panel,
)
from pfetl_analytics_studio.ui.cards import (
    loading_state_card as _ui_loading_state_card,
)
from pfetl_analytics_studio.ui.cards import (
    locked_warehouse_banner,
)


class PageStateKind(StrEnum):
    """Canonical lifecycle states required across all analytical workspace views."""

    LOADING = "loading"
    EMPTY = "empty"
    UNAVAILABLE = "unavailable"
    LOCKED = "locked"
    INCOMPATIBLE = "incompatible"
    FAILED = "failed"


class EmptyStateReason(StrEnum):
    """Semantically distinct empty-state causes requiring tailored user messaging."""

    NO_PROFILE = "no_profile"
    NO_MATCHING_DATA = "no_matching_data"
    UNSUPPORTED_DATASET = "unsupported_dataset"
    LOCKED_WAREHOUSE = "locked_warehouse"
    INCOMPATIBLE_SCHEMA = "incompatible_schema"
    EMPTY_PERIOD = "empty_period"


_EMPTY_DEFAULTS: dict[EmptyStateReason, tuple[str, str, str]] = {
    EmptyStateReason.NO_PROFILE: (
        "No Active Profile Selected",
        "Select or configure an active PFETL profile to load analytical views.",
        "folder_off",
    ),
    EmptyStateReason.NO_MATCHING_DATA: (
        "No Matching Records",
        "No rows match the active filters. Clear or broaden your filter criteria.",
        "filter_alt_off",
    ),
    EmptyStateReason.UNSUPPORTED_DATASET: (
        "Dataset Unavailable",
        "The required warehouse surface is not present in the active run snapshot.",
        "table_view",
    ),
    EmptyStateReason.LOCKED_WAREHOUSE: (
        "Warehouse Locked",
        "PFETL Core is currently writing to DuckDB. Analytical queries are paused.",
        "lock",
    ),
    EmptyStateReason.INCOMPATIBLE_SCHEMA: (
        "Incompatible Warehouse Schema",
        "The active warehouse schema does not satisfy this view's contract requirements.",
        "gpp_bad",
    ),
    EmptyStateReason.EMPTY_PERIOD: (
        "No Observations in Selected Period",
        "No financial records fall inside the selected date window.",
        "date_range",
    ),
}


def loading_state_card(
    title: str = "Loading analytical view...",
    subtitle: str | None = None,
) -> ui.card:
    """Render standardized loading placeholder card with spinner and caption."""
    return _ui_loading_state_card(title=title, subtitle=subtitle)


def empty_state_panel(
    title: str | None = None,
    message: str | None = None,
    *,
    reason: EmptyStateReason = EmptyStateReason.NO_MATCHING_DATA,
    icon: str | None = None,
    action_label: str | None = None,
    action_target: str | None = None,
    hint: str | None = None,
) -> ui.card:
    """Render a context-specific empty state panel tailored to ``reason``."""
    default_title, default_msg, default_icon = _EMPTY_DEFAULTS[reason]
    return _ui_empty_state_panel(
        title=title or default_title,
        message=message or default_msg,
        icon=icon or default_icon,
        action_label=action_label,
        action_target=action_target,
        hint=hint,
    )


def unavailable_state_panel(
    title: str = "Analytical Surface Unavailable",
    message: str = "Required warehouse tables or columns are unavailable for this run.",
    *,
    hint: str | None = None,
    action_label: str | None = None,
    action_target: str | None = None,
) -> ui.card:
    """Render an unavailable-dataset state panel."""
    return _ui_empty_state_panel(
        title=title,
        message=message,
        icon="cloud_off",
        hint=hint,
        action_label=action_label,
        action_target=action_target,
    )


def locked_state_panel(
    message: str | None = None,
    operations_route: str = "/operations",
) -> ui.row:
    """Render non-modal locked-warehouse banner directing users to Operations."""
    return locked_warehouse_banner(message=message, operations_route=operations_route)


def incompatible_state_panel(
    title: str = "Incompatible Warehouse Contract",
    message: str = "Active warehouse contract check failed for this analytical workspace.",
    details: Sequence[str] | None = None,
) -> ui.card:
    """Render an explicit schema/contract incompatibility diagnostic panel."""
    return _ui_error_state_panel(title=title, message=message, details=details)


def error_state_panel(
    title: str = "Unable to Render Analytical View",
    message: str = "An unexpected error occurred while loading this view.",
    details: Sequence[str] | None = None,
) -> ui.card:
    """Render a non-crashing error state panel."""
    return _ui_error_state_panel(title=title, message=message, details=details)


def render_state_view(
    state: PageStateKind,
    *,
    title: str | None = None,
    message: str | None = None,
    reason: EmptyStateReason = EmptyStateReason.NO_MATCHING_DATA,
    details: Sequence[str] | None = None,
    action_label: str | None = None,
    action_target: str | None = None,
    hint: str | None = None,
) -> ui.element:
    """Dispatch a ``PageStateKind`` to its corresponding presentation state component."""
    if state == PageStateKind.LOADING:
        return loading_state_card(title=title or "Loading analytical view...", subtitle=message)
    if state == PageStateKind.EMPTY:
        return empty_state_panel(
            title=title,
            message=message,
            reason=reason,
            action_label=action_label,
            action_target=action_target,
            hint=hint,
        )
    if state == PageStateKind.UNAVAILABLE:
        return unavailable_state_panel(
            title=title or "Analytical Surface Unavailable",
            message=message or "Required warehouse tables or columns are unavailable for this run.",
            hint=hint,
            action_label=action_label,
            action_target=action_target,
        )
    if state == PageStateKind.LOCKED:
        return locked_state_panel(message=message)
    if state == PageStateKind.INCOMPATIBLE:
        return incompatible_state_panel(
            title=title or "Incompatible Warehouse Contract",
            message=message or "Active warehouse contract check failed for this workspace.",
            details=details,
        )
    return error_state_panel(
        title=title or "Unable to Render Analytical View",
        message=message or "An unexpected error occurred while loading this view.",
        details=details,
    )
