# Phase 07 — Analytics Domain Modularization

**Allowed intentional product change: NONE.**

## Objective
Turn large flat analytics modules into coherent domain packages without changing analytical results.

## Domains
- overview;
- household;
- wealth;
- investments;
- tax;
- FIRE;
- operations;
- explorer.

## Decomposition rule
Create modules only for stable analytical responsibilities already present, e.g. income, expense, budget, cashflow, transactions, allocation, performance, lots, evidence, reconciliation.

## Hard invariants
For identical context:
- same queries and parameters;
- same rows and ordering;
- same DTO/model values;
- same null semantics;
- same KPI values;
- same drill membership;
- no reimplementation of PFETL Core calculations.

## Acceptance criteria
- [ ] Domain ownership is clearer than baseline.
- [ ] Large query/service modules are split only where responsibility warrants.
- [ ] Analytics parity tests pass.
- [ ] Core remains source of financial truth.
- [ ] No new analytics are introduced.
