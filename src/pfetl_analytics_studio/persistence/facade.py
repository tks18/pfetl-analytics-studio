"""Thin delegating ``StudioStateStore`` facade over modular persistence repositories.

Notes
-----
Temporary compatibility bridge preserving the historical ``StudioStateStore`` API
without duplicating SQL. Remaining callers under ``pages/`` will migrate
directly to repository contracts during workspace decomposition phases.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from types import TracebackType

from pfetl_analytics_studio.contracts.json import JsonObject
from pfetl_analytics_studio.persistence.database import StudioDatabase
from pfetl_analytics_studio.persistence.migrations import apply_migrations
from pfetl_analytics_studio.persistence.models import (
    RecentProfileRecord,
    ReportRunRecord,
    SavedReportRecord,
    SavedViewDefinition,
    SavedViewKind,
    SqlDatasource,
)
from pfetl_analytics_studio.persistence.repositories import (
    PreferencesRepository,
    ProfilesRepository,
    ReportDefinitionsRepository,
    ReportRunsRepository,
    SavedViewsRepository,
)
from pfetl_analytics_studio.profile import PFETLProfile


class StudioStateStore:
    """Delegating facade over ``studio.sqlite`` repositories."""

    def __init__(self, db_path: Path | None = None) -> None:
        """Initialize database session, apply schema migrations, and bind repositories."""
        self._db = StudioDatabase(db_path=db_path)
        self.db_path = self._db.db_path
        apply_migrations(self._db)
        self.profiles = ProfilesRepository(self._db)
        self.preferences = PreferencesRepository(self._db)
        self.saved_views = SavedViewsRepository(self._db, self.preferences)
        self.report_definitions = ReportDefinitionsRepository(self._db)
        self.report_runs = ReportRunsRepository(self._db)

    def _get_connection(self) -> sqlite3.Connection:
        """Expose active SQLite connection for legacy tests inspecting raw schema state."""
        return self._db.connection

    def record_profile_opened(
        self,
        profile: PFETLProfile,
        opened_at: datetime | None = None,
    ) -> None:
        """Delegate profile open upsert to ``ProfilesRepository``."""
        self.profiles.record_profile_opened(profile, opened_at=opened_at)

    def save_profile(
        self,
        profile: PFETLProfile,
        *,
        label: str | None = None,
        is_pinned: bool = False,
        notes: str = "",
        opened_at: datetime | None = None,
    ) -> None:
        """Delegate profile save/update to ``ProfilesRepository``."""
        self.profiles.save_profile(
            profile,
            label=label,
            is_pinned=is_pinned,
            notes=notes,
            opened_at=opened_at,
        )

    def set_profile_pinned(self, profile_id: str, pinned: bool) -> None:
        """Delegate pin update to ``ProfilesRepository``."""
        self.profiles.set_profile_pinned(profile_id, pinned)

    def rename_profile(self, profile_id: str, new_label: str) -> None:
        """Delegate profile rename to ``ProfilesRepository``."""
        self.profiles.rename_profile(profile_id, new_label)

    def get_recent_profiles(self, limit: int = 25) -> list[RecentProfileRecord]:
        """Delegate recent profile listing to ``ProfilesRepository``."""
        return self.profiles.get_recent_profiles(limit=limit)

    def remove_recent_profile(self, profile_id: str) -> None:
        """Delegate profile deletion to ``ProfilesRepository``."""
        self.profiles.remove_recent_profile(profile_id)

    def clear_recent_profiles(self) -> None:
        """Delegate clearing recent profiles to ``ProfilesRepository``."""
        self.profiles.clear_recent_profiles()

    def get_preference(self, key: str, default: str | None = None) -> str | None:
        """Delegate preference lookup to ``PreferencesRepository``."""
        return self.preferences.get_preference(key, default=default)

    def set_preference(self, key: str, value: str) -> None:
        """Delegate preference write to ``PreferencesRepository``."""
        self.preferences.set_preference(key, value)

    def delete_preference(self, key: str) -> None:
        """Delegate preference deletion to ``PreferencesRepository``."""
        self.preferences.delete_preference(key)

    def create_saved_view(
        self,
        profile_id: str,
        name: str,
        kind: SavedViewKind,
        *,
        description: str = "",
        datasource: SqlDatasource = SqlDatasource.DUCKDB,
        page: str = "explorer",
        query_spec: JsonObject | None = None,
        sql_text: str = "",
        period_override: JsonObject | None = None,
        filter_override: JsonObject | None = None,
        is_starter: bool = False,
        category: str = "Custom",
    ) -> SavedViewDefinition:
        """Delegate saved view creation to ``SavedViewsRepository``."""
        return self.saved_views.create_saved_view(
            profile_id,
            name,
            kind,
            description=description,
            datasource=datasource,
            page=page,
            query_spec=query_spec,
            sql_text=sql_text,
            period_override=period_override,
            filter_override=filter_override,
            is_starter=is_starter,
            category=category,
        )

    def get_saved_view(self, view_id: str) -> SavedViewDefinition | None:
        """Delegate saved view fetch to ``SavedViewsRepository``."""
        return self.saved_views.get_saved_view(view_id)

    def list_saved_views(
        self,
        profile_id: str,
        *,
        kind: SavedViewKind | None = None,
    ) -> list[SavedViewDefinition]:
        """Delegate saved view listing to ``SavedViewsRepository``."""
        return self.saved_views.list_saved_views(profile_id, kind=kind)

    def update_saved_view(
        self,
        view_id: str,
        *,
        name: str | None = None,
        description: str | None = None,
        datasource: SqlDatasource | None = None,
        category: str | None = None,
        query_spec: JsonObject | None = None,
        sql_text: str | None = None,
        period_override: JsonObject | None = None,
        filter_override: JsonObject | None = None,
    ) -> SavedViewDefinition:
        """Delegate saved view update to ``SavedViewsRepository``."""
        return self.saved_views.update_saved_view(
            view_id,
            name=name,
            description=description,
            datasource=datasource,
            category=category,
            query_spec=query_spec,
            sql_text=sql_text,
            period_override=period_override,
            filter_override=filter_override,
        )

    def delete_saved_view(self, view_id: str) -> None:
        """Delegate saved view deletion to ``SavedViewsRepository``."""
        self.saved_views.delete_saved_view(view_id)

    def seed_default_sql_starters(
        self,
        profile_id: str,
        *,
        force_restore: bool = False,
    ) -> int:
        """Delegate starter seeding to ``SavedViewsRepository``."""
        return self.saved_views.seed_default_sql_starters(
            profile_id,
            force_restore=force_restore,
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
        """Delegate report definition persistence to ``ReportDefinitionsRepository``."""
        return self.report_definitions.save_report_definition(
            profile_id,
            name,
            definition_json,
            report_id=report_id,
            description=description,
        )

    def get_report_definition(self, report_id: str) -> SavedReportRecord | None:
        """Delegate report definition lookup to ``ReportDefinitionsRepository``."""
        return self.report_definitions.get_report_definition(report_id)

    def list_report_definitions(self, profile_id: str) -> list[SavedReportRecord]:
        """Delegate report definition listing to ``ReportDefinitionsRepository``."""
        return self.report_definitions.list_report_definitions(profile_id)

    def delete_report_definition(self, report_id: str) -> None:
        """Delegate report definition deletion to ``ReportDefinitionsRepository``."""
        self.report_definitions.delete_report_definition(report_id)

    def rename_report_definition(self, report_id: str, new_name: str) -> SavedReportRecord:
        """Delegate report definition rename to ``ReportDefinitionsRepository``."""
        return self.report_definitions.rename_report_definition(report_id, new_name)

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
        """Delegate report run recording to ``ReportRunsRepository``."""
        return self.report_runs.record_report_run(
            report_id,
            pfetl_run_id,
            period_json,
            output_format,
            output_path=output_path,
            generated_at=generated_at,
        )

    def list_report_runs(
        self,
        *,
        report_id: str | None = None,
        limit: int = 50,
    ) -> list[ReportRunRecord]:
        """Delegate report run listing to ``ReportRunsRepository``."""
        return self.report_runs.list_report_runs(report_id=report_id, limit=limit)

    def close(self) -> None:
        """Close the underlying ``StudioDatabase`` connection."""
        self._db.close()

    def __enter__(self) -> StudioStateStore:
        """Enter context manager returning ``self``."""
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Close underlying database connection upon exit."""
        self.close()


__all__ = ["StudioStateStore"]
