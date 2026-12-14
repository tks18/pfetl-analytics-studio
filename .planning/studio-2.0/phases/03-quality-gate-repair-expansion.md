# Phase 03 - Quality Gate Repair & Expansion

Status: **Implementation specification**  
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**  
Batch: **1 - Engineering foundations**  
Depends on: **Phase 02**  
Produces enforcement consumed by: **Phases 04-48**

## 1. Objective

Turn the current quality tooling into a complete, Studio-specific enforcement system that detects not only syntax and type errors, but also documentation failures, architecture violations, checker-gaming, and new structural debt.

This phase must make it materially harder to accidentally reintroduce the problems identified during archaeology.

## 2. Baseline

Studio already has:

- `ruff.toml`,
- `mypy.ini`,
- `pyrightconfig.json`,
- `.pylintrc`,
- `pytest`,
- `scripts/quality_gate.py`,
- `scripts/audit_documentation.py`.

Known baseline defects:

1. `scripts/audit_documentation.py` targets `src/personal_finance_etl` rather than `src/pfetl_analytics_studio`.
2. There is no architecture dependency audit.
3. There is no typing-debt audit.
4. Structural Pylint suppressions are used in oversized modules.
5. Quality success can coexist with broad `Any`, `cast()`, and suppressions.
6. Visual regression and performance regression are not represented in the quality model.
7. There is no machine-readable inventory of approved suppressions.

## 3. Target quality gate model

The quality system must expose two tiers:

### 3.1 Fast tier

Intended for pre-commit/local iteration:

1. Ruff check
2. Ruff format check
3. Mypy
4. documentation audit in public-interface mode
5. architecture import audit
6. typing-debt incremental audit

### 3.2 Full tier

Intended for pre-push/CI:

1. all fast checks
2. Pyright strict
3. Pylint
4. Pytest
5. documentation strict mode where configured
6. architecture audit
7. typing-debt audit
8. visual regression gate once Phase 16/17 activates it
9. performance/query-budget gate once Phase 18 activates it

The full gate must fail if any mandatory engine fails.

## 4. Documentation auditor repair

### 4.1 Correct source root

Change:

```python
SRC_ROOT = ... / "src" / "personal_finance_etl"
```

to:

```python
SRC_ROOT = ... / "src" / "pfetl_analytics_studio"
```

### 4.2 Correct user-facing text

All help text and report headers must refer to Studio, not Core.

### 4.3 Documentation convention split

Documentation enforcement must mirror PFETL Core:

- Ruff/pydocstyle enforces **NumPy-style docstring convention**.
- D417 enforces documented parameters where applicable.
- The AST documentation auditor enforces presence of module/class/function/method/property documentation.
- The AST documentation auditor enforces the package ownership contract by requiring both `Owns` and `Does not own` in package `__init__.py` docstrings.

Keep Studio's documentation convention aligned with PFETL Core's NumPy pydocstyle configuration.

### 4.4 Required AST checks

The auditor must continue to detect:

- missing module docstrings,
- missing package ownership contracts,
- missing public class docstrings,
- missing public function/method docstrings,
- missing property docs where required.

For package ownership, the accepted form is the same Core convention:

```text
Owns
----
...

Does not own
-------------
...
```

### 4.5 Strict mode

Strict mode may additionally inspect private helpers.

Do not require verbose documentation for trivial private helpers solely to satisfy a counter. The implementation should support a pragmatic strict policy.

## 5. Architecture dependency audit

### 5.1 Required implementation style

Use either:

- a small AST/import graph implementation under `scripts/`, or
- a lightweight dependency library if it introduces minimal dependency cost.

Prefer the local AST approach unless a library provides clear value.

### 5.2 Required rules

At minimum enforce:

```text
data !-> presentation
data !-> analytics service layer
data !-> NiceGUI

semantic !-> presentation
semantic !-> NiceGUI
semantic !-> runtime

analytics !-> presentation
analytics !-> NiceGUI
analytics !-> runtime UI

visualization !-> data concrete readers
visualization !-> persistence
visualization !-> NiceGUI

persistence !-> presentation
persistence !-> visualization

presentation !-> data concrete readers
```

### 5.3 Allowed imports

The audit must support explicit allowed lower-level shared contracts.

Do not create false positives for:

- standard library,
- third-party libraries,
- `typing`,
- shared type aliases.

### 5.4 Test fixtures

Create miniature good/bad package fixtures or AST snippets so the audit itself is unit tested.

## 6. Typing-debt audit

### 6.1 Debt tokens to detect

The audit must detect:

- `typing.Any`,
- imported `Any`,
- annotations containing `Any`,
- `cast(...)`,
- `# type: ignore`,
- `# pyright: ignore`,
- `# pylint: disable`,
- `# noqa`.

### 6.2 Classification

Each finding must be classified as:

- approved external boundary,
- approved framework boundary,
- legacy debt,
- prohibited new debt.

### 6.3 Baseline strategy

Do not fail the first run simply because 1.2.4 has existing debt.

Create a baseline manifest containing:

