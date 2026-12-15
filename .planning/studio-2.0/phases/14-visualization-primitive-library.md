# Phase 14 - Visualization Primitive Library

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **2 - Platform foundations**
Depends on: **Phase 13**
Primary code ownership: **visualization/primitives**
Must preserve: **semantic visual behaviour while enabling reuse**

## 1. Objective

Create a typed library of reusable visualization primitives aligned to analytical question families.

The primitive layer must make future domain builders concise, consistent and testable without forcing every chart into one generic function.

## 2. Philosophy

A primitive is reusable when the analytical grammar is reusable.

Examples:

- waterfall attribution,
- Sankey flow,
- hierarchy sunburst,
- fan band,
- quadrant scatter,
- bullet/gauge.

A primitive is not simply "a Plotly bar wrapper" if domain semantics differ materially.

## 3. Required primitive families

Phase 14 implements the primitive families with confirmed consumers in the existing product and Phases 19-38:

- trend,
- comparison,
- composition,
- hierarchy,
- flow,
- attribution,
- risk/reward,
- temporal density,
- target/progress,
- reconciliation.

The library also establishes the extension rules used later for:

- distribution,
- uncertainty,
- lifecycle/maturity,
- provenance/lineage.

Those later families are implemented by the first phase with a real analytical consumer rather than speculatively in Phase 14.

Examples:

- histogram/maturity primitives may be added by the Lots/Household phase that first consumes them,
- fan/range uncertainty primitives belong naturally to FIRE simulation when Phase 44 requires them,
- box/violin/slope/dot primitives remain unimplemented until a phase specifies a defensible analytical use.

This rule is mandatory under YAGNI. The visualization vocabulary is not an implementation quota.

## 4. Trend primitives

Support:

- line,
- area,
- stacked area,
- small multiples where appropriate.

Contract should support:

- date/category x,
- one or more series,
- benchmark/target overlays,
- reference bands.

## 5. Comparison primitives

Implement confirmed comparison patterns:

- grouped bar,
- lollipop where a ranked point-and-baseline comparison benefits from reduced ink.

Dot plots and slope comparisons are extension patterns, not mandatory Phase-14 deliverables. Add them only when a later phase defines a specific analytical question, encoding and consumer.

Use each pattern only when its semantics justify it.

## 6. Composition primitives

Support:

- stacked bars/areas,
- donut for small category sets,
- 100% stacked views.

## 7. Hierarchy primitives

Support:

- sunburst,
- treemap.

Icicle may be added only if a planned domain visual requires it.

## 8. Flow primitives

Support Sankey/alluvial-style flows with:

- typed nodes,
- typed links,
- value formatting,
- semantic colors,
- hover detail.

## 9. Attribution primitives

Support:

- waterfall,
- bridge.

Ensure opening/closing totals and relative steps are explicit.

## 10. Distribution primitive extension

Do not prebuild generic histogram, box-plot or violin abstractions in Phase 14 solely because they are part of the approved vocabulary.

The first consuming phase must define:

- observation grain,
- weighting semantics,
- null/outlier handling,
- analytical question,
- required interaction.

That phase then adds the smallest reusable distribution primitive needed. Phase 36, for example, may introduce a histogram for days-to-LTCG because it has a concrete observation population.

## 11. Risk/reward primitives

Support:

- quadrant scatter,
- bubble scatter,
- reference lines,
- label/rank metadata.

## 12. Uncertainty primitive extension

Uncertainty primitives are deferred until a phase has authoritative bounds or percentile series.

The first consumer, expected to be FIRE simulation, may add:

- fan bands,
- range bands,
- percentile envelopes.

The primitive must consume supplied bounds/percentiles. It must never manufacture uncertainty from a single central estimate.

## 13. Temporal density primitives

Support:

- heatmap,
- calendar heatmap when date-grain data exists.

## 14. Target/progress primitives

Support:

- bullet,
- gauge,
- progress bands.

Gauge should not be default for every percentage.

## 15. Reconciliation primitives

Support:

- bridge,
- difference waterfall,
- matched/unmatched comparison.

## 16. Typed primitive models

Examples:

- SankeyNode,
- SankeyLink,
- WaterfallStep,
- QuadrantPoint,
- distribution/lifecycle/uncertainty DTOs only when their first consuming phase introduces them.

No primitive public API uses Any.

## 17. Primitive vs domain builder

Example:

~~~text
primitive:
build_quadrant_scatter(points, axes, labels)

domain:
build_investment_risk_return_quadrant(snapshot)
~~~

Domain builder converts analytical DTO -> primitive input.

## 18. Existing chart migration

Migrate existing generic functions from:

- `charts_diagrams.py`,
- `charts.py`,
- domain modules where truly generic.

Do not force domain-specific functions into primitives.

## 19. Visual consistency

All primitives consume:

