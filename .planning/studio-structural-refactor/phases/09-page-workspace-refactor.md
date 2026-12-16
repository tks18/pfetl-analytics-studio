# Phase 09 — Page & Workspace Structural Refactor

**Allowed intentional product change: NONE.**

## Objective
Decompose oversized page modules into maintainable workspace packages while preserving exact composition and behaviour.

## Primary targets
Overview, Household, Wealth, Investments, Tax, FIRE, Operations, Explorer, Reports page modules.

## Decomposition examples
A workspace may own:
- page entry point;
- tab/section renderers;
- dialogs;
- local presentation models;
- workspace-specific formatting.

## Hard invariants
- same routes;
- same tab names/order;
- same section order;
- same widgets;
- same callbacks;
- same filter/drill behaviour;
- same visible text and styling.

## Acceptance criteria
- [ ] Oversized page responsibilities are separated coherently.
- [ ] Page entry points remain easy to locate.
- [ ] Workspace visual/interaction baselines match.
- [ ] No direct SQL is introduced into presentation.
- [ ] Gate B evidence is complete after this phase.
