"""Repository for persisted report execution history in ``studio.sqlite``.

Owned tables: ``report_runs``.
Preserves ``pfetl_run_id`` and ``period_json`` provenance metadata across reruns.
"""

from __future__ import annotations

import sqlite3
import uuid
from datetime import UTC, datetime

from pfetl_analytics_studio.persistence.database import StudioDatabase
from pfetl_analytics_studio.persistence.models import ReportRunRecord


class ReportRunsRepository:
    """Typed repository for Studio-owned report execution history."""

    def __init__(self, db: StudioDatabase) -> None:
        """Bind repository to centralized ``StudioDatabase`` session."""
        self._db = db

    @staticmethod
    def _row_to_report_run(row: sqlite3.Row) -> ReportRunRecord:
        """Convert a ``report_runs`` row into a frozen ``ReportRunRecord``."""
        return ReportRunRecord(
            report_run_id=str(row["report_run_id"]),
            report_id=str(row["report_id"]),
            pfetl_run_id=str(row["pfetl_run_id"]),
            period_json=str(row["period_json"]),
            output_format=str(row["output_format"]),
            output_path=str(row["output_path"] or ""),
            generated_at=datetime.fromisoformat(str(row["generated_at"])),
        )

    def record_report_run(
        self,
        report_id: str,
        pfetl_run_id: str,
        period_json: str,
        output_format: str,
        *,
        output_path: str = "",
        generated_at: datetime | None = None,
    ) -> ReportRunRecord:
        """Persist a report execution / export metadata entry in ``report_runs``."""
        run_record_id = str(uuid.uuid4())
        timestamp = (generated_at or datetime.now(UTC)).isoformat()
        with self._db.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO report_runs (
                    report_run_id, report_id, pfetl_run_id, period_json,
                    output_format, output_path, generated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    run_record_id,
                    report_id,
                    pfetl_run_id,
                    period_json,
                    output_format,
                    output_path,
                    timestamp,
                ),
            )
        return ReportRunRecord(
            report_run_id=run_record_id,
            report_id=report_id,
            pfetl_run_id=pfetl_run_id,
            period_json=period_json,
            output_format=output_format,
            output_path=output_path,
            generated_at=datetime.fromisoformat(timestamp),
        )

    def list_report_runs(
        self,
        *,
        report_id: str | None = None,
        limit: int = 50,
    ) -> list[ReportRunRecord]:
        """List recent report execution records, newest first."""
        if report_id is not None:
            rows = self._db.fetch_all(
                """
                SELECT report_run_id, report_id, pfetl_run_id, period_json,
                       output_format, output_path, generated_at
                FROM report_runs
                WHERE report_id = ?
                ORDER BY generated_at DESC
                LIMIT ?;
                """,
                (report_id, limit),
            )
        else:
            rows = self._db.fetch_all(
                """
                SELECT report_run_id, report_id, pfetl_run_id, period_json,
                       output_format, output_path, generated_at
                FROM report_runs
                ORDER BY generated_at DESC
                LIMIT ?;
                """,
                (limit,),
            )
        return [self._row_to_report_run(r) for r in rows]


__all__ = ["ReportRunsRepository"]
