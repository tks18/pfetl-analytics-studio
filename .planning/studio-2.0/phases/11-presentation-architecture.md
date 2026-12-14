# Phase 11 - Presentation Architecture

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **2 - Platform foundations**
Depends on: **Phase 10**
Primary code ownership: **presentation layer**
Must preserve: **current route/page behaviour**

## 1. Objective

Establish the presentation architecture used by all later page redesign phases.

The result must separate page composition, reusable components, state views and shell concerns so future pages become readable UX blueprints instead of large monolithic NiceGUI scripts.

## 2. Current-state baseline

Current page modules are large:

- operations ~1,691 lines,
- household ~1,478,
- investments ~1,427,
- tax ~1,365,
- explorer ~1,302,
- reports ~1,226.

They are not generally violating financial-layer boundaries, but they own too much presentation responsibility:

- tab composition,
- async loading,
- KPI rendering,
- chart rendering,
- drill dialogs,
- table setup,
- state handling,
- local formatting,
- event callbacks.

## 3. Target package

Use Phase 02 target:

~~~text
presentation/
├── shell/
├── design_system/
├── components/
└── pages/
    ├── overview/
    ├── household/
    ├── wealth/
    ├── investments/
    ├── tax/
    ├── fire/
    ├── operations/
    ├── explorer/
    └── reports/
~~~

## 4. Page package standard

Each workspace page package should contain:

~~~text
page.py
<tab_or_section>.py
view_models.py       # only if presentation-specific model needed
events.py            # only if enough event logic exists
~~~

Do not create ceremonial files.

## 5. page.py ownership

Own:

- route-level page composition,
- workspace header,
- tab declaration,
- loading orchestration at the route level,
- high-level page state.

It must not contain:

- raw SQL,
- Plotly trace dictionaries,
- persistence SQL,
- metric calculations,
- large reusable components.

## 6. Tab/section module ownership

Own:

- layout of one analytical tab/section,
- wiring typed data into reusable components,
- local event handlers,
- drill/dialog triggers.

## 7. Reusable component ownership

Generic components belong under `presentation/components`.

Examples:

- KPI card,
- comparison card,
- chart panel,
- table,
- empty/error/loading state,
- filter bar,
- section header,
- provenance strip.

Domain-specific section composition stays with the page.

## 8. View-model rule

Presentation-specific view models are allowed when:

- they combine labels/layout metadata with typed analytics DTOs,
- they simplify rendering,
- they do not introduce financial calculations.

Do not duplicate analytics DTOs field-for-field.

## 9. Async rendering standard

Every page must use a consistent pattern:

1. render shell immediately,
2. render loading placeholder,
3. asynchronously resolve analytical snapshot,
4. replace loading state with content,
5. render typed failure state on error.

Do not leave silent blank sections.

## 10. Error-state standard

Required states:

- loading,
- empty,
- unavailable,
- locked,
- incompatible,
- failed.

These become reusable components.

## 11. Page-level exception policy

Broad exception barriers are allowed around top-level async page loads.

They must convert failures into visible error state.

Expected domain/data exceptions should be handled specifically when useful.

## 12. Drill architecture

Drills/dialogs must be invoked through explicit event handlers using typed identifiers/filters.

A chart click should not directly construct SQL.

## 13. Table architecture

Generic table rendering belongs to reusable components.

Domain page defines:

- columns,
- row model,
- sorting,
- drill behaviour,
- row limits.

## 14. Filter presentation

Filter controls consume semantic filter options.

They must not know SQL syntax.

## 15. Responsive layout

This phase establishes the structural mechanism for responsive composition, but final tokens/design details are owned by Phase 16.

Page modules should not hard-code inconsistent breakpoints.

## 16. Styling rule

Presentation modules may apply design-system tokens/classes.

Avoid repeated inline CSS except for truly component-local dynamic styling.

## 17. Event payload typing

NiceGUI event payloads must be narrowed at the boundary.

Application/analytics layers must not receive opaque framework event objects.

## 18. Migration strategy

This phase establishes the architecture and migrates shared page infrastructure.

Do not fully redesign every domain page here.

Recommended:

1. extract shared page state components,
2. extract section/header helpers,
3. create page package pattern,
4. migrate one representative page as reference,
5. provide compatibility wrappers for remaining pages,
6. later structural phases complete domain migrations.

## 19. Reference page

Choose a lower-complexity page such as Overview or Wealth as the reference implementation.

