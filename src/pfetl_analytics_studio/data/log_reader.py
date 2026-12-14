"""Deprecated compatibility re-export for ``pfetl_analytics_studio.data.logs``.

Import ``ArchivedLogReader``, ``LogReadResult``, and ``LogSource`` from
``pfetl_analytics_studio.data.logs`` in all new and migrated modules.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.logs import (
    MAX_DIAGNOSTIC_ERRORS,
    ArchivedLogReader,
    LogReadResult,
    LogSource,
)

__all__ = [
    "MAX_DIAGNOSTIC_ERRORS",
    "ArchivedLogReader",
    "LogReadResult",
    "LogSource",
]
