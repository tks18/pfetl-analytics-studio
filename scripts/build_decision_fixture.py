"""Build isolated synthetic PFETL decision fixtures for Phase 001+ manual verification.

Usage
-----
    uv run python -m scripts.build_decision_fixture --variant base --output outputs/decision-manual/base
"""

from __future__ import annotations

import argparse
import gzip
import json
import shutil
import sqlite3
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import duckdb
from tests.fixtures.build_fixture_databases import (
    create_full_atlas_databases,
    seed_overview_gold_tables,
)

from pfetl_analytics_studio.context import AppSessionManager
from pfetl_analytics_studio.data import CompatibilityStatus, DuckDBReader, PFETLCatalog
from pfetl_analytics_studio.decisions import (
    ComparatorKind,
    MetricBasis,
    MetricUnit,
    Observation,
    compare,
    latest_stock,
    ratio,
    reconcile_drivers,
    resolve_decision_scope,
    sum_flows,
)
from pfetl_analytics_studio.profile import PFETLProfile
from pfetl_analytics_studio.semantic.periods import (
    ComparisonMode,
    PeriodPreset,
    PeriodRequest,
    PeriodResolver,
)

SUPPORTED_VARIANTS: tuple[str, ...] = (
    "base",
    "locked",
    "failed-precommit",
    "partial-commit",
    "missing-control",
    "incompatible",
    "second-profile",
    "comparators",
)

_REPO_ROOT = Path(__file__).resolve().parent.parent
_MANUAL_FIXTURE_ROOT = (_REPO_ROOT / "outputs" / "decision-manual").resolve()


def validate_fixture_destination(raw_output: str | Path) -> Path:
    """Resolve and validate that `raw_output` is a new non-symlink child of `outputs/decision-manual`."""
    candidate = Path(raw_output)
    if not candidate.is_absolute():
        candidate = _REPO_ROOT / candidate

    for part in [candidate, *candidate.parents]:
        if part.exists() and part.is_symlink():
            raise ValueError(f"Symlink path rejected for safety: '{part}'.")
        if part == _REPO_ROOT:
            break

    resolved = candidate.resolve()
    try:
        rel = resolved.relative_to(_MANUAL_FIXTURE_ROOT)
    except ValueError as exc:
        raise ValueError(
            f"Destination '{resolved}' must be a child of '{_MANUAL_FIXTURE_ROOT}'."
        ) from exc

    if rel == Path(".") or not rel.parts:
        raise ValueError("Destination must name a subdirectory under 'outputs/decision-manual'.")
    if resolved.exists():
        raise ValueError(f"Destination already exists and will not be overwritten: '{resolved}'.")
    return resolved


def _sample_jsonl_bytes(run_id: str, message: str) -> bytes:
    """Build deterministic gzip-compressed JSONL execution log for a fixture run."""
    lines = [
        json.dumps(
            {
                "timestamp": "2026-12-01T10:00:05Z",
                "level": "INFO",
                "stage": "gold_publish",
                "operation": "publish_warehouse",
                "worker": "main",
                "run_id": run_id,
                "message": message,
            }
        )
    ]
    return gzip.compress(("\n".join(lines) + "\n").encode("utf-8"))


def validate_existing_fixture_destination(raw_output: str | Path) -> Path:
    """Resolve and validate that `raw_output` is an existing child of `outputs/decision-manual`."""
    candidate = Path(raw_output)
    if not candidate.is_absolute():
        candidate = _REPO_ROOT / candidate

    for part in [candidate, *candidate.parents]:
        if part.exists() and part.is_symlink():
            raise ValueError(f"Symlink path rejected for safety: '{part}'.")
        if part == _REPO_ROOT:
            break

    resolved = candidate.resolve()
    try:
        rel = resolved.relative_to(_MANUAL_FIXTURE_ROOT)
    except ValueError as exc:
        raise ValueError(
            f"Destination '{resolved}' must be a child of '{_MANUAL_FIXTURE_ROOT}'."
        ) from exc

    if rel == Path(".") or not rel.parts:
        raise ValueError("Destination must name a subdirectory under 'outputs/decision-manual'.")
    if not resolved.exists() or not resolved.is_dir():
        raise ValueError(f"Prebuilt fixture directory does not exist: '{resolved}'.")
    return resolved


