"""Typed tooltip specification contracts for analytical visuals.

Owns
----
- `TooltipLayer` (`PRIMARY`, `CONTEXT`, `CHANGE`, `METHODOLOGY`).
- `TooltipFieldSpec` and `TooltipSpec` models describing hover intent, comparison fields,
  completeness indicators, and methodology notes.

Does not own
------------
- Plotly `hovertemplate` string compilation or `customdata` array packing.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, model_validator

from pfetl_analytics_studio.visualization.contracts.semantics import ValueSemantic


class TooltipLayer(StrEnum):
    """Analytical information layers supported inside structured hover tooltips."""

    PRIMARY = "primary"
    CONTEXT = "context"
    CHANGE = "change"
    METHODOLOGY = "methodology"


class TooltipFieldSpec(BaseModel):
    """Single field rendered inside an analytical hover tooltip."""

    model_config = ConfigDict(frozen=True)

    key: str
    label: str
    value_key: str
    semantic: ValueSemantic = ValueSemantic.CATEGORY
    layer: TooltipLayer = TooltipLayer.PRIMARY
    format_pattern: str = ""
    comparison_label: str | None = None
    null_label: str = "Unavailable"
    emphasized: bool = False
    is_comparison: bool = False

    @model_validator(mode="after")
    def _validate_keys(self) -> TooltipFieldSpec:
        """Require non-empty field key, label, and value accessor key."""
        if not self.key.strip():
            raise ValueError("TooltipFieldSpec 'key' must be non-empty.")
        if not self.label.strip():
            raise ValueError("TooltipFieldSpec 'label' must be non-empty.")
        if not self.value_key.strip():
            raise ValueError("TooltipFieldSpec 'value_key' must be non-empty.")
        return self


class TooltipSpec(BaseModel):
    """Declarative hover contract compiled later by rendering adapters."""

    model_config = ConfigDict(frozen=True)

    fields: tuple[TooltipFieldSpec, ...] = ()
    methodology_note: str | None = None
    completeness_indicator: str | None = None

    @model_validator(mode="after")
    def _validate_unique_keys(self) -> TooltipSpec:
        """Reject duplicate tooltip field keys."""
        seen: set[str] = set()
        for field in self.fields:
            if field.key in seen:
                raise ValueError(f"Duplicate tooltip field key: '{field.key}'.")
            seen.add(field.key)
        return self


__all__ = ["TooltipFieldSpec", "TooltipLayer", "TooltipSpec"]
