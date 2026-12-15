"""Tests for ``persistence.database`` lifecycle, migrations, and error translation."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from pfetl_analytics_studio.persistence import (
    CURRENT_SCHEMA_VERSION,
    MalformedPersistedPayloadError,
    PersistenceIntegrityError,
    PersistenceUnavailableError,
    SchemaMigrationError,
    StudioDatabase,
    StudioStateStore,
    apply_migrations,
)


def test_migrations_from_v1_preserve_existing_user_data(tmp_path: Path) -> None:
    """Upgrade a v1 ``studio.sqlite`` database to v5 without losing profiles or prefs."""
    db_path = tmp_path / "legacy_v1.sqlite"
    raw = sqlite3.connect(db_path)
    raw.execute(
        """
        CREATE TABLE recent_profiles (
            profile_id TEXT PRIMARY KEY,
            label TEXT NOT NULL,
            settings_path TEXT NOT NULL,
            rules_path TEXT NOT NULL,
            last_opened_at TEXT NOT NULL
        );
        """
    )
    raw.execute(
        """
        CREATE TABLE app_preferences (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        """
    )
    raw.execute(
        """
        INSERT INTO recent_profiles VALUES (
            'prof-124', 'Studio 1.2.4 Profile', '/a/settings.toml',
            '/a/rules.toml', '2026-01-01T00:00:00+00:00'
        );
        """
    )
    raw.execute(
        """
        INSERT INTO app_preferences VALUES (
            'theme_mode', 'dark', '2026-01-01T00:00:00+00:00'
        );
        """
    )
    raw.execute("PRAGMA user_version = 1;")
    raw.commit()
    raw.close()

    with StudioStateStore(db_path=db_path) as store:
        profiles = store.profiles.get_recent_profiles()
        assert len(profiles) == 1
        assert profiles[0].profile_id == "prof-124"
        assert profiles[0].is_pinned is False
        assert store.preferences.get_preference("theme_mode") == "dark"

    # Re-opening is idempotent and preserves schema version
    with StudioDatabase(db_path) as db:
        ver_row = db.fetch_one("PRAGMA user_version;")
        assert ver_row is not None and ver_row[0] == CURRENT_SCHEMA_VERSION
        assert apply_migrations(db) == CURRENT_SCHEMA_VERSION


def test_database_error_translation_and_rollback(tmp_path: Path) -> None:
    """Verify integrity, unavailable, migration, and malformed JSON error types."""
    db_path = tmp_path / "errors.sqlite"
    with StudioDatabase(db_path) as db:
        assert apply_migrations(db) == CURRENT_SCHEMA_VERSION
        with db.transaction() as cur:
            cur.execute(
                "INSERT INTO app_preferences (key, value, updated_at) VALUES (?, ?, ?);",
                ("k1", "v1", "2026-01-01T00:00:00+00:00"),
            )

        with pytest.raises(PersistenceIntegrityError):
            with db.transaction() as cur:
                cur.execute(
                    "INSERT INTO app_preferences (key, value, updated_at) VALUES (?, ?, ?);",
                    ("k1", "v2", "2026-01-01T00:00:00+00:00"),
                )

        # Malformed JSON in saved_views raises MalformedPersistedPayloadError
        with db.transaction() as cur:
            cur.execute(
                """
                INSERT INTO saved_views (
                    view_id, profile_id, name, kind, context_json, spec_json,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    "bad-v1",
                    "p1",
                    "Corrupt View",
                    "sql",
                    "{not-valid-json",
                    "{}",
                    "2026-01-01T00:00:00+00:00",
                    "2026-01-01T00:00:00+00:00",
                ),
            )

    with StudioStateStore(db_path=db_path) as store:
        with pytest.raises(MalformedPersistedPayloadError):
            store.saved_views.get_saved_view("bad-v1")

    # Corrupted file triggers PersistenceUnavailableError / SchemaMigrationError
    corrupt_path = tmp_path / "not_a_db.sqlite"
    corrupt_path.write_text("not sqlite data", encoding="utf-8")
    with StudioDatabase(corrupt_path) as bad_db:
        with pytest.raises((PersistenceUnavailableError, SchemaMigrationError)):
            apply_migrations(bad_db)
