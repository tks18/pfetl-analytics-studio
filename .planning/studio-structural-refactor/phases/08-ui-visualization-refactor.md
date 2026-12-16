# Phase 08 — UI & Visualization Structural Refactor

**Allowed intentional product change: NONE.**

## Objective
Reorganize existing UI components and Plotly chart builders without changing rendered output.

## Scope
- ui/charts*.py;
- cards;
- tables;
- filters;
- formatting;
- theme;
- dialogs and presentation helpers.

## Explicit prohibition
Do not introduce a new visualization framework, FigureSpec abstraction, design system, chart grammar, interaction model, or visual language.

## Hard invariants
- same chart family;
- same traces/data;
- same layout;
- same colours;
- same hover text;
- same annotations;
- same sizing;
- same component CSS/classes;
- same empty/error/loading presentation.

## Verification
Prefer normalized Plotly payload equality plus representative visual regression evidence.

## Acceptance criteria
- [ ] Chart code is organized by existing responsibility.
- [ ] Existing public builder behaviour is preserved.
- [ ] Figure/payload parity passes.
- [ ] Visual regression evidence shows no intentional difference.
- [ ] No UI redesign.
