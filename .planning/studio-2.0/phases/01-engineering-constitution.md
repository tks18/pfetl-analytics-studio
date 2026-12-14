# Phase 01 — Engineering Constitution

## Objective

Establish the enforceable engineering constitution for Studio 2.0 before structural migration begins.

This phase does not redesign product functionality. It turns the programme principles in the anchor README into repository-level engineering rules that later phases must follow.

## Dependencies

None beyond the Studio 1.2.4 baseline and the programme README.

## Current-state baseline

Studio already contains strong quality tooling and package ownership comments, but standards are distributed across Ruff, Mypy, Pyright, Pylint, module docstrings and convention.

Known issues include:

- structural Pylint suppressions in oversized modules,
- dynamic typing used beyond unavoidable library boundaries,
- inconsistent use of `Any`, `cast()` and suppressions,
- no machine-enforced dependency-direction tests,
- no explicit programme-wide definition of acceptable suppression,
- no explicit visual/performance quality policy.

## Target state

Create one authoritative engineering-standard module/document set that defines:

- dependency direction,
- package ownership,
- SOLID/SRP/DRY/KISS/YAGNI expectations,
- typing policy,
- suppression policy,
- naming rules,
- module-size guidance,
- documentation standards,
- exception-handling policy,
- testing taxonomy,
- quality-gate expectations,
- definition of done for structural migrations.

The constitution must be referenced by every later phase rather than duplicated.

## In scope

- repository engineering standards,
- allowed/forbidden dependency directions,
- typing-debt policy,
- suppression classification,
- documentation ownership convention,
- module/file naming guidance,
- public API/export policy,
- test-layer definitions,
- migration safety principles,
- information-preservation rule,
- Core read-only invariant.

## Out of scope

- moving production modules,
- redesigning pages,
- changing analytics,
- adding new chart types,
- changing Core schemas.

## Required rules

### Dependency rules

At minimum:

- `data` may not import analytics, visualization or presentation.
- `semantic` may not import presentation or open external stores.
- `analytics` may not import NiceGUI/presentation.
- visualization contracts/builders may not open databases.
- presentation may consume application, analytics, semantic and visualization APIs but not raw data readers.
- reports may consume analytics/semantic/visualization but may not directly recalculate Core financial truth.

### Typing rules

Internal code must not use `Any` merely to satisfy checkers. Remaining `Any` must be localized to documented external/dynamic boundaries.

Internal `type: ignore`, `pyright: ignore` and structural Pylint disables are considered defects unless a phase explicitly documents a justified external limitation.

### Documentation rules

Package/module ownership must be clear. Public contracts require NumPy-style docstrings. Comments explain non-obvious reasoning and semantics.

### Migration rules

Refactor phases default to behaviour preservation. Functional/analytical changes are introduced only by phases that explicitly own them.

## Expected files

Phase implementation may introduce a repository engineering-standard document under the Studio 2.0 planning area and supporting quality-test fixtures later consumed by Phase 03.

Do not create duplicate standards in multiple folders.

## Testing

This phase is documentation/governance-heavy. Tests are limited to verifying any added static configuration or standards parser if one is introduced.

## Acceptance criteria

- one authoritative engineering constitution exists,
- dependency rules are explicit,
- type/suppression policy is explicit,
- documentation policy is explicit,
- migration safety rules are explicit,
- later phase documents can reference these rules without redefining them,
- no production behaviour changes.

## Non-goals

This phase must not become a generic software-engineering handbook. Rules must be specific to PFETL Analytics Studio and directly enforceable by later phases.
