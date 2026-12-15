"""Typed application commands for profile, run, period, and recent-profile workflows.

Notes
-----
Interacts with ``StudioStateStore`` through a lightweight persistence facade so UI
shell modules remain decoupled from SQLite store internals ahead of future
persistence repository decomposition.
"""

from __future__ import annotations

from pathlib import Path

from pfetl_analytics_studio.application.profile import (
    PFETLProfile,
    ProfileLoadError,
    ProfileLoadErrorCode,
    ProfileLoadResult,
)
from pfetl_analytics_studio.application.session import AppSessionManager
from pfetl_analytics_studio.persistence import (
    PersistenceError,
    RecentProfileRecord,
    StudioStateStore,
)


def strip_quotes(raw_path: str) -> str:
    """Trim whitespace and optional surrounding quotes from pasted file paths."""
    cleaned = raw_path.strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in ('"', "'"):
        cleaned = cleaned[1:-1].strip()
    return cleaned


def open_and_persist_profile(
    session: AppSessionManager,
    settings_path: str,
    rules_path: str,
    label: str | None = None,
    *,
    state_db_path: Path | None = None,
    hydrate: bool = True,
    is_pinned: bool = False,
) -> ProfileLoadResult:
    """Validate Settings/FinancialRules TOMLs, persist valid pairs, and update session context.

    Parameters
    ----------
    session : AppSessionManager
        Active session controller managing context and query cache invalidation.
    settings_path : str
        Filesystem path to PFETL Settings TOML.
    rules_path : str
        Filesystem path to PFETL FinancialRules TOML.
    label : str | None, optional
        Optional display label for the profile.
    state_db_path : Path | None, optional
        Optional override path for ``StudioStateStore`` (isolated tests).
    hydrate : bool, optional
        Whether to immediately inspect databases on load, by default True.
    is_pinned : bool, optional
        Whether to pin the opened profile in the Saved Profiles library, by default False.

    Returns
    -------
    ProfileLoadResult
        Loaded ``PFETLProfile`` or typed ``ProfileLoadError`` without mutating recents on failure.
    """
    clean_settings = strip_quotes(settings_path)
    clean_rules = strip_quotes(rules_path)
    if not clean_settings:
        return ProfileLoadResult(
            error=ProfileLoadError(
                code=ProfileLoadErrorCode.FILE_NOT_FOUND,
                message="Settings TOML path is required.",
            )
        )
    if not clean_rules:
        return ProfileLoadResult(
            error=ProfileLoadError(
                code=ProfileLoadErrorCode.FILE_NOT_FOUND,
                message="FinancialRules TOML path is required.",
            )
        )

    clean_label = label.strip() if label and label.strip() else None
    result = PFETLProfile.load(clean_settings, clean_rules, label=clean_label)
    if not result.is_ok or result.profile is None:
        return result

    try:
        with StudioStateStore(db_path=state_db_path) as store:
            if is_pinned:
                store.save_profile(result.profile, label=clean_label, is_pinned=True)
            else:
                store.record_profile_opened(result.profile)
    except (OSError, PersistenceError):
        pass

    session.switch_profile(result.profile, hydrate=hydrate)
    return result


def load_recent_profiles(
    *,
    state_db_path: Path | None = None,
    limit: int = 25,
) -> list[RecentProfileRecord]:
    """Load saved/recent profile history from ``StudioStateStore`` safely."""
    try:
        with StudioStateStore(db_path=state_db_path) as store:
            return store.get_recent_profiles(limit=limit)
    except (OSError, PersistenceError):
        return []


def toggle_profile_pin(
    profile_id: str,
    *,
    pinned: bool,
    state_db_path: Path | None = None,
) -> None:
    """Update pinned status for a saved/recent profile in ``StudioStateStore``."""
    with StudioStateStore(db_path=state_db_path) as store:
        store.set_profile_pinned(profile_id, pinned)


def rename_recent_profile(
    profile_id: str,
    label: str,
    *,
    state_db_path: Path | None = None,
) -> None:
    """Rename a saved/recent profile in ``StudioStateStore``."""
    with StudioStateStore(db_path=state_db_path) as store:
        store.rename_profile(profile_id, label)


def delete_recent_profile(
    profile_id: str,
    *,
    state_db_path: Path | None = None,
) -> None:
    """Remove a saved/recent profile record from ``StudioStateStore``."""
    with StudioStateStore(db_path=state_db_path) as store:
        store.remove_recent_profile(profile_id)


__all__ = [
    "delete_recent_profile",
    "load_recent_profiles",
    "open_and_persist_profile",
    "rename_recent_profile",
    "strip_quotes",
    "toggle_profile_pin",
]
