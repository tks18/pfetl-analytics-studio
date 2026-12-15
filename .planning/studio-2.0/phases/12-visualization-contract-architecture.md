# Phase 12 - Visualization Contract Architecture

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **2 - Platform foundations**
Depends on: **Phase 11**
Primary code ownership: **visualization contracts**
Must preserve: **existing visual analytical meaning**

## 1. Objective

Create the typed framework-independent visualization contract layer that separates analytical meaning from Plotly implementation and NiceGUI rendering.

This phase defines the vocabulary used by all later visual builders.

## 2. Current-state baseline

Studio already has strong visual breadth:

- around 160 chart builders,
- Sankey,
- sunburst,
- waterfall,
- gauges,
- fan bands,
- quadrants,
- bars,
- lines,
- heatmaps,
- treemaps.

Current weaknesses:

- many builders return `dict[str, Any]`,
- some inputs are `Any` or `Sequence[Any]`,
- UI and figure construction are partly mixed,
- reports import chart builders from `ui`,
- interaction/tooltip metadata is implicit.

## 3. Contract-layer goals

The visualization contract must describe:

- figure identity,
- visual family,
- semantic roles,
- tooltip metadata,
- interaction behaviour,
- source/provenance metadata,
- empty-state semantics.

It must not depend on NiceGUI.

## 4. Core figure contract

Define a stable typed model such as:

~~~python
@dataclass(frozen=True)
class FigureSpec:
    id: VisualId
    family: VisualFamily
    figure: PlotlyFigurePayload
    interaction: InteractionSpec
    tooltip: TooltipSpec
    source_tables: tuple[SurfaceId, ...]
    empty_reason: str | None = None
~~~

The exact model is finalized here, but raw `dict[str, Any]` must not remain the public contract.

## 5. VisualFamily

Define a closed enum for families:

- TREND,
- COMPARISON,
- COMPOSITION,
- HIERARCHY,
- FLOW,
- ATTRIBUTION,
- DISTRIBUTION,
- RELATIONSHIP,
- RISK_REWARD,
- UNCERTAINTY,
- TEMPORAL_DENSITY,
- TARGET_PROGRESS,
- RECONCILIATION,
- LIFECYCLE,
- PROVENANCE.

This is semantic classification, not a Plotly trace type.

## 6. InteractionSpec

Define typed interaction metadata:

- selection mode,
- click action,
- cross-filter capability,
- drill capability,
- reset behaviour.

Examples of click action:

- NONE,
- FILTER,
- DRILL,
- NAVIGATE.

## 7. TooltipSpec

Represent:

- fields,
- labels,
- formats,
- comparison fields,
- optional methodology note,
- completeness indicator.

The contract should describe tooltip intent even if Plotly later compiles it to a hovertemplate.

## 8. Semantic color roles

Define semantic roles independently of concrete colors:

- positive,
- negative,
- neutral,
- benchmark,
- target,
- actual,
- forecast,
- warning,
- incomplete,
- primary series,
- comparison series.

Concrete color values belong to design system/Plotly adapter.

## 9. Axis/value semantics

Where useful define roles for:

- currency,
- percent,
- ratio,
- count,
- months,
- date,
- category.

This helps formatting adapters stay consistent.

## 10. Empty visual contract

A builder may return an explicit empty result rather than `None` where downstream needs reason metadata.

If `None` remains for simple cases, standardize the rule.

Preferred direction:

~~~text
valid figure -> FigureSpec
no valid data -> EmptyFigureSpec / typed empty state
~~~

The exact choice must avoid proliferating null checks.

## 11. Visual ID policy

Every visual must have a stable machine-readable ID.

Examples:

- `overview_net_worth_attribution`,
- `investment_alpha_trend`,
- `tax_reconciliation_bridge`.

IDs become useful for:

- testing,
- visual regression,
- telemetry,
- report reuse,
- interaction mapping.

## 12. Source metadata

Figure contract should carry source tables/datasets where useful for methodology/provenance display.

Do not duplicate full Core provenance inside every figure.

## 13. Report reuse

Reports consume the same visualization contract.

Reports must not need NiceGUI imports.

## 14. Framework boundary

This phase defines contracts only.

Plotly-specific implementation belongs to Phase 13.

NiceGUI chart panel belongs to Phase 15.

## 15. Migration plan

1. define contracts,
2. write adapters from a small set of existing builders into the new contract,
3. choose representative charts from multiple families,
4. prove reports and UI can both consume the contract,
5. migrate remaining builders incrementally in Phases 13-14 and domain phases.

## 16. Representative migration set

At minimum cover:

