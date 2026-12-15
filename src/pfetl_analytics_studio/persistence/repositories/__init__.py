"""Repository implementations for ``studio.sqlite`` metadata tables.

Owns
----
- ``ProfilesRepository``, ``PreferencesRepository``, ``SavedViewsRepository``,
  ``ReportDefinitionsRepository``, and ``ReportRunsRepository``.

Does not own
------------
- SQLite connection creation or schema migrations (owned by ``persistence.database``
  and ``persistence.migrations``).
"""

from __future__ import annotations

from pfetl_analytics_studio.persistence.repositories.preferences import PreferencesRepository
from pfetl_analytics_studio.persistence.repositories.profiles import ProfilesRepository
from pfetl_analytics_studio.persistence.repositories.report_definitions import (
    ReportDefinitionsRepository,
)
from pfetl_analytics_studio.persistence.repositories.report_runs import ReportRunsRepository
from pfetl_analytics_studio.persistence.repositories.saved_views import SavedViewsRepository

__all__ = [
    "PreferencesRepository",
    "ProfilesRepository",
    "ReportDefinitionsRepository",
    "ReportRunsRepository",
    "SavedViewsRepository",
]
