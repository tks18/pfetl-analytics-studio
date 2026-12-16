# Engineering Standards

## Objective

Apply PFETL Core-quality engineering discipline to Analytics Studio while keeping Studio appropriately simple for a local, single-user analytical application.

## Design principles

### SOLID
Apply SOLID where it clarifies ownership and substitution. Do not introduce interfaces solely to satisfy terminology.

### DRY
Remove duplicated knowledge, not merely duplicated syntax. Similar code with different domain ownership may remain separate.

### SRP
A module should have one coherent reason to change. A domain may contain multiple modules when responsibilities are independently meaningful.

### KISS
Prefer explicit code and straightforward composition over framework-building.

### YAGNI
Every abstraction must correspond to an existing requirement or repeated concept. No speculative platform architecture.

## Module and package rules

- Package names: lowercase nouns representing stable responsibilities.
- Module names: lowercase nouns or clear responsibility phrases.
- Avoid `manager.py`, `helpers.py`, `utils.py`, `common.py` unless scope is genuinely bounded and documented.
- Avoid files created only to satisfy arbitrary line-count targets.
- Prefer domain subpackages when several modules share one bounded analytical responsibility.
- Keep public package APIs deliberate via `__all__` where useful.
- Avoid broad re-export chains that hide ownership.

## Documentation standard

Use NumPy-style docstrings consistent with PFETL Core.

Architecture-significant packages and modules should document:

`Owns`
- responsibilities implemented here.

`Does not own`
- adjacent responsibilities explicitly owned elsewhere.

Public classes and functions require useful docstrings. Comments should explain **why**, invariants, or non-obvious constraints, not narrate obvious syntax.

## Typing standard

Mypy and Pyright remain strict.

Use precise contracts for stable internal concepts:

- dataclasses;
- Pydantic models where validation is required;
- TypedDict for stable dictionary serialization shapes;
- Protocol for behavioural boundaries;
- StrEnum/Enum for stable categorical identifiers;
- explicit unions for optional/variant values.

### Any policy

`Any` is acceptable only when:

1. an external framework genuinely supplies an untyped/dynamic value; and
2. it is immediately narrowed or adapted at the boundary.

Internal business, semantic, analytics, persistence, and cross-package contracts should not use `Any` when the shape is knowable.

### Suppression policy

Every `type: ignore`, `pyright: ignore`, `noqa`, or local Pylint disable must be classified as:

- external/framework boundary;
- unavoidable tool false positive;
- temporary programme-owned debt.

Programme-owned suppressions must have an owning phase and must not silently increase.

## Compatibility strategy

During migrations, compatibility facades or import re-exports may be used when they reduce blast radius.

They must:

- delegate, not duplicate logic;
- preserve signatures;
- be clearly documented as transitional;
- have an explicit removal owner.

## Refactor mechanics

Preferred order:

1. add characterization tests;
2. extract types/contracts if already implicit;
3. move or split code mechanically;
4. preserve imports through compatibility seams if needed;
5. run focused parity tests;
6. migrate callers;
7. remove obsolete seam;
8. run full quality gate.

Do not mix structural relocation with analytical rewriting.

## Definition of better architecture

The refactor is successful when a maintainer can answer quickly:

- Where does this responsibility live?
- Which module owns this concept?
- What can this package depend on?
- What is the typed shape crossing the boundary?
- Which tests prove this behaviour?
- What must not change when this module changes?

Architectural sophistication that does not improve those answers is out of scope.
