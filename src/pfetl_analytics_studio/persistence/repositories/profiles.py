"""Repository for recent and pinned PFETL profiles in ``studio.sqlite``.

Owned tables: ``recent_profiles``.
Transactions: single-statement explicit write transactions; read queries use
read-only fetches.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from pfetl_analytics_studio.persistence.database import StudioDatabase
from pfetl_analytics_studio.persistence.models import RecentProfileRecord
from pfetl_analytics_studio.profile import PFETLProfile


class ProfilesRepository:
    """Typed CRUD repository for Studio-owned recent and pinned profiles."""

    def __init__(self, db: StudioDatabase) -> None:
        """Bind repository to centralized ``StudioDatabase`` session."""
        self._db = db

    def record_profile_opened(
        self,
        profile: PFETLProfile,
        opened_at: datetime | None = None,
    ) -> None:
        """Upsert a profile into ``recent_profiles`` updating ``last_opened_at``."""
        timestamp = (opened_at or datetime.now(UTC)).isoformat()
        with self._db.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO recent_profiles (
                    profile_id, label, settings_path, rules_path, last_opened_at
                ) VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(profile_id) DO UPDATE SET
                    label = excluded.label,
                    settings_path = excluded.settings_path,
                    rules_path = excluded.rules_path,
                    last_opened_at = excluded.last_opened_at;
                """,
                (
                    profile.profile_id,
                    profile.label,
                    str(profile.settings_path),
                    str(profile.rules_path),
                    timestamp,
                ),
            )

    def save_profile(
        self,
        profile: PFETLProfile,
        *,
        label: str | None = None,
        is_pinned: bool = False,
        notes: str = "",
        opened_at: datetime | None = None,
    ) -> None:
        """Save or update a profile with optional custom label, pin state, and notes."""
        timestamp = (opened_at or datetime.now(UTC)).isoformat()
        resolved_label = (label or profile.label).strip() or profile.label
        with self._db.transaction() as cursor:
            cursor.execute(
                """
                INSERT INTO recent_profiles (
                    profile_id, label, settings_path, rules_path, last_opened_at, is_pinned, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(profile_id) DO UPDATE SET
                    label = excluded.label,
                    settings_path = excluded.settings_path,
                    rules_path = excluded.rules_path,
                    last_opened_at = excluded.last_opened_at,
                    is_pinned = CASE WHEN excluded.is_pinned = 1 THEN 1 ELSE recent_profiles.is_pinned END,
                    notes = CASE WHEN excluded.notes <> '' THEN excluded.notes ELSE recent_profiles.notes END;
                """,
                (
                    profile.profile_id,
                    resolved_label,
                    str(profile.settings_path),
                    str(profile.rules_path),
                    timestamp,
                    1 if is_pinned else 0,
                    notes.strip(),
                ),
            )

    def set_profile_pinned(self, profile_id: str, pinned: bool) -> None:
        """Pin or unpin a saved profile so it stays at the top of the Profile Hub."""
        with self._db.transaction() as cursor:
            cursor.execute(
                "UPDATE recent_profiles SET is_pinned = ? WHERE profile_id = ?;",
                (1 if pinned else 0, profile_id),
            )

    def rename_profile(self, profile_id: str, new_label: str) -> None:
        """Rename a saved profile's display label."""
        clean = new_label.strip()
        if not clean:
            raise ValueError("Profile label cannot be empty.")
        with self._db.transaction() as cursor:
            cursor.execute(
                "UPDATE recent_profiles SET label = ? WHERE profile_id = ?;",
                (clean, profile_id),
            )

    def get_recent_profiles(self, limit: int = 25) -> list[RecentProfileRecord]:
        """Fetch saved/recent profiles ordered by pinned first, then most recently opened."""
        rows = self._db.fetch_all(
            """
            SELECT profile_id, label, settings_path, rules_path, last_opened_at, is_pinned, notes
            FROM recent_profiles
            ORDER BY is_pinned DESC, last_opened_at DESC
            LIMIT ?;
            """,
            (limit,),
        )
        return [
            RecentProfileRecord(
                profile_id=str(row["profile_id"]),
                label=str(row["label"]),
                settings_path=Path(str(row["settings_path"])),
                rules_path=Path(str(row["rules_path"])),
                last_opened_at=datetime.fromisoformat(str(row["last_opened_at"])),
                is_pinned=bool(row["is_pinned"]),
                notes=str(row["notes"] or ""),
            )
            for row in rows
        ]

    def remove_recent_profile(self, profile_id: str) -> None:
        """Remove a profile from ``recent_profiles``."""
        with self._db.transaction() as cursor:
            cursor.execute("DELETE FROM recent_profiles WHERE profile_id = ?;", (profile_id,))

    def clear_recent_profiles(self) -> None:
        """Clear all entries in ``recent_profiles``."""
        with self._db.transaction() as cursor:
            cursor.execute("DELETE FROM recent_profiles;")


__all__ = ["ProfilesRepository"]
