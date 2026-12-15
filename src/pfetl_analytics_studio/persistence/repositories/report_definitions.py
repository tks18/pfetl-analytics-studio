"""Repository for persisted custom/cloned report definitions in ``studio.sqlite``.

Owned tables: ``saved_reports``.
Uniqueness: ``(profile_id, name)`` uniqueness enforced cleanly; collisions raise ``ValueError``.
"""

from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import UTC, datetime

from pfetl_analytics_studio.persistence.database import StudioDatabase
from pfetl_analytics_studio.persistence.errors import PersistenceIntegrityError
from pfetl_analytics_studio.persistence.models import SavedReportRecord


class ReportDefinitionsRepository:
    """Typed CRUD repository for Studio-owned saved report definitions."""

    def __init__(self, db: StudioDatabase) -> None:
        """Bind repository to centralized ``StudioDatabase`` session."""
        self._db = db

    @staticmethod
    def _row_to_saved_report(row: sqlite3.Row) -> SavedReportRecord:
        """Convert a ``saved_reports`` row into a frozen ``SavedReportRecord``."""
        return SavedReportRecord(
            report_id=str(row["report_id"]),
            profile_id=str(row["profile_id"]),
            name=str(row["name"]),
            description=str(row["description"] or ""),
            definition_json=str(row["definition_json"]),
            created_at=datetime.fromisoformat(str(row["created_at"])),
            updated_at=datetime.fromisoformat(str(row["updated_at"])),
        )

    def save_report_definition(
        self,
        profile_id: str,
        name: str,
        definition_json: str,
        *,
        report_id: str | None = None,
        description: str = "",
    ) -> SavedReportRecord:
        """Create or update a persisted report definition in ``saved_reports``."""
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Report name must not be empty.")
        rid = report_id or str(uuid.uuid4())
        now = datetime.now(UTC).isoformat()
        existing = self.get_report_definition(rid)
        try:
            with self._db.transaction() as cursor:
                if existing is None:
                    cursor.execute(
                        """
                        INSERT INTO saved_reports (
                            report_id, profile_id, name, description,
                            definition_json, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?);
                        """,
                        (
                            rid,
                            profile_id,
                            clean_name,
                            description.strip(),
                            definition_json,
                            now,
                            now,
                        ),
                    )
                else:
                    cursor.execute(
                        """
                        UPDATE saved_reports
                        SET name = ?, description = ?, definition_json = ?, updated_at = ?
                        WHERE report_id = ?;
                        """,
                        (
                            clean_name,
                            description.strip(),
                            definition_json,
                            now,
                            rid,
                        ),
                    )
        except PersistenceIntegrityError as exc:
            raise ValueError(
                f"A saved report named '{clean_name}' already exists for this profile."
            ) from exc

        saved = self.get_report_definition(rid)
        assert saved is not None
        return saved

    def get_report_definition(self, report_id: str) -> SavedReportRecord | None:
        """Fetch a single saved report definition by ``report_id``."""
        row = self._db.fetch_one(
            """
            SELECT report_id, profile_id, name, description,
                   definition_json, created_at, updated_at
            FROM saved_reports
            WHERE report_id = ?;
            """,
            (report_id,),
        )
        return self._row_to_saved_report(row) if row is not None else None

    def list_report_definitions(self, profile_id: str) -> list[SavedReportRecord]:
        """List saved report definitions for ``profile_id``, newest first."""
        rows = self._db.fetch_all(
            """
            SELECT report_id, profile_id, name, description,
                   definition_json, created_at, updated_at
            FROM saved_reports
            WHERE profile_id = ?
            ORDER BY updated_at DESC, name ASC;
            """,
            (profile_id,),
        )
        return [self._row_to_saved_report(r) for r in rows]

    def delete_report_definition(self, report_id: str) -> None:
        """Delete a saved report definition by ``report_id`` (preserves ``report_runs``)."""
        with self._db.transaction() as cursor:
            cursor.execute("DELETE FROM saved_reports WHERE report_id = ?;", (report_id,))

    def rename_report_definition(self, report_id: str, new_name: str) -> SavedReportRecord:
        """Rename a persisted report definition and update its embedded JSON ``name``."""
        clean_name = new_name.strip()
        if not clean_name:
            raise ValueError("Report name must not be empty.")
        existing = self.get_report_definition(report_id)
        if existing is None:
            raise ValueError(f"Saved report '{report_id}' was not found.")
        try:
            payload: object = json.loads(existing.definition_json)
            if isinstance(payload, dict):
                payload["name"] = clean_name
                updated_json = json.dumps(payload)
            else:
                updated_json = existing.definition_json
        except json.JSONDecodeError:
            updated_json = existing.definition_json
        return self.save_report_definition(
            existing.profile_id,
            clean_name,
            updated_json,
            report_id=existing.report_id,
            description=existing.description,
        )


__all__ = ["ReportDefinitionsRepository"]
