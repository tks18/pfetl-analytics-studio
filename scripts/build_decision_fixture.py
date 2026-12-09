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
from pathlib import Path
from typing import Any

import duckdb
from tests.fixtures.build_fixture_databases import (
    create_full_atlas_databases,
    seed_overview_gold_tables,
)

from pfetl_analytics_studio.data import CompatibilityStatus, PFETLCatalog
from pfetl_analytics_studio.profile import PFETLProfile

SUPPORTED_VARIANTS: tuple[str, ...] = (
    "base",
    "locked",
    "failed-precommit",
    "partial-commit",
    "missing-control",
    "incompatible",
    "second-profile",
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

        if variant in {"base", "second-profile", "failed-precommit", "partial-commit"}:
            _, compat = PFETLCatalog(loaded.profile).discover()
            if compat.status != CompatibilityStatus.COMPATIBLE:
                raise RuntimeError(
                    f"Fixture '{variant}' failed compatibility self-check: {compat.diagnostics}"
                )

        return dest_dir
    except Exception:
        shutil.rmtree(dest_dir, ignore_errors=True)
        raise


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for generating isolated manual decision fixtures."""
    parser = argparse.ArgumentParser(
        description="Build isolated synthetic PFETL decision fixture databases."
    )
    parser.add_argument(
        "--variant",
        required=True,
        choices=SUPPORTED_VARIANTS,
        help="Fixture variant to build.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="New destination directory under outputs/decision-manual/.",
    )
    args = parser.parse_args(argv)
    try:
        dest = build_decision_fixture(args.variant, args.output)
    except Exception as exc:  # noqa: BLE001
        print(f"Error building fixture: {exc}", file=sys.stderr)
        return 1
    print(f"Built '{args.variant}' decision fixture at: {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
