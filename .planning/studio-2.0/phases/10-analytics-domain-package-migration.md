# Phase 10 - Analytics Domain Package Migration

Status: **Implementation specification**
Estimated implementation effort: **M | 1.5-2 focused engineering days (FED)**
Batch: **2 - Platform foundations**
Depends on: **Phase 09**
Primary code ownership: **analytics architecture**
Must preserve: **existing analytical outputs and service behaviour**

## 1. Objective

Establish and apply the canonical analytics-domain package pattern across Studio so each workspace has clear service, query, model and subdomain ownership before analytical enrichment begins.

This phase is architectural. It must not change financial meaning.

## 2. Current-state baseline

Current analytics code is functionally strong but structurally uneven:

- some domains use service + models + queries,
- some modules mix service orchestration and DTO declarations,
- large query modules span several capabilities,
- package root exports are broad,
- subdomain boundaries are implicit rather than structural.

Examples:

- `analytics/household.py` owns several household capabilities,
- `investments_queries.py` spans allocation/performance/lots/evidence,
- `operations_queries.py` spans runs/sources/providers/forensics,
- `overview.py` mixes several cockpit concerns.

## 3. Canonical domain shape

Every major domain should follow this conceptual pattern:

~~~text
analytics/<domain>/
├── __init__.py
├── models.py
├── queries.py
├── service.py
└── selectors.py   # only if required
~~~

Subpackages are added for independently evolving capabilities.

## 4. Domain ownership rules

### Models

Own immutable analytical DTOs.

Do not contain SQL.

### Queries

Own read-only data projection and row mapping.

Do not render UI.

### Service

Own orchestration across query functions, semantic registries and cache.

### Selectors

Own pure domain selection/filtering over already-typed DTOs where repeated and useful.

Do not create selectors simply because a helper exists.

## 5. Domain package inventory

The phase must create/normalize packages for:

- overview,
- household,
- wealth,
- investments,
- tax,
- fire,
- operations,
- explorer.

## 6. Household structure

Prepare explicit subdomain ownership for:

- income,
- expense,
- budget,
- cashflow,
- transactions.

This phase may move code into packages but must preserve existing service behaviour.

## 7. Investments structure

Prepare explicit subdomains:

- allocation,
- performance,
- risk,
- lots,
- realized,
- evidence.

Large legacy query modules must be decomposed by these responsibilities.

## 8. Tax structure

Prepare:

- position,
- reconciliation,
- events.

Harvesting-related investment-tax logic remains with Investments unless the current authoritative ownership says otherwise.

## 9. Operations structure

Prepare:

- runs,
- sources,
- providers,
- forensics.

## 10. Explorer structure

Explorer may retain broader generic query/model abstractions because its product purpose is intentionally dynamic.

Do not force arbitrary surfaces into fixed financial DTOs.

## 11. Overview structure

Overview is a composition domain.

It may consume typed DTOs/semantic metrics across several domains but must not become a second owner of their business logic.

Overview-specific models should represent cockpit projections only.

## 12. Query function standard

Each query function must:

- accept typed ports,
- accept typed period/filter inputs,
- bind parameters,
- return typed DTOs or bounded raw rows for immediate mapping,
- preserve nulls,
- avoid presentation formatting.

No `dict[str, Any]` public returns.

## 13. Service method standard

Service methods must:

- have explicit typed return models,
- use cache consistently,
- avoid direct UI concerns,
- expose analytical snapshots rather than many loosely related primitive values.

## 14. Snapshot design

Where a page repeatedly needs related metrics/series, prefer one typed snapshot model containing coherent outputs.

Do not create a mega-snapshot with unrelated tab data.

The unit of snapshot should align with a page/tab analytical capability.

## 15. Cache rules

Cache keys continue to include:

- profile ID,
- run ID,
- query name,
- period,
- filters,
- extra args.

Domain migrations must not create ad-hoc cache dictionaries.

## 16. Null semantics

DTOs preserve:

- None for unavailable,
- explicit booleans/completeness flags,
- zero only where source value is truly zero.

Do not coerce to zero in query mapping for chart convenience.

## 17. Public API exports

Each domain root should expose only:

- main service,
- key public snapshot/model types.

Do not re-export every query helper.

## 18. Migration sequencing

For each domain:

1. characterize existing service outputs,
2. extract/move models,
3. split queries,
4. preserve service facade,
5. migrate imports,
6. remove obsolete module,
7. run domain tests.

Large domains may require several commits but remain one phase.

## 19. Behaviour parity

Create parity tests where practical for:

- OverviewSnapshot,
- Household snapshots,
- Wealth snapshots,
- Investment snapshots,
- Tax snapshots,
- FIRE snapshots,
- Operations snapshots,
- Explorer results.

The goal is structural equivalence before enrichment.

## 20. Test architecture

Tests should mirror source packages.

Example:

~~~text
tests/analytics/investments/
  test_allocation_queries.py
  test_performance_queries.py
  test_lots_queries.py
  test_service.py
~~~

Do not keep one giant test file if source code is now decomposed.

## 21. Typing target

After a domain is migrated:

- public service API contains no Any,
- models contain no Any except explicit raw payload contract,
- query public returns are typed,
- internal category-C suppressions removed.

## 22. Documentation

Every domain package documents:

- analytical responsibility,
- authoritative Core surfaces used,
- non-owned responsibilities.

## 23. Acceptance criteria

