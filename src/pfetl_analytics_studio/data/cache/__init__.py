"""In-memory profile/run-aware query cache.

Owns
----
- ``CacheKey``, ``CacheKeyContributor``, ``CacheStats``, ``QueryCache``, and ``build_cache_key``.

Does not own
-------------
- Persistent SQLite state or database connection management.
"""

from __future__ import annotations

from pfetl_analytics_studio.data.cache.query_cache import (
    CacheKey,
    CacheKeyContributor,
    CacheStats,
    QueryCache,
    build_cache_key,
)

__all__ = [
    "CacheKey",
    "CacheKeyContributor",
    "CacheStats",
    "QueryCache",
    "build_cache_key",
]
