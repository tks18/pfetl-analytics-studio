# Phase 16 - Design System & Responsive Layout

Status: **Implementation specification**
Estimated implementation effort: **M | 2-3 focused engineering days (FED)**
Batch: **2 - Platform foundations**
Depends on: **Phase 15**
Primary code ownership: **presentation/design_system**
Must preserve: **analytical density while improving consistency**

## 1. Objective

Create the authoritative visual design system for Studio 2.0, covering typography, spacing, color semantics, component density, responsive layout, chart sizing and accessibility.

This phase makes the workbench feel like one product rather than a collection of independently styled pages.

## 2. Design goals

The visual system must communicate:

- high information density,
- calm hierarchy,
- professional financial tooling,
- clear state distinctions,
- strong readability.

Do not optimize for sparse marketing-dashboard aesthetics.

## 3. Token architecture

Create typed/centralized tokens for:

- colors,
- typography,
- spacing,
- radii,
- borders,
- elevations,
- component heights,
- breakpoints,
- chart heights.

No page should invent its own arbitrary spacing scale.

## 4. Color system

Define semantic roles:

- background,
- surface,
- elevated surface,
- border,
- text primary,
- text secondary,
- muted,
- accent,
- positive,
- negative,
- warning,
- info,
- benchmark,
- target,
- actual,
- forecast,
- incomplete,
- disabled.

Plotly adapter maps visualization roles to this same semantic system.

## 5. Color constraints

- positive/negative must be distinguishable beyond hue where practical,
- warning is not reused as generic decoration,
- benchmark/target remain consistent across domains,
- neutral values should not appear alarming.

## 6. Typography

Define roles:

- workspace title,
- section title,
- subsection title,
- KPI value,
- KPI label,
- body,
- caption,
- methodology,
- table header,
- table cell.

Avoid page-specific font-size improvisation.

## 7. Spacing scale

Define a finite spacing scale.

Example conceptual:

- xs,
- sm,
- md,
- lg,
- xl,
- section.

Use CSS variables/tokens rather than repeated pixel literals.

## 8. Density modes

Studio should support at least one optimized analytical density.

If compact/comfortable modes are introduced, they must be system-wide.

Do not create per-page density toggles.

## 9. Responsive breakpoints

Define desktop-first breakpoints.

Required behaviour classes:

- wide desktop,
- standard desktop/laptop,
- narrow laptop/tablet,
- mobile fallback where feasible.

The application does not need to become a mobile-first finance app, but layouts must degrade gracefully.

## 10. Grid rules

Define canonical grids:

### KPI

- wide: up to 4-6 compact KPIs per row depending card width,
- narrow: wrap predictably,
- never shrink text below readability.

### Chart

- hero: full width,
- paired: 1:1,
- asymmetric: 2:1 where one chart is primary,
- diagnostics: 3-column only when readable.

### Tables

- full width by default.

Exact CSS/grid classes must be centralized.

## 11. Chart sizing

Define standard chart heights:

- compact diagnostic,
- standard,
- hero,
- deep analytical.

Do not let every builder hard-code height.

## 12. Card system

Define:

- surface,
- border,
- padding,
- hover behaviour where actionable,
- selected state,
- warning/incomplete state.

## 13. Page hierarchy

Standard page rhythm:

- workspace header,
- optional context/provenance strip,
- KPI layer,
- primary analysis,
- secondary diagnostics,
- detail/evidence.

Individual phase docs may vary intentionally.

## 14. Tabs

Tabs must have:

- consistent style,
- stable active-state visibility,
- responsive overflow behaviour,
- no domain-specific custom variants unless justified.

## 15. Tables

Define:

- row density,
- header hierarchy,
- numeric alignment,
- sticky headers where useful,
- zebra/hover policy,
- positive/negative numeric semantics,
- truncation/tooltip behaviour.

## 16. Accessibility

Minimum requirements:

- adequate contrast,
- readable text sizes,
- focus visibility where supported,
- labels for icon-only actions,
- no meaning conveyed only by color,
- chart labels/hover must expose essential information.

## 17. CSS ownership

Consolidate CSS/theme injection.

Avoid page-level style strings for global patterns.

Dynamic one-off visual properties may remain local.

## 18. Theme API

Presentation components and Plotly adapter consume semantic tokens.

Do not import NiceGUI theme internals into visualization contracts.

## 19. Visual regression baseline

Create representative screenshots or render snapshots for:

- shell,
- KPI card,
- chart panel,
- table,
- error state,
- lock state,
- one reference analytical page.

The exact framework may be screenshot-based or deterministic DOM/style assertions.

## 20. Testing

- token existence,
- semantic color mappings,
- responsive class generation,
- component visual smoke,
- representative screenshot regression where tooling allows.

