"""Typed exceptions for Studio-owned SQLite persistence."""

from __future__ import annotations


class PersistenceError(Exception):
    """Base exception for Studio SQLite persistence failures."""


class PersistenceUnavailableError(PersistenceError):
    """Raised when ``studio.sqlite`` cannot be opened, locked, or queried."""


class SchemaMigrationError(PersistenceError):
    """Raised when a ``studio.sqlite`` schema initialization or migration fails."""


class MalformedPersistedPayloadError(PersistenceError):
    """Raised when a persisted JSON or row payload fails structural validation."""


class PersistenceIntegrityError(PersistenceError):
    """Raised when a SQLite uniqueness or integrity constraint is violated."""


__all__ = [
    "MalformedPersistedPayloadError",
    "PersistenceError",
    "PersistenceIntegrityError",
    "PersistenceUnavailableError",
    "SchemaMigrationError",
]
