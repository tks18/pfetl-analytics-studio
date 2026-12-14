"""Runtime schema discovery across DuckDB and Control Plane SQLite stores."""

from __future__ import annotations

from decimal import Decimal

from pfetl_analytics_studio.contracts.tabular import MutableTabularRow
from pfetl_analytics_studio.data.catalog.atlas import SURFACE_ATLAS
from pfetl_analytics_studio.data.catalog.models import (
    CatalogEntry,
    CatalogSnapshot,
    ColumnInfo,
    SurfaceLayer,
)
from pfetl_analytics_studio.data.control_plane.contracts import TypedControlPlaneQueryPort
from pfetl_analytics_studio.data.duckdb.contracts import (
    TypedDuckDBQueryPort,
    validate_identifier,
)
from pfetl_analytics_studio.data.errors import (
    ControlPlaneState,
    PFETLDataAccessError,
    WarehouseState,
)


def load_contracts_map(duckdb_port: TypedDuckDBQueryPort) -> dict[str, MutableTabularRow]:
    """Load runtime metadata from ``meta.m_Data_Contracts`` if present."""
    try:
        if not duckdb_port.table_exists("meta", "m_Data_Contracts"):
            return {}
        rows = duckdb_port.fetch_all_rows(
            """
            SELECT physical_table, domain, grain, producer
            FROM meta.m_Data_Contracts;
            """
        )
        return {str(r["physical_table"]): r for r in rows if r.get("physical_table")}
    except PFETLDataAccessError:
        return {}


def load_row_counts_map(duckdb_port: TypedDuckDBQueryPort) -> dict[str, int]:
    """Load precomputed Silver/Gold row counts from ``meta.m_Table_Row_Counts`` if present."""
    try:
        if not duckdb_port.table_exists("meta", "m_Table_Row_Counts"):
            return {}
        rows = duckdb_port.fetch_all_rows(
            """
            SELECT schema_name, table_name, row_count
            FROM meta.m_Table_Row_Counts;
            """
        )
        out: dict[str, int] = {}
        for r in rows:
            raw_count = r.get("row_count")
            if (
                r.get("schema_name")
                and r.get("table_name")
                and isinstance(raw_count, (int, float, Decimal, str))
                and not isinstance(raw_count, bool)
            ):
                try:
                    out[f"{r['schema_name']}.{r['table_name']}"] = int(raw_count)
                except ValueError:
                    continue
        return out
    except PFETLDataAccessError:
        return {}


def discover_duckdb_surfaces(
    duckdb_port: TypedDuckDBQueryPort,
    entries: dict[str, CatalogEntry],
    diagnostics: list[str],
) -> None:
    """Populate ``entries`` from DuckDB ``information_schema`` and ``meta`` tables."""
    try:
        tables = duckdb_port.fetch_all_rows(
            """
            SELECT table_schema, table_name
            FROM information_schema.tables
            WHERE table_schema IN ('bronze', 'silver', 'gold', 'meta')
            ORDER BY table_schema, table_name;
            """
        )
        col_rows = duckdb_port.fetch_all_rows(
            """
            SELECT table_schema, table_name, column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema IN ('bronze', 'silver', 'gold', 'meta')
            ORDER BY table_schema, table_name, ordinal_position;
            """
        )
    except PFETLDataAccessError as exc:
        diagnostics.append(f"Failed inspecting DuckDB schemas: {exc}")
        return

    contracts_map = load_contracts_map(duckdb_port)
    row_counts_map = load_row_counts_map(duckdb_port)

    columns_by_table: dict[str, list[ColumnInfo]] = {}
    for col in col_rows:
        phys = f"{col['table_schema']}.{col['table_name']}"
        columns_by_table.setdefault(phys, []).append(
            ColumnInfo(
                name=str(col["column_name"]),
                data_type=str(col["data_type"]),
                nullable=str(col.get("is_nullable", "YES")).upper() == "YES",
            )
        )

    for row in tables:
        schema = str(row["table_schema"])
        table = str(row["table_name"])
        phys = f"{schema}.{table}"
        layer = SurfaceLayer(schema)
        spec = SURFACE_ATLAS.get(phys)
        contract = contracts_map.get(phys, {})

        domain = str(contract.get("domain") or (spec.domain if spec else "Unknown"))
        grain = str(contract.get("grain") or (spec.grain if spec else "Unknown"))
        producer = str(contract.get("producer") or (spec.producer if spec else "Unknown"))

        entries[phys] = CatalogEntry(
            schema_name=schema,
            table_name=table,
            physical_name=phys,
            layer=layer,
            domain=domain,
            grain=grain,
            producer=producer,
            columns=columns_by_table.get(phys, []),
            row_count=row_counts_map.get(phys),
            classification=spec.usage if spec else None,
            spec=spec,
        )


