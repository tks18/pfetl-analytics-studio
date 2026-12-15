# Phase 15 - Analytical Component System

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **2 - Platform foundations**
Depends on: **Phase 14**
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

- [x] typed analytical component models exist;
- [x] KPI card standardized;
- [x] comparison card standardized;
- [x] chart panel standardized;
- [x] table panel standardized;
- [x] methodology disclosure standardized;
- [x] provenance strip exists;
- [x] state components unified;
- [x] page-specific duplicate chart wrappers reduced;
- [x] no Any in public component contracts;
- [x] representative component tests pass;
- [x] no analytical behaviour changed.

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

## 22. Component ownership matrix

| Component | Owns | Does not own |
|---|---|---|
| KPI card | rendering one metric state | metric calculation |
| KPI strip | KPI layout | query orchestration |
| chart panel | title/state/actions/figure host | figure building |
| table panel | table shell/actions | domain row calculation |
| methodology disclosure | definition/source/caveat display | semantic definition creation |
| provenance strip | compact provenance display | provenance resolution |
| state panel | loading/empty/error rendering | exception classification logic |

## 23. KPI view model specification

A KPI presentation model should include at least:

- `kpi_id`,
- label,
- raw/typed value or formatted display value according to chosen component boundary,
- format semantic,
- comparison model,
- status/completeness,
- tooltip/methodology metadata,
- optional drill action.

The implementation must decide whether formatting occurs before or inside the component and keep that rule consistent.

## 24. Comparison model

Comparison should explicitly represent:

- current,
- reference,
- delta absolute,
- delta percent if valid,
- comparison label,
- favorable direction,
- unavailable reason.

Do not encode all of this into one preformatted string.

## 25. Insight item model

An insight/diagnostic item should contain:

- stable ID,
- severity/tone,
- headline,
- concise explanation,
- optional action,
- optional source/metric reference.

Do not let pages pass arbitrary HTML strings.

## 26. ChartPanelModel

Should support:

- visual ID,
- title,
- subtitle,
- figure,
- methodology info,
- source metadata,
- state,
- actions,
- desired height class,
- optional drill hint.

Height uses design-system roles, not raw pixels.

## 27. Methodology information model

Methodology disclosure should be able to show:

- metric/visual definition,
- source tables,
- selected period,
- comparison basis,
- known completeness caveat,
- whether value is indicative.

This is especially important for tax and FIRE.

## 28. Provenance summary model

At minimum:

- run ID,
- Core version,
- Studio version where appropriate,
- compatibility state,
- profile drift state,
- selected analytical run date/time.

Do not overload the compact strip with full diagnostics.

## 29. Table column model

Standardize:

- key,
- label,
- alignment,
- numeric flag,
- format semantic,
- sortable,
- optional tooltip,
- optional width hint.

Pages should not hand-author raw Quasar column dictionaries after migration.

## 30. Component variants

Variants must be semantic, not page-specific.

Allowed examples:

- KPI compact/standard,
- state warning/error,
- chart compact/standard/hero.

Avoid:

- investment_blue_card,
- tax_special_card,
- household_card_v2.

## 31. Component composition rule

Domain pages may compose generic components into richer sections.

Do not add financial-domain logic into generic components merely to reduce page code.

## 32. State transition behaviour

A component transitioning:

~~~text
loading -> data
loading -> empty
loading -> error
~~~

should preserve container layout as much as possible to reduce page jump.

## 33. Visual action menu

Where chart actions are supported, the standard action vocabulary is:

- expand,
- export image,
- methodology,
- drill.

Do not expose actions that the visual cannot meaningfully support.

## 34. Test rendering strategy

Component tests should assert:

- correct labels,
- state class/tone,
- callbacks registered,
- null/comparison handling.

Use screenshots selectively for visual system regression rather than brittle full-DOM snapshots for every component.

## 35. Migration inventory

The implementation must inventory and classify current reusable UI helpers from:

- `ui/cards.py`,
- `ui/tables.py`,
- `ui/filters.py`,
- `ui/charts.py`,
- page-local `_render_*card*` helpers.

Each current helper is:

- migrated,
- merged,
- superseded,
- removed.

## 36. Acceptance refinement

No redesigned page after this phase should need to create its own generic KPI card or chart-shell component.
