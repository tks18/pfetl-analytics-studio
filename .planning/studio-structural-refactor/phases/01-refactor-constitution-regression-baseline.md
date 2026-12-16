# Phase 01 — Refactor Constitution & Regression Baseline

**Allowed intentional product change: NONE.**

## Objective
Convert v1.5.2 into an explicit golden-master baseline before structural changes begin.

## In scope
- Inventory all routes, workspaces, tabs, major sections, KPIs, charts, tables, dialogs, filters, reports, exports, launch modes, and saved-state behaviours.
- Add characterization tests where current behaviour is not adequately protected.
- Establish representative screenshot/image baselines where stable.
- Establish deterministic chart/figure payload snapshots where practical.
- Record known nondeterminism and existing defects without fixing them.

## Out of scope
- Any refactor.
- Any UI cleanup.
- Any bug fix unless required to make the baseline testable and separately approved.

## Deliverables
- Golden-master inventory.
- Regression matrix mapping user-visible behaviour to automated/manual evidence.
- Baseline snapshots/fixtures as appropriate.
- List of accepted nondeterministic outputs.

## Acceptance criteria
- [ ] All nine workspaces inventoried.
- [ ] Existing tabs and navigation documented.
- [ ] Representative chart/KPI/table output protected.
- [ ] Reports and export formats inventoried.
- [ ] Runtime/profile/state behaviour inventoried.
- [ ] Existing test suite passes unchanged.
- [ ] No intentional product change.