## 21. Acceptance criteria

- [ ] design tokens centralized;
- [ ] semantic color system defined;
- [ ] typography roles defined;
- [ ] spacing scale defined;
- [ ] responsive breakpoints defined;
- [ ] grid patterns defined;
- [ ] chart heights standardized;
- [ ] tables standardized;
- [ ] tabs standardized;
- [ ] accessibility rules encoded;
- [ ] Plotly visual roles map to design tokens;
- [ ] page-level style duplication reduced;
- [ ] visual regression baseline exists;
- [ ] full quality gate passes.

## 22. Completion evidence

Provide:

- token catalog,
- responsive grid matrix,
- representative screenshots,
- accessibility checklist,
- old/new style duplication summary.

## 23. Non-goals

Do not redesign domain analytical content.

This phase defines the visual language; domain phases write the sentences.

## 24. Token source-of-truth

Create one authoritative token definition.

Generated CSS variables or Python constants may be derived from it, but values must not diverge between:

- NiceGUI components,
- Plotly figures,
- report rendering where shared colors apply.

If static exporters require different representations, map from semantic roles rather than duplicating raw values.

## 25. Proposed spacing roles

The exact values are implemented in this phase, but the semantic scale should include:

- `space_xs`,
- `space_sm`,
- `space_md`,
- `space_lg`,
- `space_xl`,
- `space_section`.

Components consume roles.

## 26. Proposed typography roles

At minimum:

- workspace title,
- workspace description,
- section title,
- subsection title,
- KPI value,
- KPI label,
- comparison label,
- body,
- caption,
- methodology,
- table header,
- table body.

The implementation should document font size, weight and line-height for each.

## 27. Breakpoint behaviour matrix

The phase must produce a matrix for each component family.

Example:

| Layout | Wide | Standard | Narrow |
|---|---|---|---|
| KPI grid | 4-6 columns | 3-4 | 1-2 |
| paired charts | 2 | 2 | 1 |
| 2:1 chart row | 2:1 | 2:1 if readable | stacked |
| diagnostic trio | 3 | 2+1 | stacked |
| tables | full | full | horizontal scroll |

Exact thresholds must be defined centrally.

## 28. Analytical density rule

Do not solve responsive constraints by deleting analytics.

Instead use:

- wrapping,
- stacking,
- horizontal scrolling for dense tables,
- tabs,
- expanders,
- deferred sections,
- compact component variants.

## 29. Chart-height roles

Define roles such as:

- compact,
- standard,
- tall,
- hero.

The exact pixel/rem values are centralized.

Domain builders never decide chart height.

## 30. Color semantics matrix

Document the mapping of semantic roles to visual meaning.

Examples:

- positive: favorable movement,
- negative: unfavorable movement,
- warning: attention required,
- incomplete: analytical completeness issue,
- benchmark: external/reference series,
- target: goal/rule,
- actual: observed value.

Do not use positive/negative merely to create visual variety.

## 31. Domain color stability

A domain category may receive stable categorical colors where repeated recognition is useful.

However, semantic colors override categorical aesthetics for:

- positive/negative,
- benchmark/target,
- warning/incomplete.

## 32. Theme-mode policy

If Studio remains one primary dark theme in this programme, state that explicitly.

Do not introduce light/dark mode merely because a design system exists unless it is in scope.

## 33. Layout primitives

Provide reusable classes/helpers for:

- page container,
- section gap,
- KPI grid,
- standard chart grid,
- asymmetric chart grid,
- detail grid.

Pages should use these rather than hand-authoring Tailwind strings repeatedly.

## 34. Overflow policy

Define behaviour for:

- long KPI labels,
- long chart titles,
- wide tables,
- long tab labels,
- dense legends.

Silent clipping is not acceptable.

## 35. Legend policy

Standardize:

- placement,
- wrapping,
- when legend is hidden,
- when labels replace legend.

Dense visuals should not sacrifice plot area to redundant legends.

## 36. Numeric alignment

Financial values in tables and compact comparison components should be right-aligned.

Text categories remain left-aligned.

## 37. Motion/transition policy

Use subtle transitions only where they improve state clarity.

Avoid decorative animation that delays analytical reading.

Respect reduced-motion preferences where framework support permits.

## 38. Visual-regression view set

Minimum baseline views:

1. application shell,
2. KPI strip,
3. comparison KPI,
4. chart panel,
5. paired chart grid,
6. data table,
7. loading state,
8. empty state,
9. error state,
10. locked/incompatible state,
11. selected interaction state,
12. reference page at wide and narrow breakpoints.

## 39. Acceptance refinement

A design-system phase is not complete if page modules still contain widespread arbitrary hex colors, one-off spacing values, or incompatible responsive grids without documented exceptions.