def _seed_comparators_facts(duckdb_path: Path) -> None:
    """Seed exact hand-calculated September/October 2026 facts and omit November Gold."""
    dcon = duckdb.connect(database=str(duckdb_path))
    try:
        dcon.execute("DELETE FROM silver.dim_calendar WHERE \"Date\" < DATE '2025-07-01';")
        dcon.execute(
            'UPDATE silver.dim_calendar SET "Is_Future_Date" = ("Date" > DATE \'2026-12-01\');'
        )
        for tbl in (
            "gold.core_monthly_fact",
            "gold.cashflow_efficiency_analytics",
            "gold.cashflow_income_breakdown",
            "gold.cashflow_expense_breakdown",
        ):
            dcon.execute(f"DELETE FROM {tbl} WHERE \"MONTH_START_DATE\" < DATE '2025-07-01';")
            dcon.execute(f"DELETE FROM {tbl} WHERE \"MONTH_START_DATE\" >= DATE '2026-09-01';")

        for tbl in ("gold.cashflow_income_breakdown", "gold.cashflow_expense_breakdown"):
            dcon.execute(f'ALTER TABLE {tbl} ADD COLUMN IF NOT EXISTS "CATEGORY_ID" VARCHAR;')
            dcon.execute(
                f'UPDATE {tbl} SET "CATEGORY_ID" = "CATEGORY_NAME" WHERE "CATEGORY_ID" IS NULL;'
            )

        dcon.execute(
            "ALTER TABLE gold.tax_financial_year_summary "
            'ADD COLUMN IF NOT EXISTS "Total_Ledger_Income" DOUBLE;'
        )
        dcon.execute(
            "ALTER TABLE gold.tax_financial_year_summary "
            'ADD COLUMN IF NOT EXISTS "Total_Investment_Gain_Loss" DOUBLE;'
        )

        # September 2026 & October 2026 core monthly rows (November intentionally omitted)
        dcon.execute(
            """
            INSERT INTO gold.core_monthly_fact VALUES
            (
                DATE '2026-09-01', DATE '2026-09-30',
                100000.0, 50000.0, 40000.0, 50000.0,
                1060000.0, 80000.0, 300000.0, 940000.0, 980000.0,
                50000.0, 10000.0, 0.0, 38000.0
            ),
            (
                DATE '2026-10-01', DATE '2026-10-31',
                150000.0, 60000.0, 46000.0, 90000.0,
                1080000.0, 80000.0, 320000.0, 960000.0, 1000000.0,
                90000.0, 20000.0, 0.0, 43500.0
            );
            """
        )

        dcon.execute(
            """
            INSERT INTO gold.cashflow_efficiency_analytics VALUES
            (
                DATE '2026-09-01', DATE '2026-09-30', '2026-09',
                90000.0, 10000.0, 6000.0, 4000.0,
                40000.0, 10000.0, 40000.0, 0.0, 0.0, 40000.0, 10000.0,
                50.0, 40.0, 0.25, 90.0, 7.5, 7.55
            ),
            (
                DATE '2026-10-01', DATE '2026-10-31', '2026-10',
                135000.0, 15000.0, 9000.0, 6000.0,
                46000.0, 14000.0, 60000.0, 0.0, 0.0, 60000.0, 30000.0,
                60.0, 40.0, 0.326, 90.0, 6.96, 7.41
            );
            """
        )

        dcon.execute(
            """
            INSERT INTO gold.cashflow_expense_breakdown (
                "MONTH_START_DATE", "MONTH_END_DATE", "YEAR_MONTH",
                "CATEGORY_NAME", "CATEGORY_GROUPS", "Spend_Type",
                "Is_Core_Expense", "Total_Monthly_Spend", "CATEGORY_ID"
            ) VALUES
            (DATE '2026-09-01', DATE '2026-09-30', '2026-09', 'Travel', 'Lifestyle', 'Non-Core', FALSE, 5000.0, 'cat_travel'),
            (DATE '2026-09-01', DATE '2026-09-30', '2026-09', 'All Other', 'Living', 'Core', TRUE, 45000.0, 'cat_other'),
            (DATE '2026-10-01', DATE '2026-10-31', '2026-10', 'Travel', 'Lifestyle', 'Non-Core', FALSE, 14000.0, 'cat_travel'),
            (DATE '2026-10-01', DATE '2026-10-31', '2026-10', 'All Other', 'Living', 'Core', TRUE, 46000.0, 'cat_other');
            """
        )
    finally:
        dcon.close()


