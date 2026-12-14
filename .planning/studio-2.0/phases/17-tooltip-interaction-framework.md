# Phase 17 - Tooltip & Interaction Framework

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **2 - Platform foundations**
Depends on: **Phase 16**
Primary code ownership: **visualization contracts + presentation interaction layer**
Must preserve: **deterministic page behaviour and analytical semantics**

## 1. Objective

Create the authoritative interaction and tooltip framework used by all later analytical pages.

The goal is to make tooltips, selections, drills, filters and cross-visual interactions predictable, typed and reusable rather than reimplemented ad hoc in each page.

## 2. Current-state baseline

Studio already uses rich Plotly hover templates and some drill interactions.

Examples include:

- Sankey source/target/value,
- sunburst labels/share,
- gauges with targets/deltas,
- chart click handlers,
- drill dialogs,
- linked page actions.

However:

- tooltip payloads are builder-specific,
- interaction semantics are implicit,
- cross-filter behaviour is not governed by one contract,
- event payload typing is inconsistent,
- pages decide behaviour locally.

## 3. Interaction principles

Every interactive visual must declare:

- what hover means,
- what click means,
- whether selection persists,
- whether it filters siblings,
- whether it drills,
- how reset works,
- what happens when the underlying datum is incomplete/null.

No visual may become clickable merely because Plotly emits click events.

## 4. InteractionSpec

Finalize the Phase 12 interaction model.

Required concepts:

- interaction mode,
- click action,
- selection scope,
- persistence scope,
- drill target,
- filter mapping,
- reset behaviour.

Candidate enums:

~~~text
ClickAction:
- NONE
- FILTER
- DRILL
- NAVIGATE
- SELECT

SelectionScope:
- LOCAL_VISUAL
- SECTION
- TAB
- PAGE

Persistence:
- TRANSIENT
- TAB_SESSION
- PAGE_SESSION
~~~

Use exact names decided during implementation.

## 5. Filter interaction

A visual that cross-filters must specify:

- source dimension,
- target semantic filter field,
- value normalization,
- sibling components affected,
- reset rule.

Do not construct raw SQL predicates from click payloads.

## 6. Drill interaction

A drill must specify:

- destination dialog/page/table,
- identifier(s) carried,
- current period carried,
- current global filters inherited,
- whether comparison period is carried,
- default row limit.

## 7. Navigation interaction

Navigation interactions must use typed route IDs/parameters.

Do not hard-code arbitrary URL strings in chart callbacks if application routing already owns route contracts.

## 8. Event payload normalization

Create a boundary adapter that converts NiceGUI/Plotly raw event payloads into typed internal interaction events.

Example conceptual model:

~~~python
@dataclass(frozen=True)
class VisualSelection:
    visual_id: VisualId
    point_index: int | None
    category: str | None
    series: str | None
    semantic_key: str | None
    semantic_value: TabularScalar | None
~~~

Exact fields depend on Plotly event support.

## 9. Raw framework event rule

Raw NiceGUI/Plotly event objects:

- may exist at event boundary,
- must be normalized immediately,
- must not propagate into analytics/application services.

## 10. Tooltip contract

Every visual tooltip should be assembled from typed fields.

Required metadata per tooltip field:

- key,
- label,
- value semantic,
- format,
- optional comparison label,
- optional null label.

## 11. Tooltip analytical layers

A tooltip uses the following fields when the underlying analytical contract provides them:

### Primary

- value,
- category,
- date.

### Context

- share,
- rank,
- benchmark,
- target.

### Change

- delta,
- percent delta,
- prior-period value.

### Methodology

- definition,
- completeness,
- source caveat.

Do not overload every tooltip with all layers.

The phase document for each visual decides which are used.

## 12. Completeness and uncertainty

Tooltips must preserve uncertainty.

Examples:

- "Estimate unavailable" rather than INR 0,
- "Benchmark not available",
- "Tax estimate incomplete",
- "FX contribution unavailable".

## 13. Methodology disclosure

If tooltip length would become excessive, methodology belongs in the chart panel disclosure.

Do not make a 20-line hover card.

## 14. Selection visual state

Selected points must have visible feedback.

Use design-system tokens.

Do not rely solely on subtle color changes.

## 15. Cross-filter state model

Cross-filter state should be explicit and separate from global semantic filters where appropriate.

Decide:

- global filter,
- local analytical selection,
- drill selection.

Do not mutate global filters unintentionally when a user merely explores a chart.

## 16. Reset behaviour

Every persistent local selection must have a clear reset path:

- click same item,
- clear chip,
- reset section,
- reset page.

The pattern must be consistent.

## 17. Interaction chips

Where local selection materially changes content, show an explicit chip/badge.

Users should not need to remember that they clicked a bar three minutes ago.

## 18. Linked component behaviour

Examples:

- allocation chart selection filters holdings table,
- expense category selection filters transaction drill,
- tax subhead selection filters event table.

Linked behaviour belongs to phase-specific specs but uses this framework.

## 19. Accessibility

Essential analytical information must not exist only on hover.

Hover can enrich but not be the sole source of:

- KPI value,
- warning,
- critical completeness state.

Keyboard/focus support should be used where framework capabilities permit.

## 20. Performance

Click interactions should reuse already-loaded typed snapshots when possible.

Do not trigger a full page query refresh for purely local highlighting.

Server queries are justified for:

- detailed drill data,
- filtered transaction lists,
- evidence retrieval.

## 21. Testing

### Event normalization

- click payload,
- null payload,
- category payload,
- series payload,
- invalid payload.

### Tooltip

- currency,
- percentage,
- comparison,
- null,
- completeness.

### Selection

- select,
- change selection,
- reset,
- local vs page scope.

### Integration

- visual -> table filter,
- visual -> drill,
- visual -> navigation.

## 22. Visual regression

Capture representative states:

- unselected,
- selected,
- warning/incomplete,
- active local filter.

## 23. Architecture constraints

- interaction contracts remain framework-independent,
- presentation owns raw NiceGUI event adaptation,
- analytics consumes typed filters/identifiers only,
- visualization does not mutate application session directly.

## 24. Acceptance criteria

- [ ] typed interaction contract exists;
- [ ] raw framework events normalized;
- [ ] click actions explicit;
- [ ] cross-filter mapping explicit;
- [ ] drill mapping explicit;
- [ ] tooltip field contract finalized;
- [ ] null/completeness tooltip behaviour standardized;
- [ ] selection state visible;
- [ ] reset behaviour standardized;
- [ ] local selection distinct from global filters;
- [ ] representative linked interactions tested;
- [ ] visual regression covers selected state;
- [ ] no unapproved Any/suppressions;
- [ ] full quality gate passes.

## 25. Completion evidence

Provide:

- interaction-state diagram,
- normalized event examples,
- tooltip contract examples,
- cross-filter example,
- drill example,
- visual regression samples.

## 26. Non-goals

Do not define every domain-specific interaction in this phase.

This phase creates the grammar; later analytical phases write the interactions.
