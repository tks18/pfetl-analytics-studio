# Phase 05 — Data & Catalog Structural Refactor

**Allowed intentional product change:** **NONE**  
**Depends on:** Gate A / Phase 04

## 1. Objective

Decompose the existing read-only data and catalog implementation into clearer ownership units while preserving every v1.5.2 data-access and compatibility behaviour.

This phase is structural. It does not optimize SQL or redesign the catalog.

## 2. Current modules in scope

Primary:

- `data/catalog.py`
- `data/duckdb_reader.py`
- `data/control_plane_reader.py`
- `data/log_reader.py`
- `data/exports.py`
- `data/cache.py`
- `data/errors.py`
- `data/__init__.py`

The current catalog module is the main decomposition target.

## 3. Current catalog responsibilities

The current implementation contains stable concepts for:

- surface layers;
- surface usage;
- compatibility status;
- surface specifications;
- column metadata;
- discovered catalog entries;
- catalog snapshot;
- compatibility report;
- run provenance;
- drift result;
- surface discovery;
- required-table/required-column checks;
- profile/output drift;
- compatibility diagnostics;
- façade access through `PFETLCatalog`.

These should become explicit owners only where the existing code already separates conceptually.

## 4. Candidate target

```text
data/
├── duckdb/
│   └── reader.py
├── control_plane/
│   └── reader.py
├── catalog/
│   ├── models.py
│   ├── surfaces.py
│   ├── discovery.py
│   ├── compatibility.py
│   ├── provenance.py
│   └── facade.py
├── cache.py
├── exports.py
├── log_reader.py
└── errors.py
```

Do not create `logs/` or `exports/` packages unless the current modules contain multiple independently owned responsibilities.

## 5. DuckDBReader invariants

Preserve:

- read-only connection behaviour;
- lock awareness;
- identifier validation;
- bound parameters;
- row/scalar normalization;
- streaming behaviour;
- CSV/export behaviour;
- exception types/messages where tests depend on them;
- table existence semantics.

No query may become writable.

## 6. ControlPlaneReader invariants

Preserve:

- SQLite read-only access;
- run-history retrieval;
- sync/artifact/provider/failure access;
- payload reading;
- selected-run semantics;
- timestamp/string normalization.

No Control Plane mutation may be introduced.

## 7. Catalog compatibility invariants

For identical profile/output fixtures, before and after must produce equivalent:

- discovered surfaces;
- missing surfaces;
- missing columns;
- surface layers;
- compatibility status;
- diagnostic text/metadata where user-visible;
- warehouse state;
- Control Plane state;
- schema version/provenance;
- drift status.

Use model equality or normalized JSON equality.

## 8. Static surface definitions

If surface declarations are currently embedded with catalog logic, move them to a dedicated static declaration module.

Do not:

- rename surface IDs;
- change Gold/Silver/Meta/CP classification;
- change required/optional flags;
- add new surfaces;
- remove surfaces;
- alter display labels.

## 9. PFETLCatalog compatibility façade

If `PFETLCatalog` is widely imported, retain its public API while moving implementation behind it.

The façade must delegate and contain no duplicated catalog logic.

Remove the façade only if all callers can migrate within the same phase with lower risk and no public/package compatibility concern.

## 10. Typing work

Use Phase 04 tabular/query contracts where applicable.

Targets include:

- concrete row types instead of broad `dict[str, Any]`;
- typed catalog model construction;
- typed status enums;
- localized third-party values.

Do not change runtime values to satisfy types.

## 11. Dependency rules

Data may depend on:

- contracts;
- standard library;
- DuckDB/SQLite/Polars/platform helpers.

Data must not depend on:

- NiceGUI;
- pages/presentation;
- domain analytics services;
- report UI.

Semantic may consume data protocols/models as currently required, but circular dependency is prohibited.

## 12. Migration sequence

1. Characterize catalog outputs.
2. Extract immutable models.
3. Extract static surface declarations.
4. Extract discovery.
5. Extract compatibility checks.
6. Extract provenance/drift where distinct.
7. Make `PFETLCatalog` delegate.
8. Migrate imports.
9. Review readers for mechanical package relocation only.
10. Remove obsolete monolithic definitions.
11. Run catalog/reader/full regression suites.

## 13. Tests

Required focused coverage:

- catalog snapshot parity;
- compatibility report parity;
- profile drift parity;
- missing table/column diagnostics;
- locked warehouse state;
- DuckDB read-only rejection/guard behaviour;
- Control Plane read paths;
- streaming/export smoke;
- import boundary tests.

## 14. Files not to change for convenience

Do not edit:

- analytics SQL;
- semantic registry definitions;
- page/chart code;
- report templates

unless an import path update is mechanically required.

## 15. Acceptance criteria

- [ ] Catalog responsibilities have explicit owners.
- [ ] `data/catalog.py` monolithic responsibility is eliminated or reduced to a thin compatibility façade.
- [ ] All catalog model values match baseline.
- [ ] Surface inventory matches baseline.
- [ ] Reader behaviour remains read-only and equivalent.
- [ ] Data package does not acquire analytical/presentation responsibilities.
- [ ] No new `Any` debt is introduced.
- [ ] Focused + full regression suites pass.
- [ ] No product-visible difference.
## 16. Completion evidence

Record:

- current→final data/catalog module mapping;
- catalog surface count and snapshot parity result;
- compatibility/drift/provenance parity result;
- reader read-only/lock-behaviour test result;
- typing-debt delta for data modules;
- compatibility façades retained, with removal owner if temporary;
- focused and full test results;
- implementation commit SHA.

