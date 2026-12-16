# Phase 06 — Semantic Structural Refactor

**Allowed intentional product change:** **NONE**  
**Depends on:** Phase 05

## 1. Objective

Reorganize the semantic layer so datasets, metrics, periods, and filters have explicit ownership while preserving every v1.5.2 semantic identifier and rule.

The semantic layer is already conceptually strong. This phase improves maintainability, not semantics.

## 2. Current modules

- `semantic/datasets.py`
- `semantic/metrics.py`
- `semantic/guided_metrics.py`
- `semantic/periods.py`
- `semantic/filters.py`
- `semantic/__init__.py`

## 3. Current strengths to preserve

### Filters
`filters.py` already defines:

- `FilterField`;
- `FilterOperator`;
- `FilterScalar`;
- `FilterChip`;
- `FilterSpec`;
- `FilterSet`;
- `FilterCatalogOptions`;
- `FilterCatalogResolver`;
- `compile_filter_clause`.

It is cohesive at ~414 lines. Do not split it merely for package symmetry.

### Metrics
Existing `MetricSpec` and `MetricRegistry` already enforce:

- unique metric IDs;
- valid dataset references;
- allowed dimensions;
- non-additive aggregation restrictions;
- native-grain restrictions.

These validations must remain identical.

### Periods
`periods.py` is ~1,163 lines and combines:

- enums;
- request/context models;
- query protocol;
- catalog option discovery;
- date parsing;
- label formatting;
- comparison resolution;
- period resolution.

This is the strongest semantic decomposition candidate.

## 4. Dataset registry invariants

Preserve every current dataset spec, including:

- ID;
- schema/table;
- display label;
- grain;
- dimensions;
- time/date columns;
- usage restrictions;
- descriptions;
- Gold/Silver/Control Plane intent.

The current 25 semantic dataset specs must remain the same unless the archaeology reveals generated aliases that are not actual registry entries. Final baseline count must come from Phase 01 snapshot.

## 5. Metric registry invariants

For every metric preserve:

- ID;
- label;
- dataset;
- SQL expression;
- aggregation;
- format;
- unit;
- allowed dimensions;
- additive flag;
- description;
- origin.

No metric expression may be "cleaned up" in this phase.

## 6. Period invariants

Preserve all `PeriodPreset` values:

- latest complete month;
- current month MTD;
- selected month;
- calendar quarter;
- FY quarter;
- calendar YTD;
- FYTD;
- selected FY;
- last completed FY;
- rolling windows;
- since inception;
- custom.

Preserve all `ComparisonMode` values and resolution logic.

For representative calendar fixtures, assert exact equality of:

- start date;
- end date;
- label;
- FY;
- as-of date;
- comparison start/end;
- comparison label;
- empty state.

## 7. Candidate period target

```text
semantic/periods/
├── models.py
├── resolver.py
├── formatting.py
└── query.py        # only if query-port/catalog logic warrants separate ownership
```

Alternative smaller splits are acceptable if they better reflect actual code.

The target must not create a "time framework".

## 8. Candidate metrics/datasets target

If static definitions dominate the modules:

```text
semantic/datasets/
├── models.py
├── registry.py
└── definitions.py

semantic/metrics/
├── models.py
├── registry.py
└── definitions.py
```

If that creates trivial files, combine models+registry. Responsibility matters more than symmetry.

## 9. Guided metrics

Review `guided_metrics.py` callers.

It should remain close to semantic metrics if it is semantic definition/execution metadata. It should not be pushed into Explorer presentation merely because Explorer is the main consumer.

## 10. Filter SQL invariants

`compile_filter_clause` must produce equivalent:

- whitelisted columns;
- operators;
- parameter ordering;
- quoting;
- IN normalization;
- BETWEEN semantics;
- NULL semantics;
- canonical filter tokens.

No user SQL surface expansion.

## 11. Typing

Use Phase 04 contracts to narrow `CalendarQueryPort` and other cross-boundary row shapes.

Do not force concrete DuckDB dependencies into semantic code.

## 12. Migration sequence

1. Snapshot dataset registry.
2. Snapshot metric registry.
3. Snapshot period-resolution matrix.
4. Snapshot filter compilation cases.
5. Extract contracts/models.
6. Extract definitions/registry where useful.
7. Decompose PeriodResolver concerns.
8. Preserve `semantic.__init__` compatibility exports during migration.
9. Migrate callers.
10. Remove transitional aliases if safe.
11. Run semantic + full regression suites.

## 13. Architecture rules

Semantic may depend on:

- shared contracts;
- stable data query protocols/models.

Semantic must not depend on:

- NiceGUI;
- page modules;
- chart builders;
- report exporters;
- analytics service implementations.

## 14. Tests

Required:

- dataset snapshot;
- metric snapshot;
- duplicate/invalid registry validation;
- non-additive aggregation rejection;
- all period presets representative cases;
- all comparison modes representative cases;
- custom period validation;
- filter canonicalization;
- SQL clause + params parity;
- catalog option resolution.

## 15. Acceptance criteria

- [ ] Dataset registry is semantically identical.
- [ ] Metric registry is semantically identical.
- [ ] Period resolution matrix matches v1.5.2.
- [ ] Filter compilation matches v1.5.2.
- [ ] `periods.py` responsibility concentration is reduced where justified.
- [ ] Cohesive modules are not split merely for symmetry.
- [ ] Semantic layer remains presentation-independent.
- [ ] No metric, dataset, period, or filter behaviour changed.
- [ ] Full regression suite passes.
## 16. Completion evidence

Record:

- final semantic package tree;
- dataset registry snapshot comparison;
- metric registry snapshot comparison;
- period-resolution matrix result;
- filter compilation parity result;
- typing-debt delta for semantic modules;
- compatibility exports retained/removed;
- focused and full test results;
- implementation commit SHA.

