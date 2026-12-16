# Phase 07 — Analytics Domain Modularization

**Programme baseline:** v1.5.2  
**Allowed intentional product change:** **NONE**  
**Depends on:** Phase 06  
**Gate contribution:** Gate B

## 1. Objective

Convert the current flat `analytics/` package into explicit domain packages while preserving every analytical result, query semantic, DTO shape, ordering rule, null rule, and Core ownership boundary.

This is the largest internal refactor phase. It must be implemented domain-by-domain with independent parity evidence, not as one large rewrite.

## 2. Current analytics topology

Current v1.5.2 includes domain services/models/query modules for:

- Overview;
- Household;
- Wealth;
- Investments;
- Tax;
- FIRE;
- Operations;
- Explorer;
- shared analytical helpers.

The key problem is uneven responsibility concentration.

### Largest observed modules

- `analytics/investments_queries.py` — ~1,723 lines
- `analytics/household.py` — ~1,593 lines
- `analytics/operations_queries.py` — ~1,460 lines
- `analytics/overview.py` — ~1,447 lines
- `analytics/overview_queries.py` — ~1,171 lines
- `analytics/household_budget_cashflow_queries.py` — ~871 lines
- `analytics/investments.py` — ~870 lines

Smaller service modules such as FIRE (~219 lines), Wealth (~390), and Tax (~435) should not be fragmented simply for symmetry.

## 3. Global invariants

For identical:

- PFETL profile;
- analytical run;
- period;
- comparison period;
- filter set;
- cache state;

before and after must return equivalent:

- SQL parameters;
- row selection;
- tuple/list ordering;
- Pydantic model fields;
- numeric values;
- `None` versus zero semantics;
- availability flags;
- status labels;
- provenance/source surfaces;
- drill identifiers.

No Core-derived financial calculation may be reimplemented or "improved".

## 4. Overview domain

### Current files

- `analytics/overview.py`
- `analytics/overview_models.py`
- `analytics/overview_queries.py`

### Current query functions include

- `query_core_monthly`
- `query_efficiency`
- `query_budget_variance`
- `query_portfolio_dual`
- `query_fire_latest`
- `query_tax_fy`
- `query_income_breakup`
- `query_expense_breakup`
- `query_filtered_income_total`
- `query_filtered_expense_total`
- `query_filtered_portfolio_total`
- `query_asset_class_mix`
- `query_wealth_aggregates`
- `query_wealth_asset_split`
- `query_chart_series`

### Target intent

```text
analytics/overview/
├── models.py
├── queries.py
└── service.py
```

Only split `queries.py` further if Phase 07 implementation demonstrates a clear stable query family boundary. The goal is not maximum file count.

### Overview parity

Prove:

- KPI order/value/status;
- comparison deltas;
- attribution inputs;
- chart series;
- data-health inputs;
- filtered versus unfiltered totals;
- source availability behaviour.

## 5. Household domain

### Current files

- `household.py`
- `household_models.py`
- `household_queries.py`
- `household_expense_queries.py`
- `household_budget_cashflow_queries.py`
- `household_transaction_queries.py`

The current file layout already reveals four stable subdomains.

### Candidate target

```text
analytics/household/
├── models.py
├── service.py
├── income.py
├── expense.py
├── budget.py
├── cashflow.py
└── transactions.py
```

`budget.py` and `cashflow.py` may remain combined if splitting would duplicate shared rule-overlay logic.

### Current income query responsibilities

- efficiency;
- budget;
- monthly series;
- category breakdown;
- account mix/taxability;
- transaction evidence.

### Current expense query responsibilities

- efficiency;
- real growth;
- monthly series;
- category breakdown;
- heatmap;
- account mix;
- transaction evidence.

### Current budget/cashflow responsibilities

- budget variance series;
- cashflow activity series;
- transfer transactions;
- FinancialRules budget overlay;
- budget KPI building;
- cashflow KPI building.

### Household parity

Prove all current snapshot models, category rows, budget/cashflow KPIs, transaction rows, and classification fields match baseline exactly.

## 6. Investments domain

### Current files

- `investments.py`
- `investments_models.py`
- `investments_queries.py`
- `investments_evidence_queries.py`

### Existing responsibilities in `investments_queries.py`

Portfolio/allocation:
- `query_portfolio_header`
- `query_portfolio_holdings`
- `query_allocation`
- `query_instrument_detail`
- `build_investment_kpis`

Performance:
- `query_portfolio_performance_history`
- `query_fx_exposure`
- `build_performance_kpis`

Lots:
- `resolve_lot_closing_date`
- `_build_lot_where_clause`
- `_lot_from_clause`
- `query_lot_summary_and_kpis`
- `_build_lot_select_sql`
- `_lot_row_from_dict`
- `stream_lot_rows`
- `query_lot_rows`
- `query_lot_detail`

