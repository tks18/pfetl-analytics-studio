"""Strict NiceGUI and Plotly event payload narrowing helpers for presentation boundaries.

Owns
----
- Narrowing opaque framework event objects (`ValueChangeEventArguments`, click payloads,
  tab change events) into concrete Python primitives before passing to handlers.
- `VisualSelection` and `normalize_plotly_click_event()` normalizing raw Plotly click events.

Does not own
------------
- Application session mutation, analytics queries, or NiceGUI widget rendering.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol, TypeGuard, runtime_checkable

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.contracts import TabularScalar, VisualId
from pfetl_analytics_studio.contracts.narrowing import is_tabular_scalar


class VisualSelection(BaseModel):
    """Normalized visual point/category selection extracted from a Plotly click event."""

    model_config = ConfigDict(frozen=True)

    visual_id: VisualId
    point_index: int | None = None
    category: str | None = None
    series: str | None = None
    semantic_key: str | None = None
    semantic_value: TabularScalar | None = None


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


def _scalar_or_none(val: object) -> TabularScalar | None:
    return val if is_tabular_scalar(val) else None


def _str_or_none(val: object) -> str | None:
    if isinstance(val, str):
        text = val.strip()
        return text or None
    return None


def normalize_plotly_click_event(
    visual_id: VisualId,
    event: object,
    *,
    semantic_key: str | None = None,
) -> VisualSelection | None:
    """Normalize a raw NiceGUI/Plotly click payload into a typed ``VisualSelection``."""
    raw = extract_event_value(event)
    if not _is_object_mapping(raw):
        return None
    points = raw.get("points")
    point_map: Mapping[object, object] | None = None
    if _is_object_list(points) and points and _is_object_mapping(points[0]):
        point_map = points[0]
    elif "x" in raw or "label" in raw or "pointIndex" in raw or "customdata" in raw:
        point_map = raw
    if point_map is None:
        return None

    raw_idx = point_map.get("pointIndex")
    if raw_idx is None:
        raw_idx = point_map.get("pointNumber")
    point_index = raw_idx if isinstance(raw_idx, int) and not isinstance(raw_idx, bool) else None

    category = (
        _str_or_none(point_map.get("label"))
        or _str_or_none(point_map.get("x"))
        or _str_or_none(point_map.get("category"))
    )
    series = _str_or_none(point_map.get("curveName"))
    if series is None:
        data_obj = point_map.get("data")
        if _is_object_mapping(data_obj):
            series = _str_or_none(data_obj.get("name"))

    sem_val: TabularScalar | None = None
    customdata = point_map.get("customdata")
    if _is_object_mapping(customdata):
        if semantic_key and semantic_key in customdata:
            sem_val = _scalar_or_none(customdata.get(semantic_key))
        elif "key" in customdata:
            sem_val = _scalar_or_none(customdata.get("key"))
    elif is_tabular_scalar(customdata) and customdata is not None:
        sem_val = customdata
    if sem_val is None and category is not None:
        sem_val = category

    if point_index is None and category is None and series is None and sem_val is None:
        return None

    return VisualSelection(
        visual_id=visual_id,
        point_index=point_index,
        category=category,
        series=series,
        semantic_key=semantic_key,
        semantic_value=sem_val,
    )


__all__ = [
    "VisualSelection",
    "extract_event_value",
    "extract_row_payload",
    "extract_select_value",
    "extract_tab_id",
    "extract_text_value",
    "normalize_plotly_click_event",
]
