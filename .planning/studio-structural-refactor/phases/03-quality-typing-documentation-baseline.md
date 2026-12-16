# Phase 03 — Quality, Typing & Documentation Baseline

**Allowed intentional product change:** **NONE**  
**Depends on:** Phases 01–02  
**Gate contribution:** Gate A

## 1. Objective

Turn the current green quality gate into a measurable architecture-quality baseline.

Studio already runs strict Mypy, strict Pyright, Ruff, NumPy docstrings, Pylint, and Pytest. This phase does not "add strict typing". It identifies where explicit dynamic types, suppressions, long modules, or undocumented ownership remain despite passing tools.

## 2. Existing quality configuration to preserve

### Mypy
Current `mypy.ini` includes:

- `strict = True`;
- `warn_return_any = True`;
- `disallow_untyped_defs = True`;
- `strict_optional = True`;
- source + tests scope.

### Pyright
Current `pyrightconfig.json` includes:

- `typeCheckingMode = strict`;
- strict list/dict/set inference;
- missing imports = error;
- unused imports/variables = error.

### Ruff
Current rules include:

- E, F, I, UP, B, D;
- D417;
- NumPy docstring convention.

### Pylint
Current config is broadly aligned with PFETL Core but allows generous complexity and suppresses several design rules globally.

Therefore tool success cannot be treated as proof of good modularity.

## 3. Debt inventory requirements

Scan production source for:

- explicit `Any`;
- `dict[str, Any]`;
- `list[Any]`;
- `Sequence[Any]`;
- `Callable[..., Any]`;
- `cast(...)`;
- `# type: ignore`;
- `# pyright: ignore`;
- `# noqa`;
- `# pylint: disable`;
- broad `object` used where a stable union exists;
- runtime type narrowing repeated across modules.

The audit must distinguish token occurrence from actual debt. Importing `Any` is not itself a defect.

## 4. Known concrete examples

Examples observed during archaeology:

### `app.py`
Imports `Any` and uses callback/dialog boundaries. Determine which uses are genuine NiceGUI boundaries and which can be narrowed.

### `state.py`
`SavedViewDefinition` includes:

- `query_spec: dict[str, Any] | None`;
- `period_override: dict[str, Any] | None`;
- `filter_override: dict[str, Any] | None`.

These cross persistence boundaries and should be evaluated for typed JSON contracts.

### `semantic/periods.py`
`CalendarQueryPort` currently uses:

- `Sequence[Any] | dict[str, Any]`;
- `dict[str, Any] | None`;
- `list[dict[str, Any]]`.

This is a likely Phase 04 contract target.

### `pages/operations.py`
Contains a local `# pylint: disable=too-many-lines`. The correct remedy is Phase 09 decomposition, not simply deleting the suppression.

## 5. Suppression classification

Every local suppression must be assigned one category:

### A. External/framework boundary
Example: NiceGUI callback payload with incomplete typing.

May remain when:
- upstream shape is genuinely dynamic;
- local adapter narrows immediately;
- rationale is documented.

### B. Third-party typing deficiency
Example: library without complete stubs.

May remain at the smallest possible boundary.

### C. Programme-owned structural debt
Example: too-many-lines on an oversized page.

Must be assigned to a specific future phase.

### D. Tool false positive
Must include concrete rationale.

### E. Unjustified
Must be removed in owning phase.

## 6. Documentation baseline

Inventory:

- package `__init__.py` ownership docs;
- architecture-significant module docstrings;
- public classes;
- public functions;
- public methods where meaningful;
- stale or vague docstrings.

PFETL Core's `Owns / Does not own` convention is the reference.

Do not require verbose docstrings for trivial private helpers unless they encode important invariants.

## 7. Structural complexity baseline

Record:

- line count by module;
- public class/function count;
- import fan-in/fan-out if practical;
- obvious cyclic import risk;
- number of responsibilities per hotspot;
- local Pylint disables;
- direct NiceGUI imports outside presentation;
- direct concrete reader imports inside presentation/pages;
- direct persistence access from page code.

The point is to establish ownership pressure, not to optimize arbitrary complexity scores.

## 8. Audit tooling

Reintroduce or adapt lightweight audit scripts only if they remain useful after the programme.

Recommended durable checks:

- documentation ownership audit;
- architecture import-boundary audit;
- typing/suppression debt non-regression audit.

Avoid programme-specific machinery that becomes dead code after Phase 12.

## 9. Baseline output format

Prefer a machine-readable JSON baseline plus a human summary.

Each item should include:

- file;
- line;
- debt kind;
- classification;
- owner phase;
- rationale;
- expected end state.

## 10. Non-goals

- Do not remove all Any mechanically.
- Do not make Pylint configuration maximally strict.
- Do not fix third-party typing globally.
- Do not rewrite business logic.
- Do not change public behaviour.

## 11. Acceptance criteria

- [ ] Explicit dynamic typing is inventoried and classified.
- [ ] Every local suppression is classified.
- [ ] Programme-owned debt has an owner phase.
- [ ] Documentation gaps are inventoried.
- [ ] Structural hotspots are quantified.
- [ ] Architecture boundary candidates are recorded.
- [ ] Baseline can detect newly introduced prohibited debt.
- [ ] Existing quality gate remains green.
- [ ] No product change.

## 12. Completion evidence

Record:

- baseline counts by debt kind;
- baseline JSON path;
- audit commands;
- owner-phase summary;
- approved boundary exceptions;
- current full quality-gate result.