Evidence remains separately implemented.

### Candidate target

```text
analytics/investments/
├── models.py
├── service.py
├── allocation.py
├── performance.py
├── lots.py
└── evidence.py
```

Do not create separate "risk", "tax", or "reconciliation" modules unless current v1.5.2 analytics logic already owns those as distinct query/assembly responsibilities.

### Investment parity

This domain gets especially strict result snapshots because later page/chart phases depend heavily on it.

Prove:

- portfolio header;
- holdings;
- allocation;
- instrument detail;
- overview KPIs;
- performance history;
- FX exposure;
- performance KPIs;
- lot summary;
- lot pagination;
- streamed rows;
- lot detail;
- evidence/realized outputs.

## 7. Operations domain

### Current files

- `operations.py`
- `operations_models.py`
- `operations_queries.py`

### Existing query/logic groups

Runs/warehouse:
- `query_cp_runs_with_sync`
- `query_warehouse_contracts`
- `query_warehouse_row_counts`
- `build_operations_kpis`

Sources/artifacts:
- `query_source_registry`
- `query_artifact_events`
- `query_snapshot_payload`
- `build_sources_kpis`

Providers/failures:
- `query_provider_requests`
- `query_run_failures`
- `build_providers_kpis`

Forensics:
- `normalize_forensic_events`
- `filter_forensic_events`
- `build_operation_tree`
- `build_forensic_summary`
- `compute_structural_json_diff`

Payload access:
- `query_payload_availability`
- `query_payload_availability_map`
- `query_source_payload_bytes`
- `stream_source_payload_to_file`

### Candidate target

```text
analytics/operations/
├── models.py
├── service.py
├── runs.py
├── sources.py
├── providers.py
├── forensics.py
└── payloads.py
```

Keep Control Plane access read-only.

## 8. Wealth, Tax, FIRE, Explorer

Move into explicit packages but preserve proportionality.

### Wealth
Current service is ~390 lines. Keep service cohesive unless existing query/model files clearly justify additional modules.

### Tax
Current service ~435 lines. Separate only where current query modules already exist.

### FIRE
Current service ~219 lines. Likely package relocation + documentation only.

### Explorer
Preserve guided analytics and read-only SQL semantics. Do not move presentation-specific builder state into analytics.

## 9. Models

Domain models should live with their domain.

Rules:

- do not combine unrelated domain DTOs into a global models module;
- keep immutable/frozen semantics where current models are frozen;
- preserve field names and serialization;
- do not rename public model fields during this programme;
- avoid generic `dict[str, Any]` where a stable model already exists.

## 10. SQL preservation

Where code is moved:

- copy SQL text exactly first;
- preserve quoting;
- preserve selected columns;
- preserve aliases;
- preserve ORDER BY;
- preserve parameter order;
- preserve current filter clause construction;
- preserve optional table/column behavior.

Refactor SQL only outside this programme.

## 11. Compatibility

During each domain migration:

- existing imports from `pfetl_analytics_studio.analytics` should continue to resolve;
- package `__init__.py` may re-export stable service/model APIs;
- old module paths may temporarily delegate/re-export if needed;
- compatibility aliases must be removed or documented by Phase 12.

## 12. Domain implementation order

Recommended order by risk:

1. FIRE
2. Wealth
3. Tax
4. Explorer
5. Overview
6. Household
7. Operations
8. Investments

This lets the package pattern mature on smaller domains before the two largest query surfaces.

## 13. Tests

For every domain:

- before/after service model equality;
- representative filter cases;
- representative comparison-period cases;
- missing/empty source cases;
- null-value cases;
- ordering checks;
- query parameter checks where feasible.

Additional Investments tests:
- lot streaming parity;
- closing-date resolution;
- lot-detail parity;
- FX/performance parity.

Additional Operations tests:
- run/sync history;
- source/artifact filtering;
- snapshot diff;
- forensic normalization/tree;
- payload streaming.

## 14. Acceptance criteria

- [ ] All analytics domains have explicit package ownership.
- [ ] Investments and Operations responsibility concentration is materially reduced.
- [ ] Household existing subdomains are represented explicitly.
- [ ] Smaller domains are not over-split.
- [ ] All service/model parity tests pass.
- [ ] SQL semantics remain unchanged.
- [ ] No financial logic is duplicated from Core.
- [ ] No new analytics/KPIs are introduced.
- [ ] No presentation dependency appears in analytics.
- [ ] Full regression suite passes.
## 15. Completion evidence

For each analytics domain record:

- original modules and final owners;
- service/model parity result;
- representative SQL/result parity result;
- null/order/filter/comparison parity result;
- compatibility imports retained/removed;
- typing-debt delta;
- focused test count/result.

Phase-level completion also records the full quality-gate result and implementation commit SHA.