- [x] all eight analytics domains are packages;
- [x] canonical model/query/service ownership exists;
- [x] major subdomains are explicit;
- [x] large query modules are decomposed where ownership is clear;
- [x] existing analytical outputs preserved;
- [x] service public APIs typed;
- [x] package root exports curated;
- [x] null semantics preserved;
- [x] cache semantics preserved;
- [x] tests mirror new package structure;
- [x] no NiceGUI imports in analytics;
- [x] no new Any/category-C suppressions;
- [x] full quality gate passes.

## 24. Completion evidence

Provide:

- before/after analytics tree,
- per-domain migration mapping,
- parity-test summary,
- public API export summary,
- typing-debt reduction summary,
- full quality-gate output.

## 25. Non-goals

Do not add new KPIs or redesign charts.

This phase gives later analytical phases a clean home for new intelligence.

## 26. Exact baseline-to-target domain mapping

The migration must explicitly map the current 1.2.4 analytics files into domain packages.

At minimum:

| Current file/family | Target |
|---|---|
| `analytics/overview.py`, `overview_models.py`, `overview_queries.py` | `analytics/overview/` |
| `analytics/household.py`, `household_models.py`, `household_queries.py` | `analytics/household/` core service/models |
| `household_expense_queries.py` | `analytics/household/expense/queries.py` |
| `household_budget_cashflow_queries.py` | split between `budget/` and `cashflow/` |
| `household_transaction_queries.py` | `analytics/household/transactions/queries.py` |
| `analytics/wealth.py`, `wealth_models.py`, `wealth_queries.py` | `analytics/wealth/` |
| `analytics/investments.py`, `investments_models.py`, `investments_queries.py` | `analytics/investments/` plus subdomains |
| `investments_evidence_queries.py` | `analytics/investments/evidence/queries.py` |
| `analytics/tax.py`, `tax_models.py`, `tax_queries.py` | `analytics/tax/` |
| `analytics/fire.py`, `fire_models.py`, `fire_queries.py` | `analytics/fire/` |
| `analytics/operations.py`, `operations_models.py`, `operations_queries.py` | `analytics/operations/` plus subdomains |
| `analytics/explorer.py`, `explorer_models.py`, `explorer_queries.py` | `analytics/explorer/` |

The implementation must refine this table down to every current source file before moves begin.

## 27. Domain service contract pattern

Each top-level service should expose stable, task-oriented methods rather than raw query forwarding.

Good:

~~~python
class InvestmentAnalytics:
    def get_portfolio_snapshot(...) -> InvestmentPortfolioSnapshot: ...
    def get_performance_snapshot(...) -> InvestmentPerformanceSnapshot: ...
    def get_lot_page(...) -> LotPageSnapshot: ...
~~~

Avoid:

~~~python
def run_query_1(...)
def run_query_2(...)
~~~

Service methods should correspond to analytical capabilities that a page/report can consume.

## 28. Query-module boundaries

A query module may contain:

- SQL strings/builders,
- row-to-DTO mappers,
- query execution functions.

It must not contain:

- NiceGUI imports,
- Plotly construction,
- page labels,
- UI formatting decisions.

Where one query feeds several capabilities, place it in the lowest common owning domain rather than duplicating it.

## 29. DTO ownership matrix

DTO location follows the capability that owns the data.

Examples:

- `IncomeMonthlyPoint` -> Household Income,
- `ExpenseCategoryRow` -> Household Expense,
- `BudgetMonthlyPoint` -> Household Budget,
- `CashflowActivityPoint` -> Household Cashflow,
- `LotSummaryRow` -> Investments Lots,
- `ForensicEvent` -> Operations Forensics.

Cross-domain DTOs should be rare. If two domains need the same shape, prefer a small shared protocol over relocating the DTO to a vague common module.

## 30. Analytics-to-semantic relationship

Analytics services may consume:

- metric registry,
- dataset registry,
- period context,
- filter set.

Analytics services may not redefine:

- metric aggregation,
- fiscal-period semantics,
- filter SQL meaning.

If a query needs a new semantic rule, that rule belongs in semantic contracts first.

## 31. Report compatibility

Reports currently call analytics services directly.

During migration:

- keep service method semantics stable,
- update imports to new package locations,
- do not fork report-only analytical logic.

A report may consume a domain snapshot and render it differently, but the underlying analytical contract remains shared.

## 32. Public API compatibility

Where external/internal imports rely on old root names, use temporary re-exports only when necessary.

Every temporary re-export must include a removal owner.

The final root `analytics/__init__.py` should be intentionally small, ideally exposing only major services and truly cross-domain public models.

## 33. Query naming standard

Query functions should name the analytical projection:

- `query_portfolio_history`,
- `query_tax_fy_summary`,
- `query_expense_breakdown`.

Avoid names that encode implementation sequence:

- `get_data_1`,
- `run_main_query`,
- `fetch_misc`.

## 34. Test migration matrix

Each migrated capability must retain at least one parity test comparing pre-refactor expected values.

High-priority parity coverage:

- Overview headline KPIs,
- Household monthly income/expense,
- Budget variance,
- Net worth attribution,
- Portfolio XIRR/benchmark values,
- Tax FY totals,
- FIRE probability/coverage,
- Operations run counts.

## 35. Completion rule

This phase is not complete while any legacy mega-query module remains the primary owner of multiple independently evolving subdomains merely because migration is inconvenient.