- semantic colors,
- typed tooltip contracts,
- typed interaction contracts,
- common layout adapter.

## 20. Accessibility

Primitives must not rely on color alone where practical.

Use:

- labels,
- patterns/markers when helpful,
- reference lines,
- hover text.

## 21. Testing

Per primitive family test:

- empty input,
- single point/category,
- multiple series,
- null values,
- deterministic trace order,
- semantic colors,
- hover payload,
- interaction metadata.

## 22. Visual regression seeds

Create representative stable test figures from primitives.

These become the initial visual-regression seed set for Phase 16/17.

## 23. Acceptance criteria

- [x] primitive package exists;
- [x] all confirmed-consumer analytical families represented;
- [x] existing generic diagram builders migrated;
- [x] typed primitive DTOs exist;
- [x] no Any in primitive public APIs;
- [x] common layout/formatting reused;
- [x] empty/null behaviour standardized;
- [x] representative visual-regression seeds exist;
- [x] domain-specific visuals remain outside primitives;
- [x] full quality gate passes.

## 24. Completion evidence

Provide:

- primitive catalog,
- mapping from old generic builders,
- sample figure per implemented family,
- deferred-family/first-consumer matrix,
- test summary,
- type-check output.

## 25. Non-goals

Do not manufacture exotic visuals merely to increase chart variety.

Primitives exist to support later analytical questions, not to create a gallery.

## 26. Primitive contract pattern

Every primitive should have:

- typed input model/protocol,
- deterministic ordering rule,
- explicit null handling,
- semantic color-role input,
- tooltip contract input,
- interaction contract input where relevant,
- typed figure result.

Primitives must not inspect arbitrary domain DTO fields by string name.

## 27. Primitive naming

Prefer names that describe analytical grammar:

- `build_attribution_waterfall`,
- `build_flow_sankey`,
- `build_hierarchy_sunburst`,
- `build_risk_quadrant`,
- `build_uncertainty_fan_band`.

Avoid domain-specific names in the primitive package.

## 28. Trend primitive detail

Trend primitives must support:

- one primary series,
- optional comparison/benchmark series,
- optional target line,
- gaps,
- date/category axes,
- value semantics.

They must not guess whether a missing point means zero.

## 29. Comparison primitive detail

Grouped comparisons should support:

- current vs comparison,
- actual vs target,
- portfolio vs benchmark.

The primitive owns visual encoding, not the financial definition of the comparison.

## 30. Hierarchy primitive detail

Hierarchy inputs must explicitly provide:

- node ID,
- parent ID,
- label,
- value,
- optional semantic color role,
- optional share.

The primitive must validate parent references where practical.

## 31. Flow primitive detail

Sankey input must specify:

- stable node IDs,
- stable link source/target IDs,
- non-negative flow value unless a signed-flow design is explicitly introduced,
- value semantic.

Do not infer node identity from display labels alone.

## 32. Attribution primitive detail

Waterfall/bridge step model should distinguish:

- opening total,
- relative positive step,
- relative negative step,
- subtotal if supported,
- closing total.

This prevents domain builders from relying on Plotly measure strings directly.

## 33. Distribution primitive detail

Histogram/box/violin primitives should accept numeric observations, not preformatted strings.

Outlier handling must be deterministic and documented.

## 34. Risk/reward detail

Quadrant/bubble primitives should support:

- x metric,
- y metric,
- optional bubble size,
- labels,
- vertical/horizontal reference values,
- semantic quadrant labels.

Do not hard-code "higher is better" assumptions.

## 35. Uncertainty detail

Fan-band inputs should contain explicit percentile series.

For example:

- p10,
- p50,
- p90.

Do not manufacture confidence bands from one central estimate.

## 36. Temporal density detail

Calendar/heatmap primitives require actual date/time/category density data.

Do not map arbitrary category matrices into a calendar heatmap for visual novelty.

## 37. Target/progress detail

Bullet/gauge primitives must expose:

- current,
- target,
- optional bands,
- min/max,
- directionality.

A gauge is appropriate only when bounded progress is meaningful.

## 38. Primitive catalogue documentation

Create one concise catalogue table containing:

- primitive ID/name,
- family,
- expected data shape,
- best-use analytical question,
- known misuse case.

This becomes the reference for later domain phase authors.

## 39. Domain reuse proof

At least three different domains should use the same primitive family where appropriate.

Examples:

- waterfall: Overview, Wealth, Tax,
- Sankey: Household, Tax, Explorer lineage,
- quadrant: Investments, Wealth, Tax.

The primitive must remain generic while domain builders provide semantics.

## 40. Visual regression requirements

Each primitive seed should use deterministic input and stable semantic tokens.

Snapshot differences should reflect actual rendering changes rather than randomized ordering.

## 41. Acceptance refinement

Phase 14 is not complete if old generic helpers still exist in parallel and new domain builders can choose either old or new primitives without guidance.
