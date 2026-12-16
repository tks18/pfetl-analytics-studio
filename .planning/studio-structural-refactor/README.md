# PFETL Analytics Studio Structural Refactor Programme

Baseline: **v1.5.2**  
Branch: `studio-structural-refactor-programme`  
Programme type: **Internal structural refactor only**

## Mission

Reorganize PFETL Analytics Studio into a maintainable, strongly typed, clearly owned codebase without changing the product experienced by the user.

The programme improves code quality, architecture, modularity, documentation, typing discipline, and long-term maintainability. It does **not** redesign Analytics Studio.

## Golden-master invariant

PFETL Analytics Studio v1.5.2 is the behavioural and visual golden master.

The refactored application must preserve:

- analytical outputs and null semantics;
- SQL meaning, query parameters, ordering, and filtering semantics;
- KPI definitions and values;
- chart type, Plotly traces, layout, titles, labels, tooltips, colours, sizing, and ordering;
- page, workspace, tab, navigation, and drill structure;
- filters, dialogs, saved-state behaviour, and interactions;
- report templates, report content, and export behaviour;
- runtime, launcher, tray, server, and profile behaviour;
- Core integration and read-only guarantees.

**Allowed intentional product change: NONE.**

If a user can visually or functionally distinguish the refactored application from v1.5.2, the change is a regression unless explicitly classified as a defect fix outside this programme.

## Why this programme exists

Studio has grown into a feature-rich application while retaining a shallow package structure. Large modules now combine several valid responsibilities within broad `analytics/`, `pages/`, `ui/`, `semantic/`, `data/`, and root modules.

The problem is not insufficient functionality. The problem is concentrated implementation complexity.

The target is the engineering quality demonstrated by PFETL Core v12.3.5:

- explicit ownership boundaries;
- coherent package decomposition;
- typed contracts for stable concepts;
- minimal internal `Any`;
- documented public APIs;
- understandable module and file naming;
- strict quality gates;
- small enough units to maintain safely.

Studio will adopt those engineering principles without copying Core architecture mechanically.

## Non-goals

This programme does not:

- add analytics;
- add KPIs;
- add charts;
- change chart families;
- introduce a visualization DSL;
- introduce a new component framework;
- redesign loading behaviour;
- redesign state or interactions;
- redesign reports;
- alter Core schemas;
- reimplement financial logic;
- introduce abstractions without an existing responsibility to own;
- optimize for hypothetical multi-user or enterprise deployment.

## Programme principles

1. **Preserve first.** Behavioural parity outranks architectural elegance.
2. **Move before rewrite.** Prefer extraction and relocation over semantic change.
3. **Split by responsibility, not line count.**
4. **Contracts describe existing concepts.** Do not invent abstractions speculatively.
5. **Boundary `Any` may be legitimate. Internal `Any` requires justification.**
6. **Compatibility seams are temporary and explicit.**
7. **One structural concern at a time.**
8. **Every phase is independently reversible.**
9. **Tests prove equivalence, not merely successful execution.**
10. **YAGNI applies to the refactor itself.**

## Programme phases

| Phase | Name |
|---|---|
| 01 | Refactor Constitution & Regression Baseline |
| 02 | Target Package Architecture & Ownership Map |
| 03 | Quality, Typing & Documentation Baseline |
| 04 | Shared Contract Foundation |
| 05 | Data & Catalog Structural Refactor |
| 06 | Semantic Structural Refactor |
| 07 | Analytics Domain Modularization |
| 08 | UI & Visualization Structural Refactor |
| 09 | Page & Workspace Structural Refactor |
| 10 | State, Application Shell & Runtime Refactor |
| 11 | Reports & Export Structural Refactor |
| 12 | Final Convergence, Regression Certification & Freeze |

## Gates

### Gate A — Foundation
After Phase 04.

Requires regression baseline, target architecture, debt baseline, typed-contract policy, and zero product change.

### Gate B — Structural Migration
After Phase 09.

Requires Data, Semantic, Analytics, UI/Charts, and Pages to be migrated with behavioural and visual parity.

### Gate C — Final Certification
After Phase 12.

Requires full quality gate, regression certification, documented ownership, resolved programme-owned debt, and a freeze recommendation.

## Phase document contract

Every implementation phase must define:

1. objective;
2. current ownership;
3. problems being corrected;
4. in-scope work;
5. explicit non-goals;
6. target structure;
7. compatibility strategy;
8. typing changes;
9. documentation changes;
10. migration sequence;
11. regression checks;
12. tests;
13. acceptance criteria;
14. completion evidence.

Every phase must state:

> **Allowed intentional product change: NONE.**

## Programme stop condition

This programme ends when Studio is easier to maintain while still behaving and rendering as v1.5.2.

It must not roll directly into analytics or UX development. Any future product enhancement belongs to a separate programme with separate objectives and acceptance criteria.
