"""Unit and integration tests for Overview cockpit Gold/Meta/Control Plane analytical queries."""

from __future__ import annotations

import ast
import shutil
import sqlite3
from datetime import date
from pathlib import Path

import duckdb
import pytest

from pfetl_analytics_studio.analytics import OverviewService
from pfetl_analytics_studio.data import DuckDBReader, PFETLCatalog, QueryCache
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.semantic import (
    ComparisonMode,
    FilterField,
    FilterOperator,
    FilterSet,
    FilterSpec,
    PeriodPreset,
    PeriodRequest,
    PeriodResolver,
)
from tests.conftest import clone_profile_from_template
from tests.fixtures.build_fixture_databases import (
    seed_overview_gold_tables,
)


def _build_profile_dir(
    tmp_path: Path,
    full_atlas_template_dbs: tuple[Path, Path],
    *,
    include_fire: bool = True,
    include_tax_fy_2026: bool = True,
    tax_incomplete: bool = True,
) -> PFETLProfile:
    """Create an isolated complete PFETL profile with seeded Overview Gold marts."""
    prof = clone_profile_from_template(
        full_atlas_template_dbs,
        tmp_path,
        label="Overview Test",
    )
    seed_overview_gold_tables(
        prof.duckdb_path,
        include_fire=include_fire,
        include_tax_fy_2026=include_tax_fy_2026,
        tax_incomplete=tax_incomplete,
    )
    return prof


@pytest.fixture(scope="module")
def _cached_overview_dbs(
    seeded_overview_template_dbs: tuple[Path, Path],
) -> tuple[Path, Path]:
    """Reuse session-scoped seeded Overview databases for fast per-test cloning."""
    return seeded_overview_template_dbs


@pytest.fixture
def overview_profile(
    _cached_overview_dbs: tuple[Path, Path],
    tmp_path: Path,
) -> PFETLProfile:
    """Provide an isolated clone of the seeded Overview profile."""
    src_duck, src_cp = _cached_overview_dbs
    base_dir = tmp_path / "outputs"
    base_dir.mkdir(parents=True, exist_ok=True)
    dst_duck = base_dir / src_duck.name
    dst_cp = base_dir / src_cp.name
    shutil.copy2(src_duck, dst_duck)
    shutil.copy2(src_cp, dst_cp)

    settings_path = tmp_path / "settings.toml"
    settings_path.write_text(
        f"""
[database]
target_db_base_path = "{base_dir.as_posix()}"
target_db_name = "{dst_duck.name}"
raw_document_store_name = "{dst_cp.name}"
disable_file_discoverer = false

[observability]
logs_directory = "logs/runs"
""",
        encoding="utf-8",
    )
    rules_path = tmp_path / "rules.toml"
    rules_path.write_text('DEFAULT_CURRENCY_ID = "INR_INR"\n', encoding="utf-8")
    loaded = PFETLProfile.load(settings_path, rules_path, label="Overview Nominal")
    assert loaded.profile is not None
    return loaded.profile


