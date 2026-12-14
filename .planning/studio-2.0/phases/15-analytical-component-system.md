# Phase 15 - Analytical Component System

Status: **Implementation specification**
Batch: **2 - Platform foundations**
Depends on: **Phases 11-14**
Primary code ownership: **presentation/components**
Must preserve: **current analytical information while standardizing rendering**

## 1. Objective

Create the reusable analytical component system used by all redesigned pages.

The component layer must support dense financial analysis without forcing every page to hand-build cards, chart shells, source captions, loading states and drill affordances.

## 2. Required components

At minimum:

- workspace section,
- KPI card,
- comparison KPI card,
- KPI strip/grid,
- insight/diagnostic strip,
- chart panel,
- chart grid,
- table panel,
- methodology/source disclosure,
- provenance strip,
- loading state,
- empty state,
- error state,
- locked/incompatible state,
- drill/action affordance.

## 3. KPI card contract

A KPI card must support:

- stable KPI ID,
- label,
- formatted value,
- optional comparison,
- comparison direction/tone,
- optional subtitle,
- optional microtrend/sparkline slot,
- tooltip/methodology,
- drill action,
- unavailable/incomplete state.

Do not force every KPI to show a delta.

## 4. Comparison KPI card

Comparison card should explicitly model:

- current value,
- comparison value,
- absolute delta,
- percent delta where valid,
- comparison label,
- favorable direction.

Avoid manually formatting comparison strings in pages.

## 5. KPI density

Support compact and standard card densities.

Do not create dozens of bespoke card variants.

## 6. Insight strip

A compact strip may show:

- alerts,
- diagnostics,
- completeness,
- exceptions,
- contextual observations.

It must consume typed items.

## 7. Chart panel

Chart panel owns:

- title,
- subtitle,
- source/methodology affordance,
- loading/empty/error state,
- figure container,
- action/drill affordance,
- optional full-screen/expand action,
- consistent padding/height.

It does not build analytical figures.

## 8. Chart grid

Provide responsive composition for:

- 1-column hero visual,
- 2-column paired visuals,
- 3-column compact diagnostics,
- mixed 2/3 ratios where required.

Exact breakpoint tokens come from Phase 16.

## 9. Table panel

Own:

- title,
- row-count summary,
- toolbar actions,
- bounded scrolling,
- pagination/virtualization hook,
- empty state,
- export action hook.

Domain page supplies columns/rows.

## 10. Methodology disclosure

Every analytical component can optionally expose:

- metric definition,
- source tables,
- period,
- comparison basis,
- caveat/completeness.

Do not clutter the visible page; expose progressively.

## 11. Provenance strip

A reusable compact component should show:

- PFETL run,
- Core version,
- schema/compatibility state,
- generated/selected period where relevant.

It should link to richer provenance where appropriate.

## 12. State components

Unify current patterns for:

- loading,
- empty,
- error,
- locked,
- incompatible,
- unavailable.

Each state accepts:

- title,
- explanation,
- optional details,
- optional action.

## 13. Typed component inputs

No component accepts unstructured `dict[str, Any]`.

Define presentation models such as:

- KpiViewModel,
- ComparisonViewModel,
- InsightItem,
- ChartPanelModel,
- MethodologyInfo,
- ProvenanceSummary.

Use dataclasses/Pydantic only as justified.

## 14. Formatting ownership

Components receive already-semantic values/format descriptors.

Generic formatting utilities may format currency/percent consistently.

Financial calculation remains upstream.

## 15. Event model

Actions use typed callbacks.

Examples:

- on_drill,
- on_export,
- on_expand.

Do not pass arbitrary framework event objects downstream.

## 16. Accessibility

Components must support:

- readable contrast,
- non-color delta indicators,
- accessible labels,
- focusable actions where NiceGUI supports them,
- tooltip fallback for essential information.

## 17. Migration strategy

Migrate existing reusable UI helpers from:

- `ui/cards.py`,
- `ui/tables.py`,
- `ui/filters.py`,
- `chart_panel`,
- page-specific repeated wrappers.

Do not retain parallel old/new component systems.

## 18. Testing

### KPI

- value,
- null,
- comparison,
- favorable/unfavorable,
- drill.

### Chart panel

- figure,
- loading,
- empty,
- error,
- source/methodology.

### Tables

- rows,
- empty,
- export hook,
- bounded behaviour.

### States

- lock/incompatible/error distinctions.

## 19. Acceptance criteria

- [ ] typed analytical component models exist;
- [ ] KPI card standardized;
- [ ] comparison card standardized;
- [ ] chart panel standardized;
- [ ] table panel standardized;
- [ ] methodology disclosure standardized;
- [ ] provenance strip exists;
- [ ] state components unified;
- [ ] page-specific duplicate chart wrappers reduced;
- [ ] no Any in public component contracts;
- [ ] representative component tests pass;
- [ ] no analytical behaviour changed.

## 20. Completion evidence

Provide:

- component catalog,
- before/after duplicate-wrapper examples,
- screenshots/test render examples,
- public component contracts,
- typing-debt delta.

## 21. Non-goals

Do not finalize colors, typography or responsive breakpoints here.

Phase 16 owns the design system.