def _seed_calendar_and_november_fact(
    duckdb_path: Path,
    *,
    november_net_worth: float,
) -> None:
    """Adjust seeded tables to Jul 2025-Dec 2026 calendar with Nov 2026 as latest complete month."""
    dcon = duckdb.connect(database=str(duckdb_path))
    try:
        dcon.execute("DELETE FROM silver.dim_calendar WHERE \"Date\" < DATE '2025-07-01';")
        dcon.execute(
            'UPDATE silver.dim_calendar SET "Is_Future_Date" = ("Date" > DATE \'2026-12-01\');'
        )

        for tbl in (
            "gold.core_monthly_fact",
            "gold.cashflow_efficiency_analytics",
            "gold.cashflow_income_breakdown",
            "gold.cashflow_expense_breakdown",
        ):
            dcon.execute(f"DELETE FROM {tbl} WHERE \"MONTH_START_DATE\" < DATE '2025-07-01';")

        for tbl in (
            "gold.cashflow_income_breakdown",
            "gold.cashflow_expense_breakdown",
        ):
            dcon.execute(f'ALTER TABLE {tbl} ADD COLUMN IF NOT EXISTS "CATEGORY_ID" VARCHAR;')
            dcon.execute(
                f'UPDATE {tbl} SET "CATEGORY_ID" = "CATEGORY_NAME" WHERE "CATEGORY_ID" IS NULL;'
            )

        dcon.execute(
            "ALTER TABLE gold.tax_financial_year_summary "
            'ADD COLUMN IF NOT EXISTS "Total_Ledger_Income" DOUBLE;'
        )
        dcon.execute(
            "ALTER TABLE gold.tax_financial_year_summary "
            'ADD COLUMN IF NOT EXISTS "Total_Investment_Gain_Loss" DOUBLE;'
        )

        dcon.execute(
            "DELETE FROM gold.core_monthly_fact WHERE \"MONTH_START_DATE\" = DATE '2026-11-01';"
        )
        dcon.execute(
            """
            INSERT INTO gold.core_monthly_fact VALUES (
                DATE '2026-11-01',
                DATE '2026-11-30',
                220000.0,
                95000.0,
                68000.0,
                125000.0,
                ?,
                80000.0,
                320000.0,
                ?,
                ?,
                125000.0,
                35000.0,
                0.0,
                64000.0
            );
            """,
            [november_net_worth + 80000.0, november_net_worth - 40000.0, november_net_worth],
        )

        dcon.execute(
            "DELETE FROM gold.cashflow_efficiency_analytics "
            "WHERE \"MONTH_START_DATE\" = DATE '2026-11-01';"
        )
        dcon.execute(
            """
            INSERT INTO gold.cashflow_efficiency_analytics VALUES (
                DATE '2026-11-01',
                DATE '2026-11-30',
                '2026-11',
                195000.0,
                25000.0,
                15000.0,
                10000.0,
                68000.0,
                27000.0,
                100000.0,
                0.0,
                0.0,
                100000.0,
                25000.0,
                56.82,
                45.45,
                0.3676,
                88.64,
                4.71,
                7.41
            );
            """
        )
    finally:
        dcon.close()


