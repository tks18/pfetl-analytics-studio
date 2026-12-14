# Phase 11 - Presentation Architecture

Status: **Implementation specification**
Batch: **2 - Platform foundations**
Depends on: **Phases 01-10**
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
