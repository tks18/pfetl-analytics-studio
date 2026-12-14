"""Contract, coercion, and boundary tests for the data access layer."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import polars as pl
import pytest

from pfetl_analytics_studio.contracts.query import QueryParams
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar
from pfetl_analytics_studio.data.cache import QueryCache, build_cache_key
from pfetl_analytics_studio.data.coercion import (
    normalize_db_scalar,
    normalize_driver_row,
    normalize_iso_date,
    normalize_text,
)
from pfetl_analytics_studio.data.control_plane import (
    ControlPlaneReader,
    TypedControlPlaneQueryPort,
)
from pfetl_analytics_studio.data.duckdb import (
    DuckDBReader,
    TypedDuckDBQueryPort,
    validate_identifier,
)
from pfetl_analytics_studio.data.errors import WarehouseState
from pfetl_analytics_studio.profile import PFETLProfile


class _FakeDuckDBPort:
    def get_state(self) -> WarehouseState:
        return WarehouseState.AVAILABLE

    def fetch_df(self, sql: str, params: QueryParams = ()) -> pl.DataFrame:
        _ = (sql, params)
        return pl.DataFrame({"id": [1]})

    def fetch_all_rows(self, sql: str, params: QueryParams = ()) -> list[MutableTabularRow]:
        _ = (sql, params)
        return [{"id": 1}]

    def fetch_one_row(self, sql: str, params: QueryParams = ()) -> MutableTabularRow | None:
        _ = (sql, params)
        return {"id": 1}

    def fetch_scalar_value(self, sql: str, params: QueryParams = ()) -> TabularScalar:
        _ = (sql, params)
        return 1

    def table_exists(self, schema: str, table: str) -> bool:
        _ = (schema, table)
        return True


def _consume_duck_port(port: TypedDuckDBQueryPort) -> TabularScalar:
    return port.fetch_scalar_value("SELECT 1;", ())


def _consume_cp_port(port: TypedControlPlaneQueryPort) -> bool:
    return port.table_exists("cp_runs")


def test_fake_port_and_concrete_readers_satisfy_protocols(
    profile_with_databases: PFETLProfile,
) -> None:
    fake = _FakeDuckDBPort()
    assert _consume_duck_port(fake) == 1

    duck_port: TypedDuckDBQueryPort = DuckDBReader(profile_with_databases)
    cp_port: TypedControlPlaneQueryPort = ControlPlaneReader(profile_with_databases)
    assert duck_port.get_state() == WarehouseState.AVAILABLE
    assert cp_port.is_available() is True
    assert _consume_duck_port(duck_port) == 1
    assert callable(_consume_cp_port)


def test_coercion_normalizes_nan_dates_and_text() -> None:
    assert normalize_db_scalar(float("nan")) is None
    assert normalize_db_scalar(float("inf")) is None
    assert normalize_db_scalar(Decimal("12.34")) == Decimal("12.34")
    assert normalize_db_scalar(True) is True

    row = normalize_driver_row(["a", "b"], [float("nan"), "ok"])
    assert row == {"a": None, "b": "ok"}
    assert normalize_text("  hello  ") == "hello"
    assert normalize_text("   ") is None
    assert normalize_iso_date(datetime(2026, 4, 1, 9, 30)) == date(2026, 4, 1)
    assert normalize_iso_date("2026-04-01T00:00:00Z") == date(2026, 4, 1)
    assert normalize_iso_date("not-a-date") is None


def test_validate_identifier_rejects_injection_tokens() -> None:
    assert validate_identifier("gold_wealth_monthly") == "gold_wealth_monthly"
    for bad in ("", "gold; DROP TABLE x", '"quoted"', "1leading_digit"):
        with pytest.raises(ValueError):
            validate_identifier(bad)


def test_query_cache_uses_structural_key_contributor() -> None:
    class _KeyPart:
        def __init__(self, value: str) -> None:
            self._value = value

        def cache_key(self) -> str:
            return self._value

    key1 = build_cache_key("p1", "r1", "q1", period=_KeyPart("2026-03"), filters=_KeyPart("all"))
    key2 = build_cache_key("p1", "r2", "q1", period=_KeyPart("2026-03"), filters=_KeyPart("all"))
    assert key1 != key2

    cache = QueryCache(max_entries=4)
    cache.set(key1, {"ok": True})
    assert cache.get(key1) == {"ok": True}
    assert cache.invalidate_run("p1", "r1") == 1
    assert cache.get(key1) is None
