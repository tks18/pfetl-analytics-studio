# Phase 06 — Semantic Structural Refactor

**Allowed intentional product change: NONE.**

## Objective
Decompose semantic registries and period/filter logic into clear ownership units while preserving semantic identity.

## Scope
- datasets;
- metrics;
- guided metrics;
- periods;
- filters.

## Hard invariants
- Same dataset IDs.
- Same metric IDs and definitions.
- Same aggregation rules.
- Same period resolution.
- Same filter availability and mapping.
- Same labels/formats/status semantics.

## Verification
Use deterministic registry snapshots and representative period/filter tests.

## Acceptance criteria
- [ ] Registry contents match v1.5.2.
- [ ] Period resolution parity is proven.
- [ ] Filter semantics are unchanged.
- [ ] Semantic package ownership is documented.
- [ ] No visual or analytical change.
