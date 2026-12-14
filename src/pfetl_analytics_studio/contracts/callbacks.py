"""Shared framework-neutral callback type aliases.

Represents
----------
- Reused zero-argument synchronous and asynchronous callback signatures.

Must not be used for
--------------------
- Wrapping one-off domain-specific signatures that are already clear inline.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable

type AsyncVoidHandler = Callable[[], Awaitable[None]]
type SyncVoidHandler = Callable[[], None]

__all__ = [
    "AsyncVoidHandler",
    "SyncVoidHandler",
]