def test_overview_latest_month_values_and_chart_series(overview_profile: PFETLProfile) -> None:
    """Verify single-month Overview KPIs match exact Gold fields and trailing charts populate."""
    cat = PFETLCatalog(overview_profile)
    _, compat = cat.discover()
    prov = cat.get_latest_provenance()
    period = PeriodResolver(DuckDBReader(overview_profile)).resolve(
        PeriodRequest(preset=PeriodPreset.LATEST_COMPLETE_MONTH)
    )
    cache = QueryCache(max_entries=16)

    snap = OverviewService.get_snapshot(
        overview_profile,
        period,
        provenance=prov,
        compatibility=compat,
        cache=cache,
    )
    assert snap.state == "ready"
    assert snap.as_of_date == date(2026, 10, 31)

    by_id = {k.kpi_id: k for k in (*snap.primary_kpis, *snap.secondary_kpis)}
    # 19 seeded months (2025-04 idx=0 .. 2026-10 idx=18)
    idx = 18
    inc = 200000.0 + idx * 5000.0
    exp = 80000.0 + idx * 1000.0
    expected_cf = inc - exp
    expected_nw = 10000000.0 + idx * 250000.0
    expected_port = 7200000.0 + idx * 180000.0

    assert by_id["market_net_worth"].value == pytest.approx(expected_nw)
    assert by_id["total_income"].value == pytest.approx(inc)
    assert by_id["total_expense"].value == pytest.approx(exp)
    assert by_id["net_cashflow"].value == pytest.approx(expected_cf)
    assert by_id["net_investment_flow"].value == pytest.approx(75000.0 + idx * 1000.0)
    assert by_id["savings_rate"].value == pytest.approx(expected_cf / inc)
    assert by_id["portfolio_value"].value == pytest.approx(expected_port)
    assert by_id["indicative_tax_exposure"].value == pytest.approx(185000.0)
    assert by_id["indicative_tax_exposure"].status_badge == "Incomplete Estimate"
    assert by_id["fi_coverage"].value == pytest.approx(expected_nw / 30000000.0)
    assert by_id["portfolio_xirr"].value == pytest.approx(0.125 + idx * 0.001)
    assert any(b.label.startswith("Latest (15 Nov)") for b in by_id["portfolio_xirr"].breakups)
    assert by_id["portfolio_hhi"].value == pytest.approx(0.145)
    assert "foreign_exposure" in by_id
    assert "latest_pfetl_run" not in by_id
    assert "book_vs_market" in by_id
    assert "wealth_origin" in by_id
    assert "liquid_illiquid_mix" in by_id
    assert len(snap.secondary_kpis) == 9
    assert len(snap.income_breakup) == 2
    assert len(snap.expense_breakup) == 2
    assert len(snap.asset_class_mix) == 2

    # Filtered class slice narrows asset_class_mix cleanly
    cls_filter = FilterSet(
        filters=(
            FilterSpec(
                field=FilterField.INSTRUMENT_CLASS,
                operator=FilterOperator.EQ,
                value="Mutual Funds",
            ),
        )
    )
    snap_cls = OverviewService.get_snapshot(
        overview_profile,
        period,
        provenance=prov,
        compatibility=compat,
        filters=cls_filter,
        cache=cache,
    )
    assert [c.instrument_class for c in snap_cls.asset_class_mix] == ["Mutual Funds"]

    # Single-month window expands charts cleanly to trailing 12 months
    assert len(snap.net_worth_series) == 12
    assert len(snap.cashflow_series) == 12
    assert len(snap.portfolio_series) == 12
    assert len(snap.fire_series) == 12

    # Second identical fetch returns cached snapshot instance
    snap_cached = OverviewService.get_snapshot(
        overview_profile,
        period,
        provenance=prov,
        compatibility=compat,
        cache=cache,
    )
    assert snap_cached is snap


def test_overview_custom_3m_sums_flows_and_preserves_latest_stocks(
    overview_profile: PFETLProfile,
) -> None:
    """Verify multi-month Custom Range sums flows while keeping stock/rate KPIs at latest month."""
    period = PeriodResolver(DuckDBReader(overview_profile)).resolve(
        PeriodRequest(
            preset=PeriodPreset.CUSTOM,
            custom_start=date(2026, 8, 1),
            custom_end=date(2026, 10, 31),
        )
    )
    snap = OverviewService.get_snapshot(overview_profile, period)
    assert snap.state == "ready"
    by_id = {k.kpi_id: k for k in (*snap.primary_kpis, *snap.secondary_kpis)}

    # Months 2026-08 (idx=16), 2026-09 (idx=17), 2026-10 (idx=18)
    flow_sum = sum((200000.0 + i * 5000.0) - (80000.0 + i * 1000.0) for i in (16, 17, 18))
    latest_inc = 200000.0 + 18 * 5000.0
    latest_exp = 80000.0 + 18 * 1000.0
    latest_cf = latest_inc - latest_exp
    latest_nw = 10000000.0 + 18 * 250000.0

    assert by_id["net_cashflow"].value == pytest.approx(flow_sum)
    assert by_id["market_net_worth"].value == pytest.approx(latest_nw)
    assert by_id["savings_rate"].value == pytest.approx(latest_cf / latest_inc)
    assert by_id["portfolio_xirr"].value == pytest.approx(0.125 + 18 * 0.001)
    assert len(snap.cashflow_series) == 3