def _seed_control_plane_runs(
    cp_path: Path,
    *,
    settings_payload: dict[str, Any],
    rules_payload: dict[str, Any],
    variant: str,
) -> None:
    """Populate `cp_runs` and snapshots with `run-old`, `run-current`, and variant faults."""
    scon = sqlite3.connect(str(cp_path))
    try:
        scon.execute("DELETE FROM cp_runs;")
        scon.execute("DELETE FROM cp_settings_snapshots;")
        scon.execute("DELETE FROM cp_rules_snapshots;")

        scon.execute(
            "INSERT INTO cp_settings_snapshots (snapshot_id, created_at, canonical_payload) VALUES (?, ?, ?);",
            ("snap-set-001", "2026-11-01T09:59:00Z", json.dumps(settings_payload)),
        )
        scon.execute(
            "INSERT INTO cp_rules_snapshots (snapshot_id, created_at, canonical_payload) VALUES (?, ?, ?);",
            ("snap-rules-001", "2026-11-01T09:59:00Z", json.dumps(rules_payload)),
        )

        runs: list[tuple[Any, ...]] = [
            (
                "run-old",
                "2026-11-01T10:00:00Z",
                "2026-11-01T10:05:00Z",
                "SUCCESS",
                "COMMITTED",
                "v12.3.2",
                "12",
                "snap-set-001",
                "snap-rules-001",
                _sample_jsonl_bytes("run-old", "Historical November 1 committed run."),
            ),
            (
                "run-current",
                "2026-12-01T10:00:00Z",
                "2026-12-01T10:05:00Z",
                "SUCCESS",
                "FULLY_COMMITTED",
                "v12.3.2",
                "12",
                "snap-set-001",
                "snap-rules-001",
                _sample_jsonl_bytes("run-current", "Current December 1 committed warehouse."),
            ),
        ]

        if variant == "failed-precommit":
            runs.append(
                (
                    "run-failed-precommit",
                    "2026-12-02T10:00:00Z",
                    "2026-12-02T10:01:00Z",
                    "FAILED",
                    "ROLLED_BACK",
                    "v12.3.2",
                    "12",
                    "snap-set-001",
                    "snap-rules-001",
                    _sample_jsonl_bytes("run-failed-precommit", "Pre-commit failure rolled back."),
                )
            )
        elif variant == "partial-commit":
            runs.append(
                (
                    "run-partial-commit",
                    "2026-12-02T10:00:00Z",
                    "2026-12-02T10:02:00Z",
                    "FAILED",
                    "RECOVERY_REQUIRED",
                    "v12.3.2",
                    "12",
                    "snap-set-001",
                    "snap-rules-001",
                    _sample_jsonl_bytes("run-partial-commit", "Post-DuckDB SQLite commit failed."),
                )
            )

        scon.executemany(
            """
            INSERT INTO cp_runs (
                run_id, started_at, finished_at, status, commit_state,
                application_version, schema_version, settings_snapshot_id,
                rules_snapshot_id, execution_log
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            runs,
        )
        scon.commit()
    finally:
        scon.close()


def build_decision_fixture(variant: str, output: str | Path) -> Path:
    """Create an isolated synthetic fixture for `variant` at `output` and self-verify it."""
    if variant not in SUPPORTED_VARIANTS:
        raise ValueError(f"Unsupported variant '{variant}'. Expected one of {SUPPORTED_VARIANTS}.")

    dest_dir = validate_fixture_destination(output)
    dest_dir.mkdir(parents=True, exist_ok=False)

    try:
        duckdb_path, cp_path = create_full_atlas_databases(dest_dir)
        seed_overview_gold_tables(duckdb_path, as_of_date=date(2026, 12, 1))
        november_nw = 900_000.0 if variant == "second-profile" else 1_000_000.0
        if variant == "comparators":
            _seed_comparators_facts(duckdb_path)
        else:
            _seed_calendar_and_november_fact(duckdb_path, november_net_worth=november_nw)

        settings_name = "second_settings.toml" if variant == "second-profile" else "settings.toml"
        rules_name = "second_rules.toml" if variant == "second-profile" else "rules.toml"
        settings_path = dest_dir / settings_name
        rules_path = dest_dir / rules_name

        settings_payload = {
            "database": {
                "target_db_base_path": dest_dir.as_posix(),
                "target_db_name": duckdb_path.name,
                "raw_document_store_name": cp_path.name,
                "disable_file_discoverer": False,
            }
        }
        rules_payload = {"DEFAULT_CURRENCY_ID": "INR_INR"}

        settings_path.write_text(
            f"[database]\n"
            f'target_db_base_path = "{dest_dir.as_posix()}"\n'
            f'target_db_name = "{duckdb_path.name}"\n'
            f'raw_document_store_name = "{cp_path.name}"\n'
            f"disable_file_discoverer = false\n",
            encoding="utf-8",
        )
        rules_path.write_text('DEFAULT_CURRENCY_ID = "INR_INR"\n', encoding="utf-8")

        _seed_control_plane_runs(
            cp_path,
            settings_payload=settings_payload,
            rules_payload=rules_payload,
            variant=variant,
        )

        if variant == "locked":
            (dest_dir / "pipeline.lock").write_text("locked-for-manual-test\n", encoding="utf-8")
        elif variant == "missing-control":
            cp_path.unlink()
        elif variant == "incompatible":
            dcon = duckdb.connect(database=str(duckdb_path))
            try:
                dcon.execute("DROP TABLE silver.dim_calendar;")
            finally:
                dcon.close()

        # Self-verify fixture invariants before returning
        loaded = PFETLProfile.load(settings_path, rules_path, label=f"Decision {variant}")
        if not loaded.is_ok or loaded.profile is None:
            raise RuntimeError(f"Fixture profile failed to load: {loaded.error}")

        dcon = duckdb.connect(database=str(duckdb_path), read_only=True)
        try:
            if variant == "comparators":
                row = dcon.execute(
                    'SELECT "Total_Net_Worth_Market" FROM gold.core_monthly_fact '
                    "WHERE \"MONTH_END_DATE\" = DATE '2026-10-31';"
                ).fetchone()
                if row is None or float(row[0]) != 1_000_000.0:
                    raise RuntimeError(f"Expected Oct 2026 net worth 1000000.0, got {row}.")
            else:
                row = dcon.execute(
                    'SELECT "Total_Net_Worth_Market" FROM gold.core_monthly_fact '
                    "WHERE \"MONTH_END_DATE\" = DATE '2026-11-30';"
                ).fetchone()
                if row is None or float(row[0]) != november_nw:
                    raise RuntimeError(f"Expected Nov 2026 net worth {november_nw}, got {row}.")
        finally:
            dcon.close()

        heads = PFETLCatalog(loaded.profile).get_run_heads()
        if variant != "missing-control" and (
            heads.committed is None or heads.committed.run_id != "run-current"
        ):
            raise RuntimeError(f"Unexpected committed head for {variant}: {heads.committed}")

        if variant in {
            "base",
            "second-profile",
            "failed-precommit",
            "partial-commit",
            "comparators",
        }:
            _, compat = PFETLCatalog(loaded.profile).discover()
            if compat.status != CompatibilityStatus.COMPATIBLE:
                raise RuntimeError(
                    f"Fixture '{variant}' failed compatibility self-check: {compat.diagnostics}"
                )

        return dest_dir
    except Exception:
        shutil.rmtree(dest_dir, ignore_errors=True)
        raise


def show_decisions(output: str | Path) -> dict[str, Any]:
    """Load a prebuilt `comparators` fixture read-only and return evaluated Phase 002 checks."""
    dest_dir = validate_existing_fixture_destination(output)
    settings_path = dest_dir / "settings.toml"
    rules_path = dest_dir / "rules.toml"
    loaded = PFETLProfile.load(settings_path, rules_path, label="Comparators Inspection")
    if not loaded.is_ok or loaded.profile is None:
        raise RuntimeError(f"Failed to load prebuilt fixture profile: {loaded.error}")

    profile = loaded.profile
    session = AppSessionManager(initial_profile=profile)
    ctx = session.ensure_hydrated()
    eval_date = date(2026, 12, 1)

    oct_scope = resolve_decision_scope(
        ctx,
        PeriodRequest(
            preset=PeriodPreset.SELECTED_MONTH,
            selected_month="2026-10",
            comparison_mode=ComparisonMode.PREVIOUS_PERIOD,
        ),
        eval_date,
    )
    assert oct_scope is not None

    with DuckDBReader(profile).session() as db:
        monthly_rows = db.fetch_all(
            """
            SELECT "MONTH_START_DATE", "MONTH_END_DATE", "Total_Income",
                   "Total_Expense", "Net_Cashflow_Month", "Total_Net_Worth_Market"
            FROM gold.core_monthly_fact
            WHERE "MONTH_START_DATE" IN (DATE '2026-09-01', DATE '2026-10-01')
            ORDER BY "MONTH_START_DATE" ASC;
            """
        )
        driver_rows = db.fetch_all(
            """
            SELECT "MONTH_START_DATE", "CATEGORY_ID", "CATEGORY_NAME", "Total_Monthly_Spend"
            FROM gold.cashflow_expense_breakdown
            WHERE "MONTH_START_DATE" IN (DATE '2026-09-01', DATE '2026-10-01')
            ORDER BY "MONTH_START_DATE" ASC, "CATEGORY_ID" ASC;
            """
        )
        partial_ok = PeriodResolver(db).validate_complete_months(
            date(2026, 10, 1), date(2026, 10, 15)
        )
        sparse_py = PeriodResolver(db).resolve_decision_windows(
            PeriodRequest(
                preset=PeriodPreset.SELECTED_MONTH,
                selected_month="2025-10",
                comparison_mode=ComparisonMode.SAME_PERIOD_PREVIOUS_YEAR,
            ),
            eval_date,
        )

    exp_sep = sum_flows(
        [(r["MONTH_START_DATE"], r["Total_Expense"]) for r in monthly_rows],
        [date(2026, 9, 1)],
        metric_id="spending.expense",
        currency_id=oct_scope.currency_id,
    )
    exp_oct = sum_flows(
        [(r["MONTH_START_DATE"], r["Total_Expense"]) for r in monthly_rows],
        [date(2026, 10, 1)],
        metric_id="spending.expense",
        currency_id=oct_scope.currency_id,
    )
    exp_comp = compare(exp_oct, exp_sep, comparator_kind=ComparatorKind.PRIOR_WINDOW)

    curr_drivers = [
        (str(r["CATEGORY_ID"]), str(r["CATEGORY_NAME"]), r["Total_Monthly_Spend"])
        for r in driver_rows
        if r["MONTH_START_DATE"] == date(2026, 10, 1)
    ]
    base_drivers = [
        (str(r["CATEGORY_ID"]), str(r["CATEGORY_NAME"]), r["Total_Monthly_Spend"])
        for r in driver_rows
        if r["MONTH_START_DATE"] == date(2026, 9, 1)
    ]
    bridge_ok = reconcile_drivers(curr_drivers, base_drivers, exp_comp.absolute_delta)
    bridge_incomplete = reconcile_drivers(
        [d for d in curr_drivers if d[0] == "cat_travel"],
        [d for d in base_drivers if d[0] == "cat_travel"],
        exp_comp.absolute_delta,
    )

    multi_stock = latest_stock(
        [(r["MONTH_END_DATE"], r["Total_Net_Worth_Market"]) for r in monthly_rows],
        date(2026, 9, 1),
        date(2026, 10, 31),
        metric_id="wealth.market_net_worth",
        currency_id=oct_scope.currency_id,
    )
    surplus_2m = sum_flows(
        [(r["MONTH_START_DATE"], r["Net_Cashflow_Month"]) for r in monthly_rows],
        [date(2026, 9, 1), date(2026, 10, 1)],
        metric_id="spending.cash_surplus",
        currency_id=oct_scope.currency_id,
    )
    income_2m = sum_flows(
        [(r["MONTH_START_DATE"], r["Total_Income"]) for r in monthly_rows],
        [date(2026, 9, 1), date(2026, 10, 1)],
        metric_id="spending.cash_income",
        currency_id=oct_scope.currency_id,
    )
    savings_rate_2m = ratio(surplus_2m, income_2m, metric_id="spending.savings_rate")

    # Edge cases
    def _obs(val: str, curr: str) -> Observation:
        return Observation(
            metric_id="edge.sample",
            value=Decimal(val),
            unit=MetricUnit.MONEY,
            currency_id=curr,
            basis=MetricBasis.FLOW,
        )

    zero_base = compare(_obs("10", "INR_INR"), _obs("0", "INR_INR"))
    neg_base = compare(_obs("10", "INR_INR"), _obs("-5", "INR_INR"))
    mixed_ccy = compare(_obs("12", "USD_USD"), _obs("10", "INR_INR"))

    return {
        "expense_change": exp_comp,
        "bridge_ok": bridge_ok,
        "bridge_incomplete": bridge_incomplete,
        "multi_stock": multi_stock,
        "savings_rate_2m": savings_rate_2m,
        "zero_base": zero_base,
        "neg_base": neg_base,
        "mixed_ccy": mixed_ccy,
        "partial_oct15_complete": partial_ok[1],
        "sparse_py_empty": sparse_py.baseline.is_empty if sparse_py.baseline else True,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for generating or inspecting isolated manual decision fixtures."""
    parser = argparse.ArgumentParser(
        description="Build or inspect isolated synthetic PFETL decision fixture databases."
    )
    parser.add_argument(
        "--variant",
        required=True,
        choices=SUPPORTED_VARIANTS,
        help="Fixture variant to build or inspect.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Destination directory under outputs/decision-manual/.",
    )
    parser.add_argument(
        "--show-decisions",
        action="store_true",
        help="Load an existing prebuilt comparators fixture read-only and print decision checks.",
    )
    args = parser.parse_args(argv)
    try:
        if args.show_decisions:
            if args.variant != "comparators":
                raise ValueError("--show-decisions requires --variant comparators.")
            summary = show_decisions(args.output)
            exp_comp = summary["expense_change"]
            bridge_ok = summary["bridge_ok"]
            bridge_inc = summary["bridge_incomplete"]
            print(
                f"Expense Sep->Oct: delta={exp_comp.absolute_delta} "
                f"rel_pct={exp_comp.relative_delta_pct}%"
            )
            print(
                f"Drivers: {[(d.label, str(d.delta)) for d in bridge_ok.drivers]} "
                f"residual={bridge_ok.residual} ({bridge_ok.status})"
            )
            print(f"Multi-month stock: {summary['multi_stock'].value}")
            print(f"2M Cash savings rate: {summary['savings_rate_2m'].value}%")
            print(
                f"Zero baseline 0->10: abs={summary['zero_base'].absolute_delta} "
                f"rel={summary['zero_base'].relative_delta_pct}"
            )
            print(
                f"Negative baseline -5->10: abs={summary['neg_base'].absolute_delta} "
                f"rel={summary['neg_base'].relative_delta_pct}"
            )
            print(
                f"Mixed currency INR->USD: conf={summary['mixed_ccy'].confidence} "
                f"reason={summary['mixed_ccy'].reason}"
            )
            print(
                f"Incomplete drivers residual: {bridge_inc.residual} ({bridge_inc.status}); "
                f"Oct15 complete={summary['partial_oct15_complete']}; "
                f"Sparse prior-year empty={summary['sparse_py_empty']}"
            )
            return 0

        dest = build_decision_fixture(args.variant, args.output)
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Built '{args.variant}' decision fixture at: {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
