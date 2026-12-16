# Phase 02 — Target Package Architecture & Ownership Map

**Programme baseline:** v1.5.2  
**Allowed intentional product change:** **NONE**  
**Depends on:** Phase 01  
**Gate contribution:** Gate A

## 1. Objective

Convert the archaeology into an implementation-grade target ownership model.

This phase decides where existing responsibilities should live. It does not move production code.

The output must be detailed enough that later phases do not invent architecture while coding.

## 2. Current structural problem

The v1.5.2 top-level structure is conceptually sound but shallow:

```text
analytics/
data/
pages/
reports/
semantic/
ui/
+ app/context/state/profile/runtime root modules
```

Responsibility growth has produced several 1,000–1,700 line modules. The target architecture should expose the boundaries already visible inside those files.

## 3. Mandatory mapping artifact

Maintain `module-migration-map.md` as the authoritative current→target mapping.

Every source module in v1.5.2 must be classified as:

- retain unchanged;
- relocate mechanically;
- split by existing responsibilities;
- compatibility shim during migration;
- delete after migration because responsibility moved;
- explicitly out of scope.

No module may disappear without a documented target owner.

## 4. Target package families

The expected high-level packages are:

```text
contracts/
data/
semantic/
analytics/
presentation/
persistence/
reports/
application/
runtime/
```

These are ownership groups, not mandatory abstraction layers.

## 5. contracts ownership

Own only framework-neutral shapes used across real boundaries.

Possible existing concepts:

- JSON-safe values;
- tabular values/rows;
- stable IDs if repeated;
- callback protocols;
- query ports;
- persisted-state serialization contracts.

Do not create:

- abstract base classes for every service;
- repositories for read-only query modules;
- generic result wrappers with no current need;
- visualization specifications;
- command/query buses.

## 6. data ownership

Expected sub-ownership:

```text
data/
├── duckdb/
├── control_plane/
├── catalog/
├── logs/        # only if useful
└── exports/     # only if useful
```

### Catalog candidate split

Current `data/catalog.py` combines enough stable responsibilities to justify an explicit design:

- `models.py` — enums and immutable catalog/compatibility/provenance models;
- `surfaces.py` or `atlas.py` — static surface declarations;
- `discovery.py` — table/column discovery;
- `compatibility.py` — required surface/column validation;
- `provenance.py` — run/schema provenance;
- `drift.py` if distinct in current code;
- `facade.py` — `PFETLCatalog` compatibility façade.

Exact names should follow current vocabulary rather than architecture fashion.

## 7. semantic ownership

Target should make the current semantic concepts visible:

```text
semantic/
├── datasets/
├── metrics/
├── periods/
└── filters/
```

Do not split `filters.py` merely for symmetry if its ~414 lines remain cohesive.

`periods.py` at ~1,163 lines has several separable responsibilities:

- contracts/models;
- calendar query protocol;
- resolution;
- display formatting.

That is stronger evidence for decomposition.

## 8. analytics ownership

Each current domain receives an explicit package:

```text
analytics/
├── overview/
├── household/
├── wealth/
├── investments/
├── tax/
├── fire/
├── operations/
└── explorer/
```

### Decomposition depth must vary by domain

Do not force symmetry.

Examples:

- Investments requires multiple modules because `investments_queries.py` is ~1,723 lines and spans allocation/performance/lots.
- Operations requires multiple modules because `operations_queries.py` spans runs/sources/providers/forensics/payloads.
- Household already has separate query families that naturally map to a package.
- FIRE service is ~219 lines and may need only package relocation, not further splitting.
- Wealth/Tax may need modest decomposition only where responsibilities are genuinely distinct.

## 9. presentation ownership

Presentation should replace the ambiguous combination of `pages/` + `ui/` with explicit presentation ownership while preserving every existing rendering function.

Candidate shape:

```text
presentation/
├── components/
├── charts/
├── pages/
├── shell/
├── formatting.py
└── theme.py
```

The programme must not invent a new UI component framework.

Existing functions such as `kpi_card`, `chart_panel`, `bounded_data_table`, current chart builders, and current page renderers remain the behavioural foundation.

## 10. persistence ownership

`state.py` currently owns multiple persisted concepts and migrations.

Candidate structure:

```text
persistence/
├── database.py
├── migrations.py
├── models.py
├── profiles.py
├── saved_views.py
├── report_definitions.py
└── report_runs.py
```

A façade preserving `StudioStateStore` may be used during migration.

The target must not redesign the SQLite schema.

## 11. application ownership

Candidate existing responsibilities:

- immutable application context;
- session transitions/cache invalidation;
- profile open/switch actions;
- route metadata/coordination.

No use-case framework is required.

## 12. runtime ownership

Candidate relocation:

- `cli.py`;
- `server.py`;
- `tray.py`;
- `resources.py`.

These are largely mechanical and should remain low-risk.

## 13. reports ownership

Current reports are already more modular than pages/analytics.

Target should focus on:

- format-specific export separation where `exporters.py` is overloaded;
- retaining template ownership;
- retaining registry/service semantics.

Do not redesign report blocks or create a second chart model.

## 14. Dependency direction

A practical target is:

```text
contracts
  ↑
data      semantic
  \       /
   analytics
      ↑
 application
      ↑
presentation

persistence is application-owned state storage and must not depend on NiceGUI.
reports may consume stable analytics/semantic outputs and existing chart builders where currently required.
runtime composes startup/lifecycle and may depend inward, not vice versa.
```

The final architecture audit should enforce only dependencies that are valuable for Studio.

## 15. Naming rules

Use names that reveal responsibility.

Prefer:
- `allocation.py`
- `performance.py`
- `lots.py`
- `compatibility.py`
- `saved_views.py`

Avoid generic dumping grounds:
- `helpers.py`
- `utils.py`
- `manager.py`
- `common.py` unless narrowly scoped and documented.

## 16. Public API policy

During migration:

- old imports may re-export new owners;
- compatibility shims must delegate only;
- signatures remain unchanged unless internal-only and safely migrated in one phase;
- `__all__` should expose intentional APIs rather than every implementation detail.

## 17. Files expected to change

Planning docs only.

No production module moves in this phase.

## 18. Acceptance criteria

- [ ] All 113 source Python files have a target disposition.
- [ ] Every >1,000-line module has a documented keep/split decision with rationale.
- [ ] Smaller cohesive modules are explicitly protected from unnecessary splitting.
- [ ] Current→target map covers root, data, semantic, analytics, presentation, reports, persistence, runtime.
- [ ] Dependency direction is documented.
- [ ] Compatibility strategy is documented.
- [ ] Naming rules are explicit.
- [ ] No speculative framework is introduced.
- [ ] No production code changes.

## 19. Completion evidence

Record:

- finalized migration-map revision;
- target tree;
- module ownership table;
- rejected abstraction list;
- architecture decision notes where target differs from initial proposal.
