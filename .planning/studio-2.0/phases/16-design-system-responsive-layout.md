# Phase 16 - Design System & Responsive Layout

Status: **Implementation specification**
Batch: **2 - Platform foundations**
Depends on: **Phases 11-15**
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
