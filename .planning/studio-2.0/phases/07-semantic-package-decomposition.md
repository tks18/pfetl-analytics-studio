# Phase 07 — Semantic Package Decomposition

## Objective

Refactor the semantic layer into typed, discoverable subpackages without changing metric meaning, dataset meaning, period semantics or filter behaviour.

## Dependencies

Phases 02–05.

## Current-state baseline

The semantic layer is conceptually strong but physically concentrated:

- `metrics.py` ~1,524 lines,
- `periods.py` ~1,163 lines,
- datasets, guided metrics and filters are also growing,
- canonical registries are valuable but increasingly difficult to navigate.

The layer currently owns roughly:

- 25 dataset specifications,
- 100+ foundational metric declarations,
- guided metrics,
- global/domain filters,
- period presets/comparisons.

## Target package responsibilities

### Metrics

Separate:

- metric contracts,
- registry implementation,
- domain metric declarations.

A canonical `DEFAULT_METRICS`/registry remains available through a curated public API.

### Datasets

Separate:

- dataset contracts,
- registry implementation,
- domain dataset declarations.

### Periods

Separate:

- period models,
- preset definitions,
- primary-period resolution,
- comparison resolution,
- formatting/labels.

### Filters

Separate:

- filter contracts,
- filter compilation,
- catalog/options resolution,
- domain declarations where useful.

## Semantic invariants

The refactor must preserve:

- metric IDs,
- dataset IDs,
- legal aggregations,
- additivity/non-additivity,
- formatting semantics,
- dimensions,
- allowed filters,
- period preset meanings,
- comparison modes,
- fiscal/calendar date behaviour.

A structural refactor may not silently rename a metric ID used by reports/saved views.

If a rename is unavoidable, provide explicit alias/migration support.

## Typing requirements

- semantic contracts use no `Any`,
- IDs use Phase-04 identifier policy where appropriate,
- registry APIs are typed,
- filter scalar/parameter types are bounded,
- period resolver ports are explicit protocols,
- non-additive metrics are represented explicitly.

## Documentation

Every metric/dataset domain module must document:

- what it owns,
- the upstream PFETL surfaces it represents,
- any important aggregation caveats.

## Tests

- registry uniqueness,
- metric-to-dataset references,
- legal aggregation rules,
- dimension/filter compatibility,
- period preset resolution,
- comparison periods,
- FY/calendar edge cases,
- semantic query tests,
- stable IDs across migration.

## Performance

Semantic registry construction must remain lightweight and deterministic. Do not introduce runtime database access into semantic declaration modules.

## Acceptance criteria

- metrics/datasets/periods/filters are decomposed into coherent modules,
- canonical registries remain available,
- semantic IDs and behaviour are preserved,
- semantic package remains independent of presentation,
- no internal `Any`,
- all existing semantic tests pass.

## Non-goals

Do not add new analytical metrics merely because the registry is being reorganized. New metrics belong to later analytical phases unless required to preserve an existing contract.
