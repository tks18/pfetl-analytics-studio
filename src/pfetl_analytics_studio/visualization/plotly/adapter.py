"""Typed Plotly figure container, contract compiler, and Kaleido static exporter.

Owns
----
- `PlotlyFigure` typed figure model and `StaticExportError`.
- `compile_figure_spec()`, `compile_interaction_metadata()`, and `export_figure_bytes()`.

Does not own
------------
- NiceGUI widgets (`presentation/`) or domain SQL queries (`analytics/`).
"""

from __future__ import annotations

import importlib
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from pfetl_analytics_studio.contracts import JsonObject, JsonValue, SurfaceId, VisualId
from pfetl_analytics_studio.contracts.narrowing import narrow_json_object
from pfetl_analytics_studio.visualization.contracts import (
    FigureSpec,
    InteractionSpec,
    VisualFamily,
)
from pfetl_analytics_studio.visualization.plotly.layout import (
    ChartInteractionMode,
    build_base_layout,
    plotly_config,
)
from pfetl_analytics_studio.visualization.plotly.traces import compile_hover_template


class StaticExportError(RuntimeError):
    """Raised when static PNG/SVG rendering via Kaleido fails or yields empty output."""


class PlotlyFigure(BaseModel):
    """Deterministic, JSON-safe Plotly figure model replacing raw ``dict[str, Any]``."""

    model_config = ConfigDict(frozen=True)

    visual_id: VisualId
    family: VisualFamily
    data: tuple[JsonObject, ...] = ()
    layout: JsonObject = Field(default_factory=dict)
    config: JsonObject = Field(default_factory=dict)
    interaction: InteractionSpec = InteractionSpec()
    source_surfaces: tuple[SurfaceId, ...] = ()

    @property
    def is_empty(self) -> bool:
        """Return True when the compiled figure contains no traces."""
        return len(self.data) == 0

    def to_plotly_dict(self) -> JsonObject:
        """Return deterministic ``{"data": [...], "layout": {...}}`` payload for UI/exporters."""
        return {
            "data": list(self.data),
            "layout": dict(self.layout),
        }

    def to_go_figure(self) -> object:
        """Materialize a ``plotly.graph_objects.Figure`` inside the quarantined boundary."""
        go_mod = importlib.import_module("plotly.graph_objects")
        fig_ctor: object = getattr(go_mod, "Figure", None)
        if not callable(fig_ctor):
            raise TypeError("plotly.graph_objects.Figure is not callable.")
        return fig_ctor(data=list(self.data), layout=dict(self.layout))


def compile_interaction_metadata(interaction: InteractionSpec) -> JsonObject:
    """Compile semantic ``InteractionSpec`` into deterministic JSON metadata."""
    return {
        "selection_mode": interaction.selection_mode.value,
        "click_action": interaction.click_action.value,
        "cross_filter": interaction.cross_filter,
        "drill_target": interaction.drill_target,
        "semantic_key": interaction.semantic_key,
        "route_target": interaction.route_target,
        "reset_behavior": interaction.reset_behavior.value,
    }


def _extract_traces(raw_data: JsonValue, hovertemplate: str | None) -> tuple[JsonObject, ...]:
    """Narrow figure ``data`` list into deterministic trace dictionaries."""
    if not isinstance(raw_data, list):
        return ()
    traces: list[JsonObject] = []
    for item in raw_data:
        if isinstance(item, dict):
            trace = dict(item)
            if hovertemplate and "hovertemplate" not in trace:
                trace["hovertemplate"] = hovertemplate
            traces.append(trace)
    return tuple(traces)


def compile_figure_spec(
    spec: FigureSpec,
    *,
    interaction_mode: ChartInteractionMode = "cockpit",
    height: int = 340,
) -> PlotlyFigure:
    """Compile a ``FigureSpec`` contract into a typed, deterministic ``PlotlyFigure``."""
    base_layout = build_base_layout(
        title=spec.title,
        height=height,
        x_axis=spec.x_axis,
        y_axis=spec.y_axis,
    )
    raw_layout = spec.payload.get("layout")
    if isinstance(raw_layout, dict):
        merged_layout = {**base_layout, **raw_layout}
    else:
        merged_layout = base_layout
    merged_layout["meta"] = {
        "visual_id": str(spec.visual_id),
        "family": spec.family.value,
        "interaction": compile_interaction_metadata(spec.interaction),
    }

    hovertemplate = compile_hover_template(spec.tooltip)
    traces = _extract_traces(spec.payload.get("data"), hovertemplate)

    return PlotlyFigure(
        visual_id=spec.visual_id,
        family=spec.family,
        data=traces,
        layout=narrow_json_object(merged_layout),
        config=plotly_config(interaction_mode),
        interaction=spec.interaction,
        source_surfaces=spec.source_surfaces,
    )


def export_figure_bytes(
    figure: PlotlyFigure | FigureSpec,
    *,
    image_format: Literal["png", "svg"] = "png",
    width: int = 1100,
    height: int = 560,
) -> bytes:
    """Export a ``PlotlyFigure`` or ``FigureSpec`` to PNG/SVG bytes via Kaleido."""
    compiled = compile_figure_spec(figure) if isinstance(figure, FigureSpec) else figure
    if compiled.is_empty:
        raise StaticExportError(
            f"Cannot export empty figure '{compiled.visual_id}' to {image_format.upper()}."
        )
    try:
        pio_mod = importlib.import_module("plotly.io")
        to_image_fn: object = getattr(pio_mod, "to_image", None)
        if not callable(to_image_fn):
            raise StaticExportError("plotly.io.to_image is not callable.")
        image_bytes = to_image_fn(
            compiled.to_plotly_dict(),
            format=image_format,
            width=width,
            height=height,
        )
    except StaticExportError:
        raise
    except Exception as exc:
        raise StaticExportError(
            f"Static {image_format.upper()} export failed for '{compiled.visual_id}': {exc}"
        ) from exc
    if not isinstance(image_bytes, (bytes, bytearray)) or len(image_bytes) == 0:
        raise StaticExportError(
            f"Kaleido returned empty {image_format.upper()} bytes for '{compiled.visual_id}'."
        )
    return bytes(image_bytes)


__all__ = [
    "PlotlyFigure",
    "StaticExportError",
    "compile_figure_spec",
    "compile_interaction_metadata",
    "export_figure_bytes",
]
