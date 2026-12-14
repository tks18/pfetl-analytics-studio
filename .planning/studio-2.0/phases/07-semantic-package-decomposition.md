# Phase 07 - Semantic Package Decomposition

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2.5 focused engineering days (FED)**
Batch: **1 - Engineering foundations**
Depends on: **Phase 06**
Primary code ownership: **semantic layer**
Must preserve: **metric IDs, dataset IDs, period/filter semantics**

## 1. Objective

Decompose the semantic layer into maintainable, strongly typed packages without changing what metrics mean, how datasets are defined, how periods resolve, or how filters compile.

The semantic layer is one of Studio's strongest architectural assets. This phase must improve maintainability without weakening semantic authority.

## 2. Baseline

Current semantic modules include:

- metrics.py,
- datasets.py,
- guided_metrics.py,
- filters.py,
- periods.py.

Known scale:

- metrics.py approximately 1,524 lines,
- periods.py approximately 1,163 lines,
- 25 DatasetSpec definitions,
- 100+ foundational metrics,
- guided metrics,
- domain-aware filter options,
- multiple calendar/fiscal period presets and comparison modes.

The problem is physical concentration, not poor semantic design.

## 3. Invariants

This phase must preserve:

- every existing metric ID,
- every existing dataset ID,
- metric aggregation semantics,
- additivity/non-additivity flags,
- metric format metadata,
- dataset grain,
- dataset date field,
- allowed dimensions,
- allowed filters,
- period preset meaning,
- comparison mode meaning,
- fiscal-year/calendar logic,
- filter operator behaviour,
- filter parameterization safety.

No semantic change is allowed merely because code moves.

## 4. Target semantic structure

Use Phase 02 exact paths.

Required conceptual split:

~~~text
semantic/
├── datasets/
│   ├── contracts.py
│   ├── registry.py
│   ├── household.py
│   ├── wealth.py
│   ├── investments.py
│   ├── tax.py
│   └── operations.py
├── metrics/
│   ├── contracts.py
│   ├── registry.py
│   ├── overview.py
│   ├── household.py
│   ├── wealth.py
│   ├── investments.py
│   ├── tax.py
│   ├── fire.py
│   └── operations.py
├── periods/
│   ├── models.py
│   ├── presets.py
│   ├── resolver.py
│   ├── comparisons.py
│   └── formatting.py
└── filters/
    ├── models.py
    ├── compiler.py
    └── catalog.py
~~~

Do not create unnecessary domain files if a domain has no declarations.

## 5. Dataset contracts

DatasetSpec must remain the authority for:

- physical source table,
- label,
- analytical domain,
- grain,
- date field,
- default dimensions,
- allowed dimensions,
- allowed filters,
- description.

If additional metadata is required by later phases, do not add it here unless that later phase explicitly amends the contract.

## 6. Dataset registry

The registry must:

- enforce unique IDs,
- expose deterministic lookup,
- expose iteration,
- support validation that referenced metrics point to existing datasets.

No database access.

No page knowledge.

## 7. Dataset domain declarations

Split declarations by domain.

### Household

Representative datasets include:

- cashflow_efficiency_analytics,
- cashflow_income_breakdown,
- cashflow_expense_breakdown,
- forecast_budget_variance,
- cashflow_activity_summary,
- transaction drill datasets.

### Wealth

Representative datasets include:

- core_monthly_fact,
- wealth_asset_breakdown.

### FIRE

Representative dataset:

- wealth_fire_analytics.

### Investments

Representative datasets include:

- investment_by_portfolio,
- investment_portfolio_summary,
- investment_by_isin,
- segment marts.

### Tax

Representative datasets include:

- tax_financial_year_summary,
- tax_income_breakdown,
- tax_reconciliation.

The exact current registry remains authoritative.

## 8. Metric contracts

Preserve:

- MetricAggregation,
- MetricFormat,
- MetricOrigin,
- MetricSpec,
- MetricRegistry.

If a type is renamed for clarity, provide migration compatibility and avoid changing stable IDs.

## 9. Aggregation semantics

Aggregation is not a presentation choice.

Examples:

- monthly expense: SUM/additive,
- total income: SUM/additive where grain permits,
- net worth: LATEST/non-additive across time,
- XIRR: LATEST/non-additive,
- drawdown: point-in-time/non-additive,
- ratios: never blindly summed.

Tests must cover representative additive and non-additive metrics.

## 10. Metric domain split

Move declarations, not semantics.

Each domain module contains only its own metric declarations.

A canonical registry may be built by combining domain collections.

Example conceptual structure:

~~~python
FOUNDATIONAL_METRICS = (
    *OVERVIEW_METRICS,
    *HOUSEHOLD_METRICS,
    *WEALTH_METRICS,
    *INVESTMENT_METRICS,
    *TAX_METRICS,
    *FIRE_METRICS,
)
~~~

The exact implementation may differ, but it must remain deterministic and typed.

## 11. Guided metrics

Current guided_metrics.py must receive explicit ownership.

Decision rule:

- if a guided metric is semantic metadata over a canonical metric, keep it under semantic metrics,
- if it contains Explorer-specific recommendation logic, move that logic to Explorer analytics.

Do not preserve a mixed-responsibility module solely for backward familiarity.

## 12. Period model split

Separate models/enums from resolution logic.

### Models

Own:

