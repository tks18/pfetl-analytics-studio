# Phase 14 - Visualization Primitive Library

Status: **Implementation specification**
Batch: **2 - Platform foundations**
Depends on: **Phases 12-13**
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

Create primitives for:

- trend,
- comparison,
- composition,
- hierarchy,
- flow,
- attribution,
- distribution,
- risk/reward,
- uncertainty,
- temporal density,
- target/progress,
- reconciliation.

Not every family needs multiple functions in this phase.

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

Support:

- grouped bar,
- dot plot,
- lollipop,
- slope comparison.

Use only when semantics justify.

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

## 10. Distribution primitives

Prepare:

- histogram,
- box plot,
- violin.

Do not use them in later pages unless the underlying data grain supports meaningful distributions.

## 11. Risk/reward primitives

Support:

- quadrant scatter,
- bubble scatter,
- reference lines,
- label/rank metadata.

## 12. Uncertainty primitives

Support:

- fan bands,
- range bands,
- percentile envelopes.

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
- FanBandPoint,
- RangePoint.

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

- [ ] primitive package exists;
- [ ] required analytical families represented;
- [ ] existing generic diagram builders migrated;
- [ ] typed primitive DTOs exist;
- [ ] no Any in primitive public APIs;
- [ ] common layout/formatting reused;
- [ ] empty/null behaviour standardized;
- [ ] representative visual-regression seeds exist;
- [ ] domain-specific visuals remain outside primitives;
- [ ] full quality gate passes.

## 24. Completion evidence

Provide:

- primitive catalog,
- mapping from old generic builders,
- sample figure per family,
- test summary,
- type-check output.

## 25. Non-goals

Do not manufacture exotic visuals merely to increase chart variety.

Primitives exist to support later analytical questions, not to create a gallery.