- file,
- line or stable fingerprint,
- debt kind,
- checker code where relevant,
- category,
- owner/removal phase,
- justification.

Example:

```text
reports/exporters.py
type-ignore[import-untyped]
Category A
Reason: reportlab lacks usable typing
Removal: none until upstream typing exists
```

Example prohibited:

```text
pages/household.py
type-ignore[arg-type]
Category C
Removal owner: Household structural migration
```

### 6.4 Incremental enforcement

After baseline creation:

- existing approved debt may remain,
- existing legacy debt may remain until its owner phase,
- any new unapproved debt fails the gate,
- a moved legacy finding must not silently reset its status.

## 7. Pylint policy

### 7.1 Do not weaken global thresholds

Do not increase:

- max-module-lines,
- max-statements,
- max-branches,
- max-locals,

simply to make current modules pass.

### 7.2 Structural suppressions

Track current suppressions such as:

- `too-many-lines`,
- `too-many-statements`.

Assign each to a future structural migration phase.

### 7.3 Third-party/intentional suppressions

Keep only when the behaviour is intentional and documented.

## 8. Ruff policy

Retain:

- E,
- F,
- I,
- UP,
- B,
- D,
- D417.

Do not weaken docstring enforcement.

Tests may remain exempt from docstrings where names are sufficiently descriptive.

## 9. Mypy policy

Retain strict mode.

Required:

- `warn_return_any = True`,
- `disallow_untyped_defs = True`,
- strict optional behaviour,
- src + tests coverage.

Do not solve failures by broad `ignore_missing_imports = True`.

Third-party import limitations must be localized.

## 10. Pyright policy

Retain strict mode.

No broad package ignore should be introduced for Studio source.

If a third-party framework is difficult to type, isolate it behind an adapter rather than exclude an entire Studio package.

## 11. Quality gate output

`scripts/quality_gate.py` must produce:

- engine name,
- tier,
- duration,
- status,
- issue count,
- normalized issues where possible.

Add architecture and typing-debt results to the same summary.

JSON/CSV export should include the added engines.

## 12. Exit-code semantics

- zero only if all mandatory checks pass,
- non-zero if any mandatory check fails,
- optional future visual/performance checks may be marked "not activated" before their owning phase, never falsely marked "pass".

## 13. CI integration

If GitHub Actions exists, ensure full gate is invoked there.

If CI calls individual tools instead of `quality_gate.py`, update CI to avoid divergent local/CI behaviour.

The local full gate and CI must represent the same policy.

## 14. Tests to add

### Documentation audit tests

- correct Studio source root,
- detects missing module docstring,
- detects missing package ownership contract,
- accepts compliant module.

### Architecture audit tests

- allowed import passes,
- forbidden data -> presentation fails,
- forbidden analytics -> NiceGUI fails,
- presentation -> analytics passes,
- reports -> visualization passes.

### Typing-debt audit tests

- detects `Any`,
- detects `type: ignore`,
- detects Pyright ignore,
- detects Pylint disable,
- detects noqa,
- recognizes approved boundary entry,
- fails on new unapproved entry.

### Quality gate orchestration tests

- mandatory engine failure propagates non-zero,
- JSON output includes new engines,
- disabled future engine is reported as inactive rather than passing.

## 15. File plan

Expected modifications/additions:

```text
scripts/audit_documentation.py
scripts/quality_gate.py
scripts/audit_architecture.py
scripts/audit_typing_debt.py
.planning/studio-2.0/typing-debt-baseline.*
tests/quality/
pyproject.toml               # only if task wiring/deps required
poe_tasks.toml or equivalent # if repository uses it
.github/workflows/*          # if CI needs alignment
```

Use actual repository task-file naming discovered at implementation time.

## 16. Migration safety

This phase must not alter application runtime behaviour.

Only quality tooling, tests, and configuration may change.

If quality tools reveal pre-existing failures, classify them rather than opportunistically refactoring unrelated production code.

## 17. Performance

Audits must remain fast enough for regular local use.

Targets:

- architecture audit: seconds, not minutes,
- typing-debt audit: seconds,
- fast gate remains suitable for pre-commit workflow.

## 18. Acceptance criteria

- [x] documentation auditor targets Studio source;
- [x] documentation auditor user-facing text references Studio;
- [x] architecture audit exists;
- [x] architecture audit has tests;
- [x] typing-debt audit exists;
- [x] typing debt is classified, not merely counted;
- [x] baseline manifest exists;
- [x] new unapproved debt fails;
- [x] current structural suppressions have removal owners;
- [x] Mypy remains strict;
- [x] Pyright remains strict;
- [x] Pylint thresholds are not weakened;
- [x] full quality gate includes new audits;
- [x] local and CI policy are aligned;
- [x] no production behaviour changed.

## 19. Completion evidence

The phase PR must include:

- sample quality-gate output,
- sample architecture violation caught,
- sample typing-debt violation caught,
- baseline debt summary by category,
- confirmation that the documentation auditor scans `src/pfetl_analytics_studio`.

## 20. Non-goals

Do not eliminate all legacy debt in this phase.

This phase builds the guard rails. Later phases drive through them.
