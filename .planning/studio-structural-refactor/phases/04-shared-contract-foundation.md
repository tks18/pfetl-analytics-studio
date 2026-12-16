# Phase 04 — Shared Contract Foundation

**Allowed intentional product change: NONE.**

## Objective
Replace repeated implicit cross-boundary shapes with precise, minimal typed contracts.

## Candidate scope
Only create contracts proven by current usage, such as:
- JSON-safe scalar/object/value shapes;
- tabular scalar/row shapes;
- stable identifiers;
- callback/protocol boundaries;
- query result contracts;
- typed saved-state payloads where current shapes are implicit.

## Non-goals
- No generic application framework.
- No visualization DSL.
- No speculative interfaces.
- No contract created for a single implementation unless it protects a real boundary.

## Migration strategy
Add contract → adapt existing boundary → prove parity → migrate callers → remove redundant aliases.

## Acceptance criteria
- [ ] Shared contracts correspond to existing concepts.
- [ ] Internal Any is reduced where shape is knowable.
- [ ] External dynamic values are narrowed at boundaries.
- [ ] No new abstraction changes runtime behaviour.
- [ ] Full quality/regression baseline passes.
- [ ] Gate A evidence is ready.
