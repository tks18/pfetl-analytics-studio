# Phase 03 — Quality, Typing & Documentation Baseline

**Allowed intentional product change: NONE.**

## Objective
Measure the current quality surface and create enforceable non-regression rules.

## In scope
- Inventory explicit Any, casts, type/pyright ignores, noqa, and local Pylint disables.
- Classify suppressions as framework boundary, tool limitation, programme-owned, or legacy-accepted.
- Inventory public API documentation and package ownership documentation.
- Inventory module/function/class complexity hotspots.
- Add lightweight automated audits where they create durable value.

## Rules
- New unclassified typing/lint debt is prohibited.
- Framework-boundary Any must be narrowed before entering internal contracts.
- Programme-owned debt receives an owning phase.

## Acceptance criteria
- [ ] Typing/suppression baseline exists.
- [ ] Structural hotspots are recorded.
- [ ] Documentation gaps are recorded.
- [ ] Every programme-owned debt category has a future owner.
- [ ] Quality gate remains green.
- [ ] No product behaviour changes.
