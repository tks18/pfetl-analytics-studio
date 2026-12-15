"""Reusable table configuration models and bounded table renderer.

Owns
----
- `TableColumnSpec` and `TableConfig` typed table contracts.
- `render_data_table()` wrapping bounded NiceGUI table rendering with CSV export support.

Does not own
------------
- SQL query execution or domain row projection.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from nicegui import ui

from pfetl_analytics_studio.contracts import TabularScalar
from pfetl_analytics_studio.ui.tables import TableColumn, bounded_data_table


@dataclass(frozen=True, slots=True)
class TableColumnSpec:
    """Declarative column specification owned by domain page modules."""

    name: str
    label: str
    field: str
    align: str = "left"
    sortable: bool = True
    numeric: bool | None = None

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


__all__ = ["TableColumnSpec", "TableConfig", "render_data_table"]
