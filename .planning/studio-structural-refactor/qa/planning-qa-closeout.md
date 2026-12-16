# Structural Refactor Programme — Planning QA Closeout

**Repository:** `tks18/pfetl-analytics-studio`  
**Product baseline:** `v1.5.2`  
**Planning branch:** `studio-structural-refactor-programme`  
**QA scope:** planning completeness, code grounding, internal consistency, implementation safety, over-engineering risk, and regression-control adequacy.

## 1. Executive decision

# PASS — PLANNING READY FOR IMPLEMENTATION

The Structural Refactor Programme is sufficiently grounded and internally consistent to begin Phase 01 implementation.

There are **zero open planning blockers**.

This certification does not authorize implementation to skip Phase 01 characterization. The golden-master evidence created in Phase 01 remains a mandatory prerequisite for structural production changes.

## 2. QA method

The planning pack was reviewed against the actual `v1.5.2` repository, including:

- all 113 source Python files;
- current package tree;
- major source hotspots;
- current domain/service/query modules;
- current page/workspace modules;
- current chart modules;
- persistence/application/runtime modules;
- report/export modules;
- semantic/data boundaries;
- current strict quality configuration;
- PFETL Core v12.3.5 engineering patterns used as a quality reference.

QA also checked:

- phase dependencies;
- gate placement;
- target-package consistency;
- source→target ownership coverage;
- prohibited architecture;
- regression requirements;
- completion-evidence requirements;
- contradictions between anchor and phase docs.

## 3. Planning defects found and resolved

### QA-01 — Initial phase specifications were too generic

**Severity:** High  
**Status:** RESOLVED

The initial planning draft expressed programme philosophy but did not contain enough v1.5.2 archaeology to drive implementation safely.

Resolution:

- added `archaeology-snapshot.md`;
- added `module-migration-map.md`;
- rewrote all 12 phases with current files, functions, responsibilities, target ownership, invariants, migration order, tests, and acceptance criteria;
- expanded anchor README with concrete module hotspots and programme boundaries.

No generic first-pass phase text should be treated as authoritative over the revised documents.

### QA-02 — Source migration map did not satisfy its own 113-file criterion

**Severity:** High  
**Status:** RESOLVED

Phase 02 required every production source file to receive an explicit target disposition, but the initial migration map only explicitly covered 78 files. Thirty-five files were implied by package/category rather than enumerated.

Resolution:

- added an exhaustive source-disposition appendix;
- explicitly classified all package roots, analytics modules, data modules, semantic modules, pages, UI/chart modules, report core modules, and every report template.

Verified reconciliation:

```text
v1.5.2 source Python files:       113
explicitly dispositioned files:   113
missing dispositions:               0
```

### QA-03 — Analytics migration order contradicted the anchor README

**Severity:** Medium  
**Status:** RESOLVED

The README described Overview/Household/Investments/Operations as being handled "first", while Phase 07 deliberately uses a lower-risk migration sequence beginning with FIRE/Wealth/Tax before larger domains.

Resolution:

- anchor wording now states that all domains migrate in risk-managed order;
- Household, Investments, Operations, and Overview are identified as the largest decompositions, not the first implementation sequence.

Phase 07 is authoritative for implementation order.

### QA-04 — Target architecture wording implied a new report/chart abstraction

**Severity:** Medium  
**Status:** RESOLVED

The target architecture initially said reports may consume "presentation-neutral chart outputs", which could be interpreted as requiring a new chart contract or FigureSpec-like layer.

That would directly conflict with the programme's anti-goals.

Resolution:

- target architecture now states that Reports may reuse the existing chart builders required by current report behaviour;
- explicitly states that no new presentation-neutral chart contract is required.

### QA-05 — Completion-evidence contract was inconsistent

**Severity:** Medium  
**Status:** RESOLVED

The anchor states that every phase must define completion evidence. Phases 04–12 initially lacked an explicit completion-evidence section.

Resolution:

Every phase now records concrete completion evidence appropriate to its scope, including:

- implementation commit SHA;
- focused/full test result;
- parity evidence;
- typing-debt delta where applicable;
- compatibility seams retained/removed;
- gate certification where applicable.

