"""Strict NiceGUI event payload narrowing helpers for presentation boundaries.

Owns
----
- Narrowing opaque framework event objects (`ValueChangeEventArguments`, click payloads,
  tab change events) into concrete Python primitives before passing to handlers.

Does not own
------------
- Application session mutation, analytics queries, or NiceGUI widget rendering.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol, TypeGuard, runtime_checkable


@runtime_checkable
class _ValueEvent(Protocol):
    """Structural protocol for NiceGUI events exposing ``.value``."""

    value: object


@runtime_checkable
class _ArgsEvent(Protocol):
    """Structural protocol for NiceGUI events exposing ``.args``."""

    args: object


def _is_object_mapping(value: object) -> TypeGuard[Mapping[object, object]]:
    """Narrow ``object`` to ``Mapping[object, object]`` without ``Unknown``."""
    return isinstance(value, Mapping)


def _is_object_list(value: object) -> TypeGuard[list[object]]:
    """Narrow ``object`` to ``list[object]`` without ``Unknown``."""
    return isinstance(value, list)


def extract_event_value(event: object) -> object:
    """Extract raw ``args`` or ``value`` attribute from a NiceGUI event object."""
    if _is_object_mapping(event):
        if "value" in event:
            return event["value"]
        if "args" in event:
            return event["args"]
        return event
    if isinstance(event, _ValueEvent):
        return event.value
    if isinstance(event, _ArgsEvent):
        return event.args
    return event


def extract_tab_id(event: object) -> str | None:
    """Narrow a tab-change event payload into a non-empty tab identifier string."""
    raw = extract_event_value(event)
    if isinstance(raw, str):
        text = raw.strip()
        return text or None
    if _is_object_mapping(raw):
        for key in ("name", "value", "tab", "id"):
            val = raw.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
    return None


def extract_select_value(event: object) -> str | None:
    """Narrow a select/dropdown event payload into a string option or ``None``."""
    raw = extract_event_value(event)
    if raw is None:
        return None
    if isinstance(raw, str):
        return raw.strip() or None
    if isinstance(raw, (int, float)):
        return str(raw)
    if _is_object_mapping(raw):
        for key in ("value", "id", "name", "label"):
            val = raw.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
    return None


def extract_text_value(event: object, default: str = "") -> str:
    """Narrow a text input change event into a string."""
    raw = extract_event_value(event)
    if raw is None:
        return default
    if isinstance(raw, str):
        return raw
    return str(raw)


def extract_row_payload(event: object) -> dict[str, object] | None:
    """Narrow a table row-click or Plotly point-click event into a string-keyed dict."""
    raw = extract_event_value(event)
    if _is_object_mapping(raw):
        nested = raw.get("row")
        if _is_object_mapping(nested):
            return {str(k): v for k, v in nested.items()}
        return {str(k): v for k, v in raw.items()}
    if _is_object_list(raw) and len(raw) >= 2 and _is_object_mapping(raw[1]):
        return {str(k): v for k, v in raw[1].items()}
    return None


__all__ = [
    "extract_event_value",
    "extract_row_payload",
    "extract_select_value",
    "extract_tab_id",
    "extract_text_value",
]
