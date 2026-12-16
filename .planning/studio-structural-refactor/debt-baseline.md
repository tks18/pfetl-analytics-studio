# Quality, Typing, and Structural Debt Baseline

## Purpose

Establish measurable debt before structural migration so the programme reduces debt rather than redistributing or hiding it.

Phase 03 owns the authoritative generated baseline.

## Categories to inventory

### Structural
- oversized modules;
- oversized functions/classes;
- mixed responsibilities;
- flat domain packages;
- cross-package import coupling;
- cyclic imports;
- broad root modules;
- duplicate knowledge.

### Typing
- explicit `Any`;
- `cast(...)`;
- `type: ignore`;
- `pyright: ignore`;
- untyped third-party boundaries;
- generic `dict[str, Any]` / `list[Any]` crossing internal boundaries.

### Lint suppressions
- local `pylint: disable`;
- `noqa`;
- configuration-wide disabled checks that may mask structural debt.

### Documentation
- missing public docstrings;
- package/module ownership not stated;
- ambiguous responsibility documentation;
- stale docstrings after moves.

## Classification

Each debt item should be classified:

- **Boundary-approved** — required at external framework/library edge.
- **Programme-owned** — should be removed by a named structural phase.
- **Legacy-accepted** — real debt but outside this programme; must not increase.
- **False positive/tool limitation** — documented with rationale.

## Rule

A green quality gate is necessary but insufficient.

The programme measures whether internal contracts and ownership improve, not merely whether tools return exit code zero.