### QA-06 — Risk of reproducing Studio 2.0 architecture inflation

**Severity:** Critical programme risk  
**Status:** MITIGATED BY DESIGN

The previous programme introduced multiple new architectural concepts simultaneously.

The new programme explicitly forbids:

- visualization DSL/FigureSpec architecture;
- Plotly adapter architecture;
- new interaction framework;
- new design system;
- loading/query orchestration redesign;
- command bus;
- mediator;
- event bus;
- DI framework;
- plugin system;
- generic repositories for read-only analytics;
- speculative interfaces.

The target architecture is an ownership model, not an obligation to materialize every proposed file.

### QA-07 — Risk of mechanical micro-file decomposition

**Severity:** Medium programme risk  
**Status:** MITIGATED BY DESIGN

The plan now repeatedly states:

- split by stable responsibility, not line count;
- do not force symmetry across domains;
- smaller cohesive modules such as FIRE/Wealth/Tax may remain largely intact;
- candidate target trees are illustrative;
- file count is not a success metric.

This is consistent with the PFETL Core reference: deep decomposition where domain ownership warrants it, substantial modules where cohesion remains strong.

## 4. Code-grounding assessment

### Application / shell

Grounded against current `app.py` responsibilities including:

- profile persistence/open;
- TOML pickers;
- navigation drawer;
- profile diagnostics;
- shell header;
- analytical toolbar;
- recent-profile UI;
- route composition.

Phase 10 has concrete owners for these concerns.

### Persistence

Grounded against `state.py`:

- schema version 5;
- recent profiles;
- saved views;
- report definitions;
- report runs;
- current weakly typed persisted override/query payloads.

Phase 10 explicitly preserves SQLite schema/data compatibility.

### Data / catalog

Grounded against current catalog/readers, with Phase 05 preserving:

- read-only behaviour;
- lock handling;
- surface inventory;
- compatibility status;
- drift/provenance;
- diagnostics.

### Semantic

Grounded against:

- `datasets.py`;
- `metrics.py`;
- `guided_metrics.py`;
- `periods.py`;
- `filters.py`.

Phase 06 explicitly protects registry identity, period resolution, comparison semantics, filter SQL, and canonical tokens.

### Analytics

Grounded against major current query/service modules.

Particularly strong decomposition evidence exists for:

- Household;
- Investments;
- Operations;
- Overview.

Phase 07 explicitly prevents symmetry-driven over-splitting of smaller domains.

### Charts / UI

Grounded against the actual chart-builder inventories, especially:

- `charts.py`;
- `charts_investments.py`;
- `charts_wealth.py`;
- `charts_tax.py`.

Phase 08 uses normalized Plotly payload parity and forbids visual redesign.

### Pages

Grounded against current workspace page functions and tab responsibilities.

Phase 09 preserves:

- routes;
- tabs;
- section order;
- visible text;
- chart/table order;
- dialogs;
- async/callback behaviour.

### Reports

Grounded against:

- `exporters.py`;
- `pptx_exporter.py`;
- `service.py`;
- registry;
- editor/comparison/models;
- all current templates.

Phase 11 includes format-specific equivalence strategy for all six outputs.

## 5. Regression-control assessment

The programme now uses multiple levels of equivalence rather than relying only on screenshots.

Preferred evidence order:

1. deterministic object/model equality;
2. normalized JSON/dict equality;
3. semantic registry snapshots;
4. analytical result snapshots;
5. Plotly figure JSON equality;
6. UI/component structure checks;
7. visual baselines;
8. manual comparison only where stronger automation is impractical.

This is materially safer than the previous programme because visual regressions can be traced to narrower layers.

## 6. Typing-quality assessment

The plan correctly recognizes that v1.5.2 already uses strict Mypy and Pyright.

The programme therefore targets **contract quality**, not merely checker success.

Particular justified targets include:

- persisted `dict[str, Any]` shapes in `state.py`;
- tabular query rows;
- `CalendarQueryPort` Any-heavy signatures;
- framework callback/event boundaries.

The plan does not require zero `Any` tokens. External/framework dynamic values may remain at narrow documented boundaries.