- PeriodPreset,
- ComparisonMode,
- PeriodRequest,
- ComparisonPeriod,
- PeriodCatalogOptions,
- PeriodContext.

### Presets

Own:

- preset labels,
- preset display metadata,
- stable preset definitions.

### Resolver

Own primary-period resolution.

### Comparisons

Own comparison-period calculation.

### Formatting

Own human-readable period/comparison labels.

## 13. Period resolver behaviour

Preserve support for:

- current month MTD,
- latest complete month,
- selected month,
- calendar quarter,
- FY quarter,
- calendar YTD,
- FYTD,
- selected FY,
- last completed FY,
- rolling periods,
- since inception,
- custom range.

No date-boundary semantic changes.

## 14. Comparison behaviour

Preserve:

- none,
- previous equivalent period,
- same period previous year,
- FY opening month,
- prior completed FY,
- custom comparison range.

Comparison labels must remain deterministic.

## 15. Calendar query port

The period resolver should depend on the narrow CalendarQueryPort or equivalent contract, not a full database reader.

This is an ISP/DIP requirement.

## 16. Filter models

Preserve:

- field,
- operator,
- scalar/value typing,
- filter set/chips,
- domain availability.

Filter values must use bounded scalar types, not Any.

## 17. Filter compiler

Own SQL predicate generation only.

Requirements:

- parameterized values,
- validated identifiers,
- deterministic clause ordering where relevant,
- no page-specific logic.

## 18. Filter catalog resolver

Own discovery of available values/options where required.

Depend on typed query ports.

Do not put NiceGUI select/dropdown concepts into semantic filters.

## 19. Stable ID policy

Metric/dataset IDs are effectively public internal contracts because they may be referenced by:

- reports,
- saved views,
- Explorer,
- tests,
- future persisted state.

Therefore:

- no silent rename,
- no case change,
- no punctuation change,
- no new alias unless explicitly documented.

If a duplicate/poor ID is discovered, defer semantic redesign to a dedicated later amendment.

## 20. Registry validation

Add startup/test-time validation for:

- duplicate metric IDs,
- duplicate dataset IDs,
- metric references missing dataset,
- invalid default dimension,
- invalid allowed filter field,
- impossible aggregation declaration where detectable.

## 21. Typing requirements

Target:

- zero Any in semantic public contracts,
- zero type-ignore,
- zero Pyright ignores,
- zero Pylint structural disables.

Use Phase 04 IDs/types where adopted.

## 22. Documentation requirements

Each domain declaration module documents:

- upstream table family,
- analytical domain,
- important grain/aggregation caveats.

Each non-additive metric with non-obvious semantics must document why it cannot be aggregated additively.

## 23. Test plan

### Registry

- IDs unique,
- deterministic lookup,
- deterministic iteration,
- metrics reference valid datasets.

### Datasets

- grain preserved,
- date field preserved,
- allowed dimensions/filters preserved.

### Metrics

- aggregation preserved,
- formats preserved,
- origins preserved,
- representative IDs unchanged.

### Periods

- all presets,
- FY boundaries,
- quarter boundaries,
- leap/calendar edge cases,
- comparison modes,
- custom dates.

### Filters

- compilation,
- parameter binding,
- multi-value conditions,
- empty filter behaviour,
- invalid identifiers.

## 24. Golden semantic snapshot

Before migration, generate a test-friendly snapshot of canonical registry metadata.

Fields should include at least:

~~~text
metric_id
dataset_id
aggregation
format
additive
dimensions
~~~

and:

~~~text
dataset_id
table
grain
date_field
allowed_dimensions
allowed_filters
~~~

After migration, compare against the golden snapshot.

This proves restructuring did not alter semantics.

## 25. File migration sequence

1. capture golden registry metadata,
2. extract contracts,
3. extract registries,
4. split dataset declarations,
5. split metric declarations,
6. split period models,
7. split period resolver/comparison/formatting,
8. split filters,
9. resolve guided metric ownership,
10. update curated exports,
11. remove old monolith modules,
12. run semantic golden comparison.

## 26. Public API

Expose only stable semantic contracts/registries.

Do not make domain declaration internals part of the public root API unless needed.

## 27. Performance

Semantic declaration modules must remain:

- import-time deterministic,
- database-free,
- lightweight.

No registry construction should execute SQL.

## 28. Acceptance criteria

- [x] dataset contracts separated;
- [x] metric contracts separated;
- [x] period models/resolution/comparison separated;
- [x] filter models/compiler/catalog separated;
- [x] guided metrics ownership resolved;
- [x] canonical registries remain deterministic;
- [x] metric IDs unchanged;
- [x] dataset IDs unchanged;
- [x] aggregation semantics unchanged;
- [x] period semantics unchanged;
- [x] comparison semantics unchanged;
- [x] filter compilation behaviour unchanged;
- [x] no public Any/suppression debt;
- [x] semantic golden snapshot matches;
- [x] all semantic tests pass;
- [x] no database I/O introduced into declarations.

## 29. Completion evidence

Provide:

- before/after semantic tree,
- golden registry comparison,
- ID stability report,
- test output for period/filter edge cases,
- type-check output.

## 30. Non-goals

Do not add new metrics, new datasets, new period presets, or new filters in this phase unless required solely to preserve an existing contract.

This phase makes the semantic brain easier to navigate without changing what it knows.
