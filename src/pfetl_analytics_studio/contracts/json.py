"""Recursive JSON type contracts for PFETL Analytics Studio.

Represents
----------
- Strict JSON-serializable scalars, arrays, and objects (``JsonScalar``,
  ``JsonValue``, ``JsonObject``).

May be used for
---------------
- Parsed forensic payloads, canonical snapshot payloads, external JSON metadata,
  and persisted JSON blobs after validation.

Must not be used for
--------------------
- Arbitrary Python objects or as a general escape hatch for unmodeled domain DTOs.
"""

from __future__ import annotations

type JsonScalar = str | int | float | bool | None
type JsonValue = JsonScalar | list[JsonValue] | dict[str, JsonValue]
type JsonObject = dict[str, JsonValue]

__all__ = [
    "JsonObject",
    "JsonScalar",
    "JsonValue",
]