This is considered the correct standard.

## 7. Documentation-quality assessment

The plan adopts PFETL Core-style documentation selectively:

- NumPy docstrings;
- `Owns / Does not own` for architecture-significant packages/modules;
- meaningful public API docs;
- comments for invariants/why, not obvious syntax.

It explicitly rejects documentation filler added only to satisfy auditors.

PASS.

## 8. Remaining implementation risks

These are not planning blockers. They must be managed during implementation.

### R-01 — Visual baseline fragility

Screenshots can vary with browser/font/rendering environment.

Mitigation:
- prioritize Plotly JSON/component structure;
- pin visual-regression environment;
- use screenshots as supporting, not sole, evidence.

### R-02 — Export nondeterminism

PDF/PPTX/image outputs may contain timestamps, metadata, IDs, or library-specific ordering.

Mitigation:
- compare structure/content rather than bytes where necessary;
- document normalized fields.

### R-03 — Existing state database compatibility

Persistence restructuring could accidentally alter connection lifetime, JSON handling, or migrations even without schema changes.

Mitigation:
- retain an actual baseline `studio.sqlite` fixture;
- prove reads/writes before and after;
- preserve schema version/migration semantics.

### R-04 — Temporary import compatibility becoming permanent clutter

Re-export modules can accumulate.

Mitigation:
- every compatibility seam has explicit Phase 12 disposition;
- final seam inventory is mandatory.

### R-05 — Circular imports after package decomposition

Moving models/services into domain packages can create accidental cycles.

Mitigation:
- dependency-direction audit;
- package public API discipline;
- avoid convenience re-exports that point both directions.

### R-06 — Refactor fatigue expanding scope

Long structural work can tempt opportunistic product improvements.

Mitigation:
- product-change budget remains zero;
- record improvements separately;
- Gate C explicitly freezes the programme.

## 9. Gate readiness

### Gate A

Planning is sufficient to begin Phases 01–04.

Gate A must not certify until actual baseline tests/contracts exist.

### Gate B

Migration scopes for Data, Semantic, Analytics, Charts/UI, and Pages are sufficiently specified.

No further broad archaeology is required before these phases. Phase-specific source inspection remains expected during implementation.

### Gate C

Final certification dimensions are sufficiently defined.

Gate C remains evidence-based and cannot be pre-certified by this planning QA.

## 10. Planning completeness matrix

| Area | Status |
|---|---|
| Programme objective | PASS |
| Product-change boundary | PASS |
| v1.5.2 archaeology | PASS |
| 113-file source ownership map | PASS — 113/113 |
| Target architecture | PASS |
| Anti-overengineering constraints | PASS |
| Typing policy | PASS |
| Documentation policy | PASS |
| Regression contract | PASS |
| Data/catalog phase | PASS |
| Semantic phase | PASS |
| Analytics phase | PASS |
| Charts/UI phase | PASS |
| Pages phase | PASS |
| Persistence/app/runtime phase | PASS |
| Reports phase | PASS |
| Final certification phase | PASS |
| Phase dependencies | PASS |
| Gate definitions | PASS |
| Completion evidence contract | PASS |
| Open planning blockers | **0** |

## 11. Authoritative implementation reading order

For implementation, read only:

1. `README.md`
2. `regression-contract.md`
3. `engineering-standards.md`
4. `module-migration-map.md` as needed
5. the current phase document
6. relevant v1.5.2/current source

`archaeology-snapshot.md` is reference evidence, not required to be reread in full for every phase.

This limits planning overhead during implementation.

## 12. Final certification

The planning programme is closed as **implementation-ready**.

The correct next action, when implementation is intentionally started, is:

> Begin Phase 01 and build the v1.5.2 regression/characterization baseline.

Do not begin by creating target packages.

Do not begin by moving files.

Do not begin by cleaning `Any`.

The regression oracle comes first.

---

**Planning QA verdict:** **PASS**  
**Open blockers:** **0**  
**Recommended implementation start:** **Phase 01 only**  
**Broad re-archaeology required:** **No**  
**Product redesign authorized:** **No**