def test_overview_fy_filter_missing_rows_lock_and_no_run(
    tmp_path: Path,
    full_atlas_template_dbs: tuple[Path, Path],
) -> None:
    """Verify FY filter selection, unavailable missing rows, lock guard, and no-run handling."""
    # 1. Missing FIRE and missing FY 2026-27 Tax -> unavailable (never zero), plus FY filter to 2025-26
    prof = _build_profile_dir(
        tmp_path / "missing_rows",
        full_atlas_template_dbs,
        include_fire=False,
        include_tax_fy_2026=False,
        tax_incomplete=False,
    )
    period = PeriodResolver(DuckDBReader(prof)).resolve(
        PeriodRequest(preset=PeriodPreset.LATEST_COMPLETE_MONTH)
    )
    snap_missing = OverviewService.get_snapshot(prof, period)
    p_map = {k.kpi_id: k for k in snap_missing.primary_kpis}
    assert p_map["fi_coverage"].available is False
    assert p_map["fi_coverage"].value is None
    assert p_map["indicative_tax_exposure"].available is False
    assert p_map["indicative_tax_exposure"].value is None

    fy_filter = FilterSet(
        filters=(FilterSpec(field=FilterField.FY, operator=FilterOperator.EQ, value="2025-26"),)
    )
    snap_fy25 = OverviewService.get_snapshot(prof, period, filters=fy_filter)
    p_map_25 = {k.kpi_id: k for k in snap_fy25.primary_kpis}
    assert p_map_25["indicative_tax_exposure"].available is True
    assert p_map_25["indicative_tax_exposure"].value == pytest.approx(142000.0)
    assert p_map_25["indicative_tax_exposure"].status_badge == "Estimate Ready"

    # 2. Locked DuckDB preserves Control Plane health without opening DuckDB
    prof.lock_path.write_text("CORE RUNNING", encoding="utf-8")
    snap_locked = OverviewService.get_snapshot(prof, period)
    assert snap_locked.state == "locked"
    assert snap_locked.primary_kpis == ()
    assert snap_locked.run_health.status == "SUCCESS"
    prof.lock_path.unlink()

    # 3. No successful PFETL runs -> zero headline metrics cleanly
    scon = sqlite3.connect(prof.control_plane_path)
    try:
        scon.execute("UPDATE cp_runs SET status = 'FAILED';")
        scon.commit()
    finally:
        scon.close()
    snap_no_run = OverviewService.get_snapshot(prof, period)
    assert snap_no_run.state == "no_run"
    assert snap_no_run.primary_kpis == ()


def test_overview_module_never_touches_bronze_or_ui() -> None:
    """Enforce Gold/Meta/CP boundary and headless purity on `analytics/overview`."""
    src_path = (
        Path(__file__).resolve().parents[3]
        / "src"
        / "pfetl_analytics_studio"
        / "analytics"
        / "overview"
        / "service.py"
    )
    content = src_path.read_text(encoding="utf-8")
    assert "bronze." not in content.lower()
    tree = ast.parse(content, filename=str(src_path))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert not alias.name.startswith(("nicegui", "personal_finance_etl"))
        elif isinstance(node, ast.ImportFrom) and node.module:
            assert not node.module.startswith(
                ("nicegui", "pfetl_analytics_studio.ui", "personal_finance_etl")
            )


def test_overview_filtered_totals_signed_and_untruncated(overview_profile: PFETLProfile) -> None:
    """STUDIO-02: Filtered income/expense sum all signed rows without LIMIT 10 or HAVING > 0."""
    dcon = duckdb.connect(str(overview_profile.duckdb_path))
    try:
        dcon.execute("DELETE FROM gold.cashflow_income_breakdown;")
        for i in range(12):
            dcon.execute(
                "INSERT INTO gold.cashflow_income_breakdown VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);",
                (
                    date(2026, 10, 1),
                    date(2026, 10, 31),
                    "2026-10",
                    f"Income Cat {i}",
                    "Active",
                    True,
                    False,
                    False,
                    100.0,
                ),
            )
        dcon.execute(
            "INSERT INTO gold.cashflow_income_breakdown VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);",
            (
                date(2026, 10, 1),
                date(2026, 10, 31),
                "2026-10",
                "Income Correction",
                "Active",
                True,
                False,
                False,
                -50.0,
            ),
        )
        dcon.execute("DELETE FROM gold.cashflow_expense_breakdown;")
        for i in range(12):
            dcon.execute(
                "INSERT INTO gold.cashflow_expense_breakdown VALUES (?, ?, ?, ?, ?, ?, ?, ?);",
                (
                    date(2026, 10, 1),
                    date(2026, 10, 31),
                    "2026-10",
                    f"Expense Cat {i}",
                    "Living",
                    "Variable",
                    True,
                    100.0,
                ),
            )
        dcon.execute(
            "INSERT INTO gold.cashflow_expense_breakdown VALUES (?, ?, ?, ?, ?, ?, ?, ?);",
            (
                date(2026, 10, 1),
                date(2026, 10, 31),
                "2026-10",
                "Expense Rebate",
                "Living",
                "Variable",
                True,
                -50.0,
            ),
        )
    finally:
        dcon.close()

    period = PeriodResolver(DuckDBReader(overview_profile)).resolve(
        PeriodRequest(
            preset=PeriodPreset.CUSTOM,
            custom_start=date(2026, 10, 1),
            custom_end=date(2026, 10, 31),
        )
    )
    flt = FilterSet(
        filters=(
            FilterSpec(field=FilterField.INCOME_GROUP, operator=FilterOperator.EQ, value="Active"),
            FilterSpec(field=FilterField.EXPENSE_GROUP, operator=FilterOperator.EQ, value="Living"),
        )
    )
    snap = OverviewService.get_snapshot(overview_profile, period, filters=flt)
    kmap = {k.kpi_id: k for k in snap.primary_kpis}
    assert kmap["total_income"].value == pytest.approx(1150.0)
    assert kmap["total_expense"].value == pytest.approx(1150.0)

    # Verified empty selection -> 0.0 (not global)
    empty_flt = FilterSet(
        filters=(
            FilterSpec(
                field=FilterField.INCOME_GROUP, operator=FilterOperator.EQ, value="NoSuchGroup"
            ),
            FilterSpec(
                field=FilterField.EXPENSE_GROUP, operator=FilterOperator.EQ, value="NoSuchGroup"
            ),
        )
    )
    snap_empty = OverviewService.get_snapshot(overview_profile, period, filters=empty_flt)
    emap = {k.kpi_id: k for k in snap_empty.primary_kpis}
    assert emap["total_income"].value == pytest.approx(0.0)
    assert emap["total_expense"].value == pytest.approx(0.0)

    # Missing source table -> unavailable (not global)
    dcon = duckdb.connect(str(overview_profile.duckdb_path))
    try:
        dcon.execute("DROP TABLE gold.cashflow_income_breakdown;")
    finally:
        dcon.close()
    snap_missing = OverviewService.get_snapshot(overview_profile, period, filters=flt)
    mmap = {k.kpi_id: k for k in snap_missing.primary_kpis}
    assert mmap["total_income"].available is False
    assert mmap["total_income"].value is None


