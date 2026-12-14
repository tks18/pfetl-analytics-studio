"""Archived execution log and JSONL trace reader.

Owns
----
- ``ArchivedLogReader``, ``LogReadResult``, and ``LogSource``.

Does not own
-------------
- SQLite connection management or forensic UI rendering.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.logs.reader import (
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
