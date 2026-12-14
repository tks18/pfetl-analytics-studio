# Phase 13 - Plotly Adapter & Typed Figure Model

Status: **Implementation specification**
Batch: **2 - Platform foundations**
Depends on: **Phases 01-12**
Primary code ownership: **visualization/plotly**
Must preserve: **existing rendered analytical meaning and report export compatibility**

## 1. Objective

Create the typed Plotly adapter layer that translates framework-independent visualization contracts into concrete Plotly figures without leaking Plotly's dynamic dictionary typing throughout Studio.

This phase is the primary containment boundary for Plotly-specific complexity.

## 2. Current-state baseline

Current chart builders often return:

- `dict[str, Any]`,
- raw trace dictionaries,
- raw layout dictionaries.

Reports and pages both consume these loosely typed structures.

The problem is not Plotly itself. The problem is that Plotly's dynamic payload shape has become an application-level contract.

## 3. Target architecture

Use Phase 02 structure:

~~~text
visualization/plotly/
├── adapter.py
├── layout.py
├── formatting.py
├── traces.py          # optional if useful
└── __init__.py
~~~

## 4. Public boundary

The public contract to the rest of Studio must not be `dict[str, Any]`.

Choose one of these approaches after verifying Plotly typing support:

### Preferred A: go.Figure-backed typed wrapper

~~~python
@dataclass(frozen=True)
class PlotlyFigure:
    figure: go.Figure
~~~

### Acceptable B: validated typed payload wrapper

Use a dedicated typed payload model if `go.Figure` causes serialization/report issues.

The implementation must select one and document why.

## 5. Dynamic typing quarantine

Any unavoidable Plotly dynamic typing must remain inside:

- adapter,
- trace conversion,
- export conversion.

It must not escape into analytics, reports, or presentation public signatures.

## 6. Layout architecture

Move common layout logic out of domain chart builders.

Centralize:

- background,
- margins,
- font defaults,
- legend defaults,
- hover mode,
- grid defaults,
- axis defaults,
- responsive sizing,
- category-order helpers.

Domain builders may override intentionally.

## 7. Formatting architecture

Centralize Plotly-specific formatting:

- currency tick format,
- percentage tick format,
- ratio,
- months,
- compact numbers,
- dates.

Formatting must use semantic value types from Phase 12.

## 8. Semantic color mapping

Map semantic roles to concrete Plotly colors.

Example:

~~~text
POSITIVE -> design-system positive
NEGATIVE -> design-system negative
BENCHMARK -> benchmark token
TARGET -> target token
~~~

No domain builder should hard-code arbitrary hex colors unless explicitly justified.

## 9. Trace construction

If trace dictionaries remain necessary internally, create typed helper functions for common patterns:

- bar,
- line/scatter,
- area,
- waterfall,
- pie/donut,
- Sankey,
- sunburst,
- treemap,
- heatmap,
- indicator/gauge.

Do not create one abstraction that attempts to model every Plotly property.

## 10. Hover compilation

Compile TooltipSpec into Plotly hover templates/customdata centrally where possible.

Domain builders provide the semantic fields.

The adapter provides Plotly syntax.

## 11. Interaction compilation

Compile InteractionSpec into Plotly/NiceGUI-consumable metadata.

Plotly-specific click event metadata should not change the semantic interaction contract.

## 12. Export compatibility

Reports/exporters currently depend on Plotly-compatible figure dictionaries.

Provide a single conversion function:

~~~text
FigureSpec / PlotlyFigure
 -> serializable Plotly dict
~~~

Only exporters should need that conversion.

## 13. Kaleido compatibility

Preserve static rendering for:

- PNG,
- SVG,
- PDF report chart images,
- PPTX chart images.

Add representative export tests.

## 14. Migration of current helpers

Current helpers such as:

- `studio_plotly_layout`,
- `chart_config`,
- formatting functions,

must be classified into:

- visualization/plotly,
- presentation chart component,
- design system.

Do not leave duplicate styling logic.

## 15. Typing policy

Public Plotly adapter signatures contain no Any.

Internal third-party stubs may require Category A/B suppression.

Any suppression must be allowlisted with exact reason.

## 16. Testing matrix

### Figures

- trend,
- bar,
- waterfall,
- Sankey,
- sunburst,
- gauge,
- heatmap.

### Serialization

- to dict,
- from contract to go.Figure,
- JSON-safe export.

### Static export

- PNG render,
- SVG render,
- representative PDF/PPTX path.

### Formatting

- INR currency,
- percent,
- ratio,
- months,
- null labels.

## 17. Performance

Building a figure must not repeatedly deep-copy large datasets.

Avoid serialization/deserialization cycles inside normal page rendering.

## 18. Acceptance criteria

- [ ] public figure model is typed;
- [ ] raw dict is no longer public visualization contract;
- [ ] layout defaults centralized;
- [ ] Plotly formatting centralized;
- [ ] semantic color roles mapped centrally;
- [ ] tooltip compilation centralized where practical;
- [ ] interaction metadata preserved;
- [ ] exporters can serialize figures;
- [ ] Kaleido/static exports still work;
- [ ] dynamic typing quarantined;
- [ ] no category-C suppressions;
- [ ] representative charts render identically or intentionally equivalently;
- [ ] full quality gate passes.

## 19. Completion evidence

Provide:

- chosen Plotly typing strategy and rationale,
- before/after signature examples,
- representative serialized figure,
- static export smoke outputs,
- typing-debt delta.

## 20. Non-goals

Do not redesign individual domain charts yet.

This phase changes the rendering substrate, not the analytical story.
