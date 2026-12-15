"""Canonical framework-neutral figure contract and empty-visual semantics.

Owns
----
- `EmptyVisualReason`, `EmptyVisualState`, and `FigureSpec`.
- Validation of visual identity, empty-state consistency, and deterministic serialization.

Does not own
------------
- NiceGUI `ui.plotly` rendering or Plotly trace builders.
"""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from pfetl_analytics_studio.contracts import JsonObject, SurfaceId, VisualId
from pfetl_analytics_studio.visualization.contracts.interaction import InteractionSpec
from pfetl_analytics_studio.visualization.contracts.semantics import (
    AxisSemantics,
    SemanticColorRole,
    ValueSemantic,
    VisualFamily,
)
from pfetl_analytics_studio.visualization.contracts.tooltip import TooltipSpec


class EmptyVisualReason(StrEnum):
    """Explicit semantic causes for an empty visualization."""

    NO_OBSERVATIONS = "no_observations"
    ALL_VALUES_NULL = "all_values_null"
    FILTERED_TO_EMPTY = "filtered_to_empty"
    UNSUPPORTED_SOURCE = "unsupported_source"


class EmptyVisualState(BaseModel):
    """Structured empty-state metadata attached when a visual cannot render data."""

    model_config = ConfigDict(frozen=True)

    reason: EmptyVisualReason
    message: str
    hint: str | None = None

    @model_validator(mode="after")
    def _validate_message(self) -> EmptyVisualState:
        """Require a non-empty user-facing explanation."""
        if not self.message.strip():
            raise ValueError("EmptyVisualState 'message' must be non-empty.")
        return self


class FigureSpec(BaseModel):
    """Framework-neutral visualization contract shared across UI and headless reports."""

    model_config = ConfigDict(frozen=True)

    visual_id: VisualId
    family: VisualFamily
    title: str = ""
    subtitle: str = ""
    payload: JsonObject = Field(default_factory=dict)
    interaction: InteractionSpec = InteractionSpec()
    tooltip: TooltipSpec = TooltipSpec()
    value_semantics: tuple[ValueSemantic, ...] = ()
    x_axis: AxisSemantics | None = None
    y_axis: AxisSemantics | None = None
    color_roles: tuple[SemanticColorRole, ...] = ()
    source_surfaces: tuple[SurfaceId, ...] = ()
    empty_state: EmptyVisualState | None = None

    @model_validator(mode="after")
    def _validate_contract(self) -> FigureSpec:
        """Enforce non-empty visual identity and payload/empty-state consistency."""
        if not str(self.visual_id).strip():
            raise ValueError("FigureSpec 'visual_id' must be non-empty.")
        if self.empty_state is not None and len(self.payload) > 0:
            raise ValueError(
                "FigureSpec cannot carry both 'empty_state' and a non-empty 'payload'."
            )
        return self

    @property
    def is_empty(self) -> bool:
        """Return True when this figure represents an empty visual state."""
        return self.empty_state is not None or len(self.payload) == 0

    def to_serializable_dict(self) -> JsonObject:
        """Return a deterministic JSON-serializable representation for tests and exports."""
        return {
            "visual_id": str(self.visual_id),
            "family": self.family.value,
            "title": self.title,
            "subtitle": self.subtitle,
            "value_semantics": [s.value for s in self.value_semantics],
            "color_roles": [c.value for c in self.color_roles],
            "source_surfaces": [str(s) for s in self.source_surfaces],
            "is_empty": self.is_empty,
            "empty_reason": self.empty_state.reason.value if self.empty_state else None,
            "payload": self.payload,
        }


__all__ = [
    "EmptyVisualReason",
    "EmptyVisualState",
    "FigureSpec",
]
