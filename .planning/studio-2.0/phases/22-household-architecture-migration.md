# Phase 22 - Household Architecture Migration

Status: **Implementation specification**
Estimated implementation effort: **M | 2-3 focused engineering days (FED)**
Batch: **3 - Overview and Household**
Depends on: **Phase 21**
Primary code ownership: **analytics/household + presentation/pages/household + visualization/domains/household**
Change type: **behaviour-preserving structural migration**
Must preserve: **Income, Expense, Budget/Cashflow and Transactions analytical capability**

## 1. Objective

Decompose the current Household workspace into explicit Income, Expense, Budget, Cashflow and Transactions subdomains before analytical enrichment.

The current Household implementation already contains rich analytical content. The problem is structural concentration: one large service/page family owns several independently evolving financial questions.

This phase creates durable boundaries while preserving all current analytical behaviour.

## 2. Current-state product baseline

Household currently provides tabs/capabilities around:

- Income,
- Expense,
- Budget,
- Cashflow,
- Transactions.

Existing analytical themes include:

### Income

- total income,
- monthly trend,
- cash vs non-cash,
- active vs passive,
- taxable vs non-taxable,
- source/category composition,
- account/payment mix,
- hierarchy views,
- budget/target context.

### Expense

- total expense,
- core vs non-core,
- cash vs non-cash,
- real/inflation-adjusted analysis,
- category composition,
- hierarchy/treemap,
- time/heatmap behaviour,
- budget context.

### Budget / Cashflow

- budget target vs actual,
- variance,
- runway,
- income/expense/savings relationships,
- cashflow waterfall,
- activity flows,
- internal transfers,
- health/completeness,
- Sankey-style cash movement.

### Transactions

- household transaction list,
- income/expense/transfer rows,
- detailed Silver-level drill,
- filters,
- CSV export,
- transaction detail/lineage.

All useful questions must remain available after migration.

## 3. Current structural pressure

Known baseline:

- `analytics/household.py` ~1,593 lines,
- `pages/household.py` ~1,478 lines,
- separate query modules for expense, transactions, budget/cashflow,
- `pages/household_transactions.py` additional transaction presentation,
- multiple chart modules for income/expense/budget/cashflow/transactions.

The current `HouseholdAnalytics` effectively owns multiple subdomains.

## 4. Target analytics package

~~~text
analytics/household/
├── __init__.py
├── service.py                 # optional thin facade across subdomains
├── shared_models.py           # only genuinely shared household types
├── income/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── expense/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── budget/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── cashflow/
│   ├── models.py
│   ├── queries.py
│   └── service.py
└── transactions/
    ├── models.py
    ├── queries.py
    ├── service.py
    └── export.py
~~~

Do not create a shared module merely to avoid importing between sibling packages. Shared types must be truly cross-subdomain.

## 5. Target visualization package

~~~text
visualization/domains/household/
├── income.py
├── expense.py
├── budget.py
├── cashflow.py
└── transactions.py
~~~

Generic Sankey/waterfall/heatmap primitives remain under `visualization/primitives`.

## 6. Target presentation package

~~~text
presentation/pages/household/
├── __init__.py
├── page.py
├── income.py
├── expense.py
├── budget.py
├── cashflow.py
├── transactions.py
└── dialogs.py
~~~

## 7. Household route contract

`/household` remains stable.

Subdomain tab IDs must be stable once migrated.

Recommended authoritative order:

1. Income
2. Expense
3. Budget
4. Cashflow
5. Transactions

If current UI combines Budget/Cashflow, the new separation must preserve all existing capability and use shared snapshots where sensible.

## 8. Subdomain ownership rules

### Income owns

- income totals,
- income source/category,
- active/passive,
- taxability,
- account/payment source,
- income stability/resilience.

### Expense owns

- expense totals,
- core/non-core,
- category hierarchy,
- cash/non-cash,
- real/inflation-adjusted expense,
- spending behaviour.

### Budget owns

- targets,
- actual-vs-budget,
- variance,
- budget utilization,
- target adequacy/progress.

