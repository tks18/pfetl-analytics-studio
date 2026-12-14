"""Semantic dataset specification contract for approved analytical surfaces."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from pfetl_analytics_studio.semantic.filters import FilterField


class DatasetSpec(BaseModel):
    """Semantic metadata for an analytical dataset safe for Guided Explorer & services."""

    model_config = ConfigDict(frozen=True)

    id: str
    physical_table: str
    label: str
    domain: str
    grain: str
    date_field: str
    default_dimensions: tuple[str, ...] = ()
    allowed_dimensions: tuple[str, ...] = ()
    allowed_filters: tuple[FilterField, ...] = ()
    description: str = ""


__all__ = ["DatasetSpec"]
