"""Typed domain-local filter bar components decoupled from SQL syntax.

Owns
----
- `FilterChoiceSpec`, `FilterBarSpec`, and `render_filter_bar()`.

Does not own
------------
- SQL WHERE compilation (`semantic/filters/`) or global toolbar session state.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from nicegui import ui
from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import SyncVoidHandler
from pfetl_analytics_studio.presentation.components.events import extract_select_value


class FilterChoiceSpec(BaseModel):
    """Single dropdown/select filter control bound to semantic identifiers."""

    model_config = ConfigDict(frozen=True)

    filter_id: str
    label: str
    options: tuple[str, ...]
    selected: str | None = None
    clearable: bool = True


class FilterBarSpec(BaseModel):
    """Declarative horizontal filter bar owned by a page or tab section."""

    model_config = ConfigDict(frozen=True)

    choices: tuple[FilterChoiceSpec, ...] = ()


def render_filter_bar(
    spec: FilterBarSpec,
    *,
    on_change: Callable[[str, str | None], None],
    on_reset: SyncVoidHandler | None = None,
    extra_controls: Sequence[Callable[[], None]] = (),
) -> ui.row:
    """Render a compact filter bar narrowing NiceGUI select events before invoking callbacks."""
    row = ui.row().classes("w-full items-center gap-3 flex-wrap mb-3")
    with row:
        for choice in spec.choices:
            fid = choice.filter_id
            ui.select(
                options=list(choice.options),
                value=choice.selected,
                label=choice.label,
                clearable=choice.clearable,
                on_change=lambda evt, key=fid: on_change(key, extract_select_value(evt)),
            ).props("dense outlined options-dense").classes("min-w-[180px]")
        for extra in extra_controls:
            extra()
        if on_reset is not None:
            ui.button("Reset Filters", icon="restart_alt", on_click=on_reset).props(
                "flat dense size=sm no-caps"
            )
    return row


__all__ = ["FilterBarSpec", "FilterChoiceSpec", "render_filter_bar"]