def test_overview_partial_month_and_unclamped_nullable_fx(overview_profile: PFETLProfile) -> None:
    """STUDIO-05 & STUDIO-06: Partial-month suppresses deltas; FX >100% and NULL preserved."""
    # Partial historical month Oct 1-10 with comparison enabled
    partial_period = PeriodResolver(DuckDBReader(overview_profile)).resolve(
        PeriodRequest(
            preset=PeriodPreset.CUSTOM,
            custom_start=date(2026, 10, 1),
            custom_end=date(2026, 10, 10),
            comparison_mode=ComparisonMode.PREVIOUS_PERIOD,
        )
    )
    snap = OverviewService.get_snapshot(overview_profile, partial_period)
    pmap = {k.kpi_id: k for k in snap.primary_kpis}
    assert pmap["market_net_worth"].delta_value is None
    assert pmap["total_income"].delta_value is None
    assert "partial window" in pmap["market_net_worth"].subtitle.lower()
    assert pmap["savings_rate"].label == "Latest Monthly Savings Rate"

    # Unclamped >100% FX and NULL FX
    dcon = duckdb.connect(str(overview_profile.duckdb_path))
    try:
        dcon.execute(
            'ALTER TABLE gold.core_monthly_fact ADD COLUMN IF NOT EXISTS "Foreign_Exposure_Pct" DOUBLE;'
        )
        dcon.execute(
            'UPDATE gold.core_monthly_fact SET "Foreign_Exposure_Pct" = 1.25 '
            "WHERE \"MONTH_END_DATE\" = DATE '2026-10-31';"
        )
    finally:
        dcon.close()
    full_oct = PeriodResolver(DuckDBReader(overview_profile)).resolve(
        PeriodRequest(
            preset=PeriodPreset.CUSTOM,
            custom_start=date(2026, 10, 1),
            custom_end=date(2026, 10, 31),
        )
    )
    snap_fx = OverviewService.get_snapshot(overview_profile, full_oct)
    smap = {k.kpi_id: k for k in snap_fx.secondary_kpis}
    assert smap["foreign_exposure"].available is True
    assert smap["foreign_exposure"].value == pytest.approx(1.25)

    dcon = duckdb.connect(str(overview_profile.duckdb_path))
    try:
        dcon.execute(
            'UPDATE gold.core_monthly_fact SET "Foreign_Exposure_Pct" = NULL '
            "WHERE \"MONTH_END_DATE\" = DATE '2026-10-31';"
        )
    finally:
        dcon.close()
    snap_fx_null = OverviewService.get_snapshot(overview_profile, full_oct)
    smap_null = {k.kpi_id: k for k in snap_fx_null.secondary_kpis}
    assert smap_null["foreign_exposure"].available is False
    assert smap_null["foreign_exposure"].value is None