- line/trend,
- waterfall/attribution,
- Sankey/flow,
- sunburst/hierarchy,
- gauge/target,
- quadrant/risk.

This proves the contract is not tailored to one trace family.

## 17. Typing target

Visualization contracts:

- zero Any,
- zero type-ignore,
- zero pyright-ignore.

Third-party Plotly dynamic typing is quarantined later in the adapter.

## 18. Testing

- VisualFamily enum coverage,
- InteractionSpec validation,
- TooltipSpec validation,
- semantic color-role validation,
- stable visual IDs,
- representative chart contract construction,
- report/UI consumer smoke without NiceGUI in contract package.

## 19. Architecture rules

- visualization/contracts imports no NiceGUI,
- imports no DB readers,
- imports no persistence,
- may import shared IDs/types.

## 20. Acceptance criteria

- [x] typed FigureSpec or equivalent exists;
- [x] VisualFamily exists;
- [x] InteractionSpec exists;
- [x] TooltipSpec exists;
- [x] semantic color roles defined;
- [x] value/axis formatting semantics defined;
- [x] visual ID policy defined;
- [x] source metadata policy defined;
- [x] representative existing charts adapted;
- [x] reports can consume contract without UI imports;
- [x] no Any in contract package;
- [x] architecture tests pass.

## 21. Completion evidence

Provide:

- contract model diagram,
- representative chart examples across six families,
- report/UI dual-consumption proof,
- type-check output,
- architecture-audit output.

## 22. Non-goals

Do not redesign chart appearance yet.

This phase defines what a visual is before deciding exactly how Plotly renders it.

## 23. Figure contract field specification

The final figure contract must define at least:

| Field | Purpose |
|---|---|
| `visual_id` | Stable machine-readable identity |
| `family` | Analytical visualization family |
| `title` or presentation-neutral label | Optional semantic title metadata |
| `payload` | Typed rendering payload owned by adapter |
| `interaction` | Click/selection/drill contract |
| `tooltip` | Hover analytical contract |
| `value_semantics` | Currency/percent/count/etc. |
| `source_surfaces` | Upstream provenance hints |
| `empty_state` | Explicit no-data semantics where applicable |

Presentation-only card styling must not leak into this model.

## 24. Visual identity lifecycle

Visual IDs must remain stable across:

- page migration,
- report reuse,
- visual-regression snapshots.

If a visual is superseded, its old ID is retired and mapped in the phase information-preservation table.

Do not reuse an old ID for a semantically different chart.

## 25. Tooltip field model

A tooltip field should model:

- key,
- display label,
- value accessor/key,
- value semantic,
- format,
- null label,
- optional emphasis.

The Plotly adapter later compiles this into `customdata` and `hovertemplate`.

## 26. Interaction model precision

The visualization contract must not itself perform filtering or navigation.

It declares intent.

Presentation/application layers execute the action.

Example:

~~~text
interaction:
  click_action = DRILL
  drill_target = "investment_lot_detail"
  semantic_key = "lot_id"
~~~

## 27. Empty-state model

Distinguish:

- no observations,
- all values null,
- filtered to empty,
- unsupported/incompatible source.

A visual contract may carry a typed empty reason so the chart panel can render the correct state.

## 28. Source/provenance metadata

The visual should identify source datasets/surfaces used for methodology disclosure.

Do not embed full row-level provenance into the visual contract.

## 29. Report contract compatibility

The same `FigureSpec` must be consumable by:

- NiceGUI chart component,
- PDF exporter,
- PPTX exporter,
- static PNG/SVG export.

This is a hard acceptance condition, not an aspiration.

## 30. Domain visual builder pattern

Later domain code should look conceptually like:

~~~text
InvestmentPerformanceSnapshot
        ↓
build_investment_alpha_trend()
        ↓
FigureSpec
~~~

not:

~~~text
page
  ↓
manual Plotly dict
~~~

## 31. Validation policy

Contract validation should catch:

- missing visual ID,
- unsupported family,
- invalid interaction configuration,
- duplicate tooltip keys,
- incompatible empty-state combinations.

Do not over-validate Plotly internals here.

## 32. Serialization policy

The contract must support deterministic serialization sufficient for:

- testing,
- report export,
- visual regression metadata.

Avoid serializing framework callbacks inside the contract.

## 33. Versioning

A formal public version number is not required initially, but the contract should be designed so later additive fields can be introduced without breaking all consumers.

## 34. Acceptance proof

At least one existing chart from each of these families must complete the end-to-end path:

- trend,
- hierarchy,
- flow,
- attribution,
- target,
- risk/reward.

For each, demonstrate:

analytics DTO -> FigureSpec -> Plotly adapter -> page/report consumer.
