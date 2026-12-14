"""Shared runtime type-narrowing helpers for external and dynamic boundaries.

Represents
----------
- Deterministic narrowing helpers converting ``object`` payloads into
  ``JsonValue``, ``JsonObject``, ``TabularScalar``, and ``TabularRow`` without
  unsafe ``cast()`` calls or repeated ``isinstance`` ladders.
"""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import TypeGuard

from pfetl_analytics_studio.contracts.json import JsonObject, JsonScalar, JsonValue
from pfetl_analytics_studio.contracts.tabular import MutableTabularRow, TabularScalar


def is_json_scalar(value: object) -> TypeGuard[JsonScalar]:
    """Return True if ``value`` is a JSON scalar (``str | int | float | bool | None``)."""
    return value is None or isinstance(value, (str, int, float, bool))


def is_tabular_scalar(value: object) -> TypeGuard[TabularScalar]:
    """Return True if ``value`` is a supported DuckDB/SQLite tabular scalar."""
    return value is None or isinstance(value, (str, int, float, bool, date, datetime, Decimal))


def _is_object_list(value: object) -> TypeGuard[list[object]]:
    """Narrow ``object`` to ``list[object]`` without ``Unknown`` or ``cast``."""
    return isinstance(value, list)


def _is_object_dict(value: object) -> TypeGuard[dict[object, object]]:
    """Narrow ``object`` to ``dict[object, object]`` without ``Unknown`` or ``cast``."""
    return isinstance(value, dict)


def narrow_json_value(value: object) -> JsonValue:
    """Validate and narrow an unknown ``object`` into a ``JsonValue``.

    Parameters
    ----------
    value : object
        Untyped payload parsed from JSON or external boundaries.

    Returns
    -------
    JsonValue
        Validated recursive JSON value.

    Raises
    ------
    TypeError
        If ``value`` or any nested element is not JSON-serializable.
    """
    if is_json_scalar(value):
        return value
    if _is_object_list(value):
        return [narrow_json_value(item) for item in value]
    if _is_object_dict(value):
        result: JsonObject = {}
        for k, v in value.items():
            if not isinstance(k, str):
                raise TypeError(f"JSON object keys must be str, got {type(k).__name__}.")
            result[k] = narrow_json_value(v)
        return result
    raise TypeError(f"Value of type {type(value).__name__} is not a valid JsonValue.")


def narrow_json_object(value: object) -> JsonObject:
    """Validate and narrow an unknown ``object`` into a ``JsonObject``.

    Parameters
    ----------
    value : object
        Untyped mapping parsed from JSON or external boundaries.

    Returns
    -------
    JsonObject
        Validated string-keyed JSON object.

    Raises
    ------
    TypeError
        If ``value`` is not a ``dict`` or contains non-JSON keys/values.
    """
    if not _is_object_dict(value):
        raise TypeError(f"Expected dict for JsonObject, got {type(value).__name__}.")
    narrowed = narrow_json_value(value)
    if not isinstance(narrowed, dict):
        raise TypeError("Expected JSON object.")
    return narrowed


def narrow_tabular_row(value: object) -> MutableTabularRow:
    """Validate and narrow an unknown mapping into a ``MutableTabularRow``.

    Parameters
    ----------
    value : object
        Raw database driver row mapping.

    Returns
    -------
    MutableTabularRow
        String-keyed row containing only ``TabularScalar`` values.

    Raises
    ------
    TypeError
        If ``value`` is not a ``dict`` or contains unsupported cell types.
    """
    if not _is_object_dict(value):
        raise TypeError(f"Expected dict for TabularRow, got {type(value).__name__}.")
    row: MutableTabularRow = {}
    for k, v in value.items():
        if not isinstance(k, str):
            raise TypeError(f"TabularRow keys must be str, got {type(k).__name__}.")
        if not is_tabular_scalar(v):
            raise TypeError(f"Unsupported TabularScalar for column '{k}': {type(v).__name__}.")
        row[k] = v
    return row


__all__ = [
    "is_json_scalar",
    "is_tabular_scalar",
    "narrow_json_object",
    "narrow_json_value",
    "narrow_tabular_row",
]
