"""Local interaction state, cross-filter/drill dispatcher, and active selection chips.

Owns
----
- `LocalInteractionState`: local selection/cross-filter store separated from global filters.
- `InteractionDispatcher`: routes `(InteractionSpec, VisualSelection)` deterministically.
- `render_interaction_chips()`: visible local-selection chips with clear/reset controls.

Does not own
------------
- Global `AppContext.filters` mutation or SQL predicate construction.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from nicegui import ui

from pfetl_analytics_studio.contracts import SyncVoidHandler, VisualId
from pfetl_analytics_studio.presentation.components.events import VisualSelection
from pfetl_analytics_studio.presentation.components.headers import BadgeTone, status_badge
from pfetl_analytics_studio.visualization.contracts import (
    ClickAction,
    DrillTargetSpec,
    FilterMappingSpec,
    InteractionSpec,
    SelectionScope,
)


@dataclass(frozen=True, slots=True)
class ScopedSelection:
    """Stored local selection paired with its active ``SelectionScope``."""

    selection: VisualSelection
    scope: SelectionScope
    label: str = ""


class LocalInteractionState:
    """Explicit local selection/cross-filter store isolated from global session filters."""

    def __init__(self) -> None:
        self._by_visual: dict[VisualId, ScopedSelection] = {}

    def select(
        self,
        selection: VisualSelection,
        *,
        scope: SelectionScope = SelectionScope.LOCAL_VISUAL,
        label: str = "",
    ) -> bool:
        """Toggle or update selection for ``selection.visual_id``.

        Returns True if a selection is now active, False if toggled off.
        """
        existing = self._by_visual.get(selection.visual_id)
        if existing is not None and existing.selection == selection:
            del self._by_visual[selection.visual_id]
            return False
        display = label or selection.category or str(selection.semantic_value or "")
        self._by_visual[selection.visual_id] = ScopedSelection(
            selection=selection,
            scope=scope,
            label=display,
        )
        return True

    def get(self, visual_id: VisualId) -> VisualSelection | None:
        """Return active selection for ``visual_id`` if present."""
        entry = self._by_visual.get(visual_id)
        return entry.selection if entry is not None else None

    def clear_visual(self, visual_id: VisualId) -> None:
        """Clear local selection for a single visual."""
        self._by_visual.pop(visual_id, None)

    def clear_scope(self, scope: SelectionScope) -> None:
        """Clear all selections matching ``scope``."""
        to_remove = [vid for vid, entry in self._by_visual.items() if entry.scope == scope]
        for vid in to_remove:
            del self._by_visual[vid]

    def clear_all(self) -> None:
        """Reset all local visual selections."""
        self._by_visual.clear()

    def active_entries(
        self,
        *,
        scope: SelectionScope | None = None,
    ) -> tuple[ScopedSelection, ...]:
        """Return active scoped selections in deterministic insertion order."""
        if scope is None:
            return tuple(self._by_visual.values())
        return tuple(entry for entry in self._by_visual.values() if entry.scope == scope)


class InteractionDispatcher:
    """Coordinates ``InteractionSpec`` click actions using typed callbacks."""

    def __init__(
        self,
        local_state: LocalInteractionState,
        *,
        on_filter: Callable[[FilterMappingSpec, VisualSelection], None] | None = None,
        on_drill: Callable[[DrillTargetSpec | str, VisualSelection], None] | None = None,
        on_navigate: Callable[[str, VisualSelection], None] | None = None,
    ) -> None:
        self._local_state = local_state
        self._on_filter = on_filter
        self._on_drill = on_drill
        self._on_navigate = on_navigate

    def dispatch(self, spec: InteractionSpec, selection: VisualSelection) -> ClickAction:
        """Execute declared click action deterministically without raw SQL or session leaks."""
        if spec.click_action == ClickAction.NONE:
            return ClickAction.NONE

        if spec.click_action in (ClickAction.SELECT, ClickAction.FILTER):
            active = self._local_state.select(selection, scope=spec.selection_scope)
            if spec.click_action == ClickAction.FILTER and spec.filter_mapping is not None:
                if self._on_filter is not None and active:
                    self._on_filter(spec.filter_mapping, selection)
            return spec.click_action

        if spec.click_action == ClickAction.DRILL:
            target: DrillTargetSpec | str | None = spec.drill_spec or spec.drill_target
            if target is not None and self._on_drill is not None:
                self._on_drill(target, selection)
            return ClickAction.DRILL

        if spec.click_action == ClickAction.NAVIGATE:
            route = spec.route_id or spec.route_target
            if route is not None and self._on_navigate is not None:
                self._on_navigate(route, selection)
            return ClickAction.NAVIGATE

        return ClickAction.NONE


def _make_clear_visual_cb(
    state: LocalInteractionState,
    visual_id: VisualId,
    on_change: SyncVoidHandler | None,
) -> SyncVoidHandler:
    """Bind a zero-arg clear callback for one visual chip."""

    def _clear() -> None:
        state.clear_visual(visual_id)
        if on_change is not None:
            on_change()

    return _clear


def _make_clear_all_cb(
    state: LocalInteractionState,
    on_change: SyncVoidHandler | None,
) -> SyncVoidHandler:
    """Bind a zero-arg clear-all callback."""

    def _clear_all() -> None:
        state.clear_all()
        if on_change is not None:
            on_change()

    return _clear_all


def render_interaction_chips(
    state: LocalInteractionState,
    *,
    on_change: SyncVoidHandler | None = None,
) -> ui.row:
    """Render visible active local-selection chips with individual clear and reset-all."""
    entries = state.active_entries()
    row = ui.row().classes("w-full items-center gap-2 flex-wrap")
    if not entries:
        return row
    with row:
        status_badge("Local Selection", tone=BadgeTone.INFO)
        for entry in entries:
            label = entry.label or str(entry.selection.visual_id)
            ui.button(
                f"{label} ×",
                on_click=_make_clear_visual_cb(state, entry.selection.visual_id, on_change),
            ).props("outline dense size=sm no-caps color=info")
        ui.button(
            "Reset Selection",
            icon="restart_alt",
            on_click=_make_clear_all_cb(state, on_change),
        ).props("flat dense size=sm no-caps")
    return row


__all__ = [
    "InteractionDispatcher",
    "LocalInteractionState",
    "ScopedSelection",
    "render_interaction_chips",
]
