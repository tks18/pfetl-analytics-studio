"""Ordered, idempotent schema initialization and migrations for ``studio.sqlite``."""

from __future__ import annotations

import sqlite3

from pfetl_analytics_studio.persistence.database import StudioDatabase
from pfetl_analytics_studio.persistence.errors import SchemaMigrationError

CURRENT_SCHEMA_VERSION = 5


def apply_migrations(db: StudioDatabase) -> int:
    """Initialize tables and run ordered additive migrations up to ``CURRENT_SCHEMA_VERSION``.

    Parameters
    ----------
    db : StudioDatabase
        Centralized SQLite database connection wrapper.

    Returns
    -------
    int
        Final verified ``PRAGMA user_version`` after migrations complete.

    Raises
    ------
    SchemaMigrationError
        If reading ``user_version`` or applying any migration step fails.
    """
    try:
        conn = db.connection
        cursor = conn.cursor()
        row = cursor.execute("PRAGMA user_version;").fetchone()
        version = int(row[0]) if row else 0

        if version < 1:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS recent_profiles (
                    profile_id TEXT PRIMARY KEY,
                    label TEXT NOT NULL,
                    settings_path TEXT NOT NULL,
                    rules_path TEXT NOT NULL,
                    last_opened_at TEXT NOT NULL
                );
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS app_preferences (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                """
            )
            cursor.execute("PRAGMA user_version = 1;")
            version = 1

        if version < 2:
            cols = {
                str(r["name"])
                for r in cursor.execute("PRAGMA table_info(recent_profiles);").fetchall()
            }
            if "is_pinned" not in cols:
                cursor.execute(
                    "ALTER TABLE recent_profiles ADD COLUMN is_pinned INTEGER NOT NULL DEFAULT 0;"
                )
            if "notes" not in cols:
                cursor.execute(
                    "ALTER TABLE recent_profiles ADD COLUMN notes TEXT NOT NULL DEFAULT '';"
                )
            cursor.execute("PRAGMA user_version = 2;")
            version = 2

        if version < 3:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS saved_views (
                    view_id TEXT PRIMARY KEY,
                    profile_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    kind TEXT NOT NULL,
                    datasource TEXT NOT NULL DEFAULT 'duckdb',
                    page TEXT NOT NULL DEFAULT 'explorer',
                    context_json TEXT NOT NULL DEFAULT '{}',
                    spec_json TEXT NOT NULL DEFAULT '{}',
                    sql_text TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(profile_id, name)
                );
                """
            )
            cursor.execute("PRAGMA user_version = 3;")
            version = 3

        if version < 4:
            sv_cols = {
                str(r["name"]) for r in cursor.execute("PRAGMA table_info(saved_views);").fetchall()
            }
            if "is_starter" not in sv_cols:
                cursor.execute(
                    "ALTER TABLE saved_views ADD COLUMN is_starter INTEGER NOT NULL DEFAULT 0;"
                )
            if "category" not in sv_cols:
                cursor.execute(
                    "ALTER TABLE saved_views ADD COLUMN category TEXT NOT NULL DEFAULT 'Custom';"
                )
            cursor.execute("PRAGMA user_version = 4;")
            version = 4

        if version < 5:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS saved_reports (
                    report_id TEXT PRIMARY KEY,
                    profile_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    definition_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(profile_id, name)
                );
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS report_runs (
                    report_run_id TEXT PRIMARY KEY,
                    report_id TEXT NOT NULL,
                    pfetl_run_id TEXT NOT NULL,
                    period_json TEXT NOT NULL,
                    output_format TEXT NOT NULL,
                    output_path TEXT NOT NULL DEFAULT '',
                    generated_at TEXT NOT NULL
                );
                """
            )
            cursor.execute("PRAGMA user_version = 5;")
            version = 5

        return version
    except sqlite3.Error as exc:
        raise SchemaMigrationError(f"Failed to initialize or migrate studio.sqlite: {exc}") from exc


__all__ = [
    "CURRENT_SCHEMA_VERSION",
    "apply_migrations",
]