### Cashflow owns

- net cashflow,
- operating/investing/financing activity,
- transfers,
- retained cash,
- deployment,
- reconciliation/runway.

### Transactions owns

- individual transaction records,
- filter/search,
- detail drill,
- source/evidence/lineage,
- export.

## 9. Cross-subdomain rule

A value may be displayed in another tab for context, but the owning subdomain remains authoritative.

Example:

- Expense may show budget variance context,
- Budget owns budget-target calculation/display semantics.

Do not duplicate query implementations.

## 10. Household facade

A thin `HouseholdAnalytics` facade may remain for backward compatibility.

If retained:

- delegate to subdomain services,
- no duplicated SQL,
- no duplicated DTO building,
- mark removal/long-term role explicitly.

Reports may use subdomain services directly after migration.

## 11. DTO typing

Replace `dict[str, Any]` and generic raw-field structures where domain shape is known.

Transactions may retain bounded dynamic raw/evidence fields using Phase 04 JSON/tabular contracts.

## 12. Shared household identifiers

Use typed IDs where useful for:

- transaction ID,
- account/category identifiers,
- transfer linkage.

Do not introduce wrappers where Core provides only descriptive strings and no stable ID exists.

## 13. Period/filter semantics

All subdomains must consume the same resolved `PeriodContext` and semantic `FilterSet`.

A local tab filter must not silently alter global filters.

## 14. Query orchestration

Household page should not load every heavy subdomain immediately.

Use Phase 18:

- active tab loads first,
- other tabs lazy-load,
- shared period/filter context reused,
- transaction table always bounded.

## 15. Current analytics preservation matrix

Before moving code, inventory all current:

- KPIs,
- charts,
- tables,
- drills,
- exports.

Classify each into:

- Income,
- Expense,
- Budget,
- Cashflow,
- Transactions.

No item may remain "miscellaneous".

## 16. Current visual migration rules

Generic figure construction moves to visualization.

Page modules must not build:

- raw Sankey,
- raw waterfall,
- raw heatmap,
- raw treemap,
- raw Plotly traces.

## 17. Current table migration

Transaction and drill tables use Phase 15 typed table columns.

Remove raw Quasar dictionary construction from migrated Household presentation.

## 18. Error/state model

Each tab separately supports:

- loading,
- ready,
- empty,
- failed,
- locked/incompatible inherited at workspace shell.

A failure in Transactions must not necessarily blank Income.

## 19. Documentation

All new packages/modules use PFETL Core convention:

- NumPy public docstrings,
- `Owns` / `Does not own` ownership blocks.

## 20. Test migration

Split current household tests into subdomain test packages.

At minimum preserve fixtures for:

- income summary,
- expense summary,
- budget summary,
- cashflow statement/activity,
- household transactions,
- transaction detail,
- CSV export.

## 21. Architecture tests

After migration:

- Household page has no SQL,
- visualization has no NiceGUI,
- transaction export does not depend on page module,
- one subdomain query module does not import sibling presentation code.

## 22. Performance

The migration must support lazy tabs.

No initial Household route render should load full transaction history.

## 23. Acceptance criteria

- [ ] Household analytics decomposed into five subdomains;
- [ ] Household presentation decomposed into five tab modules;
- [ ] visualization builders decomposed by subdomain;
- [ ] route stable;
- [ ] all current analytical questions mapped;
- [ ] all current visuals/tables/drills mapped;
- [ ] typed DTOs replace known-shape Any structures;
- [ ] transaction dynamic fields use bounded types;
- [ ] lazy tab loading implemented;
- [ ] transaction initial load bounded;
- [ ] facade delegates only;
- [ ] subdomain tests pass;
- [ ] Core-aligned documentation standard applied;
- [ ] full quality gate passes.

## 24. Completion evidence

Provide:

- current-to-target file map,
- analytical capability matrix,
- visual/table preservation matrix,
- test migration matrix,
- initial-route query count,
- typing-debt delta.

## 25. Non-goals

Do not enrich analytical content in this phase.

Phases 23-27 own the new Household intelligence.
