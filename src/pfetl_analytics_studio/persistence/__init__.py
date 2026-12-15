"""Studio-owned SQLite persistence package for ``studio.sqlite``.

Owns
----
- Centralized SQLite connection/transaction lifecycle (``StudioDatabase``).
- Schema versioning and ordered migrations (``CURRENT_SCHEMA_VERSION``, ``apply_migrations``).
- Typed persistence models, exceptions, and five domain repositories
  (profiles, preferences, saved views, report definitions, report runs).
- Thin delegating ``StudioStateStore`` facade for incremental caller migration.

Does not own
------------
- Core DuckDB/Control Plane databases, NiceGUI widgets, or financial formulas.
"""

from __future__ import annotations

from pfetl_analytics_studio.persistence.database import StudioDatabase, get_studio_state_path
from pfetl_analytics_studio.persistence.errors import (
    MalformedPersistedPayloadError,
    PersistenceError,
    PersistenceIntegrityError,
    PersistenceUnavailableError,
    SchemaMigrationError,
)
from pfetl_analytics_studio.persistence.facade import StudioStateStore
from pfetl_analytics_studio.persistence.migrations import CURRENT_SCHEMA_VERSION, apply_migrations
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

__all__ = [
    "CURRENT_SCHEMA_VERSION",
    "MalformedPersistedPayloadError",
    "PersistenceError",
    "PersistenceIntegrityError",
    "PersistenceUnavailableError",
    "PreferencesRepository",
    "ProfilesRepository",
    "RecentProfileRecord",
    "ReportDefinitionsRepository",
    "ReportRunRecord",
    "ReportRunsRepository",
    "SavedReportRecord",
    "SavedViewDefinition",
    "SavedViewKind",
    "SavedViewsRepository",
    "SchemaMigrationError",
    "SqlDatasource",
    "StudioDatabase",
    "StudioStateStore",
    "apply_migrations",
    "get_studio_state_path",
]
