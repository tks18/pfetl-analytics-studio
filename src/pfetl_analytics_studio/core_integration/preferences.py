"""Typed persistence wrapper for Core executable selection and history preferences.

Owns
----
- Serialized read-modify-write access to `core_integration_preferences` inside
  Studio's own SQLite `app_preferences` table.
- Bounded MRU history deduplication and safe recovery from malformed JSON payloads.

Does not own
------------
- Core TOML files, DuckDB, Control Plane SQLite, or subprocess probing.
"""

from __future__ import annotations

import json
import os
import threading
from pathlib import Path

from pydantic import ValidationError

from pfetl_analytics_studio.core_integration.models import (
    MAX_HISTORY_ENTRIES,
    CoreExecutableHistoryEntry,
    CoreIntegrationPreferences,
    CoreSelection,
    ResolutionMode,
)
from pfetl_analytics_studio.state import StudioStateStore

PREFERENCE_KEY = "core_integration_preferences"


def _history_dedup_key(path: str, launch_kind_label: str) -> tuple[str, str]:
    """Build a platform-normalized deduplication key preserving display spelling separately."""
    normalized_path = os.path.normcase(os.path.normpath(path))
    return (normalized_path, launch_kind_label.strip().lower())


class CorePreferenceRepository:
    """Thread-safe repository persisting verified Core integration preferences."""

    def __init__(self, state_db_path: Path | None = None) -> None:
        """Initialize repository targeting Studio's default or overridden state SQLite."""
        self._state_db_path = state_db_path
        self._lock = threading.RLock()

    def load(self) -> CoreIntegrationPreferences:
        """Load and validate persisted preferences, failing safely on corrupt JSON."""
        with self._lock:
            try:
                with StudioStateStore(db_path=self._state_db_path) as store:
                    raw = store.get_preference(PREFERENCE_KEY)
            except OSError:
                return CoreIntegrationPreferences()

            if not raw:
                return CoreIntegrationPreferences()

            try:
                data: object = json.loads(raw)
                return CoreIntegrationPreferences.model_validate(data)
            except (json.JSONDecodeError, ValidationError, TypeError):
                return CoreIntegrationPreferences()

    def _save_locked(self, prefs: CoreIntegrationPreferences) -> None:
        """Persist validated preference model inside the caller's lock."""
        payload = prefs.model_dump_json()
        with StudioStateStore(db_path=self._state_db_path) as store:
            store.set_preference(PREFERENCE_KEY, payload)

    def set_mode(self, mode: ResolutionMode) -> CoreIntegrationPreferences:
        """Update the preferred resolution mode while preserving existing history."""
        with self._lock:
            current = self.load()
            updated = current.model_copy(update={"mode": mode})
            self._save_locked(updated)
            return updated

    def save_confirmed_selection(self, selection: CoreSelection) -> CoreIntegrationPreferences:
        """Persist a verified, user-confirmed Core selection and promote it in MRU history."""
        with self._lock:
            current = self.load()
            new_entry = CoreExecutableHistoryEntry(
                mode=selection.mode,
                source=selection.command.source,
                path=selection.command.executable_path,
                launch_kind_label=selection.command.launch_kind_label,
                version=(
                    selection.capability.version.format()
                    if selection.capability.version is not None
                    else ""
                ),
                can_run=selection.capability.can_run,
                can_open_exact_gui=selection.capability.can_open_exact_gui,
                last_selected_at=selection.confirmed_at,
            )
            new_key = _history_dedup_key(new_entry.path, new_entry.launch_kind_label)
            retained = [
                entry
                for entry in current.history
                if _history_dedup_key(entry.path, entry.launch_kind_label) != new_key
            ]
            updated_history = (new_entry, *retained)[:MAX_HISTORY_ENTRIES]
            updated = CoreIntegrationPreferences(
                mode=selection.mode,
                active_selection=selection,
                history=updated_history,
            )
            self._save_locked(updated)
            return updated

    def remove_history_entry(
        self,
        path: str,
        launch_kind_label: str,
    ) -> CoreIntegrationPreferences:
        """Remove a specific executable entry from the remembered MRU history."""
        with self._lock:
            current = self.load()
            target_key = _history_dedup_key(path, launch_kind_label)
            filtered = tuple(
                entry
                for entry in current.history
                if _history_dedup_key(entry.path, entry.launch_kind_label) != target_key
            )
            updated = current.model_copy(update={"history": filtered})
            self._save_locked(updated)
            return updated

    def clear_history(self) -> CoreIntegrationPreferences:
        """Clear all remembered MRU executable entries while keeping active selection."""
        with self._lock:
            current = self.load()
            updated = current.model_copy(update={"history": ()})
            self._save_locked(updated)
            return updated

    def reset(self) -> CoreIntegrationPreferences:
        """Delete stored Core integration preferences and return defaults."""
        with self._lock:
            try:
                with StudioStateStore(db_path=self._state_db_path) as store:
                    store.delete_preference(PREFERENCE_KEY)
            except OSError:
                pass
            return CoreIntegrationPreferences()
