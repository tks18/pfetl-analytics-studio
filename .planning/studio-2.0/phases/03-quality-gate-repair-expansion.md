# Phase 03 — Quality Gate Repair & Expansion

## Objective

Repair current quality-tooling defects and establish enforceable Studio 2.0 quality gates before large-scale refactoring.

## Dependencies

Phases 01–02.

## Current-state baseline

Studio already uses:

- Ruff,
- Ruff format,
- Mypy strict,
- Pyright strict,
- Pylint,
- Pytest,
- an AST documentation auditor.

However:

- the documentation auditor currently targets `src/personal_finance_etl` instead of `src/pfetl_analytics_studio`,
- structural Pylint suppressions exist in oversized modules,
- no architecture dependency gate exists,
- no typing-debt gate exists,
- no visual-regression gate exists,
- no explicit performance/query-budget gate exists.

## Target state

The repository must have a coherent quality pipeline that detects both syntax/type defects and architectural degradation.

## Required implementation

### Documentation auditor repair

Correct the source root to `src/pfetl_analytics_studio`.

Retain NumPy-style public documentation checks and package ownership checks. Ensure the command fails deterministically when violations exist.

### Quality gate integration

The unified quality gate must include, at minimum:

1. Ruff check
2. Ruff format check
3. Mypy
4. Pyright
5. Pylint
6. Pytest
7. documentation audit
8. architecture-boundary audit
9. typing-debt audit

Visual/performance gates may initially be placeholders/interfaces here and become fully active in later owning phases.

### Architecture audit

Introduce an AST/import-graph test or lightweight dependency checker that can enforce Phase 01 rules.

The mechanism must be local-first and deterministic.

### Typing-debt audit

Add a static audit capable of identifying at minimum:

- `Any`,
- `type: ignore`,
- `pyright: ignore`,
- `pylint: disable`,
- `noqa`,
- `cast()`.

The audit must support allowlisting justified third-party boundary locations. It must distinguish approved boundary exceptions from internal debt.

Initially it may establish a baseline rather than fail on every legacy occurrence, but it must fail on unapproved new debt.

### Structural lint policy

Do not globally weaken Pylint limits merely to make existing files pass. Existing exceptions may remain temporarily only when tracked to a later migration phase.

## Tests

- test documentation audit against known good/bad fixture,
- test architecture audit with allowed and forbidden imports,
- test typing-debt audit classification,
- test quality-gate orchestration failure propagation.

## Acceptance criteria

- documentation auditor points to Studio,
- full quality gate invokes documentation audit,
- architecture gate exists,
- typing-debt gate exists,
- new unapproved type/suppression debt is blocked,
- existing debt is baselined and attributable to future phases,
- no production analytics/UI behaviour changes.

## Non-goals

Do not attempt repository-wide suppression removal here. This phase builds the enforcement machinery; domain migrations remove the debt they touch.
