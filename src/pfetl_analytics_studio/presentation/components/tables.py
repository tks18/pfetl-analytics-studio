"""Reusable table configuration models and standardized table panel renderer.

Owns
----
- `TableColumnSpec` and `TableConfig` typed table contracts.
- `render_data_table()` and `render_table_panel()` wrapping bounded NiceGUI tables.

Does not own
------------
- SQL query execution or domain row projection.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from nicegui import ui

from pfetl_analytics_studio.contracts import TabularScalar
from pfetl_analytics_studio.presentation.components.headers import BadgeTone, status_badge
from pfetl_analytics_studio.ui.tables import TableColumn, bounded_data_table
from pfetl_analytics_studio.ui.theme import StudioColor
from pfetl_analytics_studio.visualization import ValueSemantic


@dataclass(frozen=True, slots=True)
class TableColumnSpec:
    """Declarative column specification owned by domain page modules."""

    name: str
    label: str
    field: str
    align: str = "left"
    sortable: bool = True
    numeric: bool | None = None
    format_semantic: ValueSemantic | None = None
    tooltip: str | None = None
    width_hint: str | None = None

    def to_ui_column(self) -> TableColumn:
        """Convert to underlying ``ui.tables.TableColumn`` descriptor."""
        return TableColumn(
            name=self.name,
            label=self.label,
            field=self.field,
            align=self.align,
            sortable=self.sortable,
            numeric=self.numeric,
        )


@dataclass(frozen=True, slots=True)
class TableConfig:
    """Domain-supplied table interaction configuration."""

    columns: tuple[TableColumnSpec, ...]
    title: str | None = None
    row_key: str = "id"
    page_size: int = 25
    max_ui_rows: int = 500
    export_filename: str | None = None


def render_data_table(
    rows: Sequence[dict[str, TabularScalar]],
    config: TableConfig,
    *,
    on_export: Callable[[], None] | None = None,
    empty_message: str = "No rows available for the selected filters.",
) -> ui.card:
    """Render a bounded, sortable table from a typed ``TableConfig``."""
    ui_columns = [col.to_ui_column() for col in config.columns]
    return bounded_data_table(
        columns=ui_columns,
        rows=rows,
        row_key=config.row_key,
        max_rows=config.max_ui_rows,
        pagination=config.page_size,
        title=config.title,
        empty_message=empty_message,
        export_filename=config.export_filename,
        on_export_full=on_export,
    )


def render_table_panel(
    rows: Sequence[dict[str, TabularScalar]],
    config: TableConfig,
    *,
    summary_text: str | None = None,
    on_export: Callable[[], None] | None = None,
    empty_message: str = "No rows available for the selected filters.",
) -> ui.card:
    """Render a standardized table panel with row-count summary, toolbar, and export hook."""
    panel = ui.card().classes("studio-card w-full p-5 rounded-2xl gap-3")
    with panel:
        with ui.row().classes("w-full items-center justify-between gap-2 flex-wrap"):
            with ui.row().classes("items-center gap-2"):
                if config.title:
                    ui.label(config.title).classes("text-base font-semibold").style(
                        f"color: {StudioColor.TEXT}"
                    )
                status_badge(
                    summary_text or f"{len(rows):,} rows",
                    tone=BadgeTone.NEUTRAL,
                )
            if on_export is not None and rows:
                ui.button("Export CSV", icon="download", on_click=on_export).props(
                    "outline dense size=sm no-caps color=primary"
                )
        render_data_table(
            rows=rows,
            config=TableConfig(
                columns=config.columns,
                title=None,
                row_key=config.row_key,
                page_size=config.page_size,
                max_ui_rows=config.max_ui_rows,
                export_filename=config.export_filename,
            ),
            on_export=on_export,
            empty_message=empty_message,
        )
    return panel


__all__ = ["TableColumnSpec", "TableConfig", "render_data_table", "render_table_panel"]
