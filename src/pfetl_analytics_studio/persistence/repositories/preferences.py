"""Repository for persistent application preferences in ``studio.sqlite``.

Owned tables: ``app_preferences``.
Serialization: string key/value pairs with ISO-8601 UTC ``updated_at`` timestamps.
"""

from __future__ import annotations

from datetime import UTC, datetime

from pfetl_analytics_studio.persistence.database import StudioDatabase


class PreferencesRepository:
    """Typed CRUD repository for Studio-owned application preferences."""

    def __init__(self, db: StudioDatabase) -> None:
        """Bind repository to centralized ``StudioDatabase`` session."""
        self._db = db

    def get_preference(self, key: str, default: str | None = None) -> str | None:
        """Retrieve an application preference value, or ``default`` when absent."""
        row = self._db.fetch_one("SELECT value FROM app_preferences WHERE key = ?;", (key,))
        if row is not None:
            return str(row["value"])
        return default

    def set_preference(self, key: str, value: str) -> None:
        """Insert or update an application preference value."""
        timestamp = datetime.now(UTC).isoformat()
        with self._db.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO app_preferences (key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    updated_at = excluded.updated_at;
                """,
                (key, value, timestamp),
            )

    def delete_preference(self, key: str) -> None:
        """Delete an application preference entry by key."""
        with self._db.transaction() as cursor:
            cursor.execute("DELETE FROM app_preferences WHERE key = ?;", (key,))


__all__ = ["PreferencesRepository"]