The reference must demonstrate:

- page.py,
- section modules,
- async load pattern,
- error/loading states,
- chart component consumption.

Do not redesign analytics in the reference.

## 20. Architecture constraints

- presentation may import analytics public APIs,
- presentation may import visualization,
- presentation may import application context,
- presentation may not import concrete DB readers,
- presentation may not mutate Core stores.

## 21. Testing matrix

### Components

- loading state,
- empty state,
- error state,
- chart panel,
- table,
- section header.

### Reference page

- route renders,
- loading state appears,
- success state renders,
- failure state renders,
- lock state renders.

### Architecture

- no data-reader import,
- no raw SQL in presentation package,
- application remains GUI-independent.

## 22. Acceptance criteria

- [ ] presentation package structure established;
- [ ] page.py ownership standard implemented;
- [ ] reusable state components exist;
- [ ] async loading pattern standardized;
- [ ] event payload narrowing standardized;
- [ ] one reference page migrated;
- [ ] presentation contains no raw SQL;
- [ ] presentation contains no direct DB readers;
- [ ] no raw Plotly construction in migrated reference page;
- [ ] component tests exist;
- [ ] page smoke tests exist;
- [ ] no analytical behaviour changed;
- [ ] full quality gate passes.

## 23. Completion evidence

Provide:

- reference page tree,
- before/after page composition example,
- component inventory,
- architecture audit output,
- page smoke results.

## 24. Non-goals

Do not perform final visual styling or domain redesign.

This phase builds the stage; later phases choreograph the performance.

## 25. Exact page ownership model

Each top-level workspace package must expose one route-level renderer.

Example:

~~~text
presentation/pages/investments/
├── __init__.py
├── page.py
├── overview.py
├── performance.py
├── lots.py
├── realized.py
├── evidence.py
└── dialogs.py
~~~

The root `page.py` decides:

- tab order,
- route-level loading,
- shared context strip,
- global page actions.

Tab modules decide their own sections.

Dialogs/drawers may move to `dialogs.py` when reused by more than one tab.

## 26. Page composition readability rule

A mature page function should read as a high-level map.

Preferred:

~~~python
render_workspace_header(...)
render_kpi_strip(...)
render_primary_analysis(...)
render_risk_section(...)
render_detail_table(...)
~~~

Avoid a single function containing:

- SQL,
- 20 inline `ui.row()` blocks,
- chart dict construction,
- event parsing,
- table export logic.

## 27. Presentation state model

Define presentation-only states separately from analytical data.

Examples:

- active tab,
- expanded chart,
- selected drill item,
- local visual selection.

Do not store these inside analytical DTOs.

Use application/session state only when state must survive route/page rebuilds.

## 28. Standard section contract

A section should have consistent metadata:

- section ID,
- title,
- optional subtitle,
- optional methodology/source action,
- optional action controls,
- content region.

This can be a component/model rather than a heavy class.

## 29. Loading orchestration handoff

Phase 11 establishes structural hooks.

Phase 18 owns the final loading/query orchestration.

Therefore Phase 11 must avoid hard-coding a loading strategy that Phase 18 would have to remove.

## 30. Table interaction contract

Pages specify:

- columns,
- numeric alignment,
- sort defaults,
- row action,
- page size/row limit,
- export availability.

Generic table component handles rendering.

Pages must not use one-off HTML tables for analytical data unless the component genuinely cannot support the requirement.

## 31. Dialog and drawer policy

Use dialogs/drawers for:

- detail drill,
- evidence,
- methodology,
- configuration.

Do not hide major analytical sections in dialogs merely to reduce visible density.

## 32. Filter bar placement

Global filters belong to the shared analytical toolbar/context.

Domain-local filters belong within the page/tab section.

A local filter must not silently mutate global filter state.

## 33. Empty-state semantics

Different empty conditions require different messages:

- no profile,
- no matching data,
- unsupported dataset,
- locked warehouse,
- incompatible schema,
- selected period has no observations.

Do not collapse these into one generic "No data" component.

## 34. Page migration acceptance template

Every future page migration should prove:

- old route works,
- old analytical content accounted for,
- loading/error/empty states explicit,
- no DB imports,
- no Plotly dicts,
- page module responsibility reduced.

## 35. Reference-page exit criteria

The representative page chosen in this phase must be documented as the reference implementation for Phases 19+.

Later page specs may intentionally diverge, but should explain why.