def discover_control_plane_surfaces(
    cp_port: TypedControlPlaneQueryPort,
    entries: dict[str, CatalogEntry],
    diagnostics: list[str],
) -> None:
    """Populate ``entries`` from SQLite Control Plane schema metadata."""
    try:
        table_rows = cp_port.fetch_all_rows(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name;
            """
        )
    except PFETLDataAccessError as exc:
        diagnostics.append(f"Failed inspecting Control Plane schema: {exc}")
        return

    for row in table_rows:
        table_name = str(row["name"])
        cols: list[ColumnInfo] = []
        try:
            safe_name = validate_identifier(table_name)
            pragma_rows = cp_port.fetch_all_rows(f'PRAGMA table_info("{safe_name}");')
            for col in pragma_rows:
                cols.append(
                    ColumnInfo(
                        name=str(col["name"]),
                        data_type=str(col.get("type") or "TEXT"),
                        nullable=not bool(col.get("notnull", 0)),
                    )
                )
        except (ValueError, PFETLDataAccessError) as exc:
            diagnostics.append(f"Unable to inspect columns for '{table_name}': {exc}")

        spec = SURFACE_ATLAS.get(table_name)
        entries[table_name] = CatalogEntry(
            schema_name="control_plane",
            table_name=table_name,
            physical_name=table_name,
            layer=SurfaceLayer.CONTROL_PLANE,
            domain=spec.domain if spec else "Operations",
            grain=spec.grain if spec else "Unknown",
            producer=spec.producer if spec else "ControlPlane",
            columns=cols,
            row_count=None,
            classification=spec.usage if spec else None,
            spec=spec,
        )


def discover_catalog_entries(
    duckdb_port: TypedDuckDBQueryPort,
    cp_port: TypedControlPlaneQueryPort,
    *,
    duckdb_path_hint: str = "",
    cp_path_hint: str = "",
) -> tuple[dict[str, CatalogEntry], WarehouseState, ControlPlaneState, list[str]]:
    """Inspect DuckDB and Control Plane stores and return discovered entries + states."""
    warehouse_state = duckdb_port.get_state()
    cp_state = cp_port.get_state()
    entries: dict[str, CatalogEntry] = {}
    diagnostics: list[str] = []

    if warehouse_state == WarehouseState.AVAILABLE:
        discover_duckdb_surfaces(duckdb_port, entries, diagnostics)
    elif warehouse_state == WarehouseState.LOCKED:
        diagnostics.append("DuckDB warehouse is locked by PFETL pipeline.lock.")
    else:
        diagnostics.append(f"DuckDB warehouse unavailable at '{duckdb_path_hint}'.")

    if cp_state == ControlPlaneState.AVAILABLE:
        discover_control_plane_surfaces(cp_port, entries, diagnostics)
    else:
        diagnostics.append(f"Control Plane SQLite unavailable at '{cp_path_hint}'.")

    return entries, warehouse_state, cp_state, diagnostics


def discover_catalog_snapshot(
    duckdb_port: TypedDuckDBQueryPort,
    cp_port: TypedControlPlaneQueryPort,
) -> CatalogSnapshot:
    """Return an immutable ``CatalogSnapshot`` from live store discovery."""
    entries, _, _, _ = discover_catalog_entries(duckdb_port, cp_port)
    return CatalogSnapshot.from_entries(entries)


__all__ = [
    "discover_catalog_entries",
    "discover_catalog_snapshot",
    "discover_control_plane_surfaces",
    "discover_duckdb_surfaces",
    "load_contracts_map",
    "load_row_counts_map",
]
