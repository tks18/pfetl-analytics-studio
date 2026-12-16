# Current-to-Target Module Migration Map

## Purpose

This document maps the v1.5.2 source tree to the proposed structural ownership model.

The mapping is directional, not prescriptive. Exact files may be adjusted during implementation only when the ownership rationale remains consistent with this document and the regression contract.

## Root/application/runtime

| Current | Target owner | Expected action |
|---|---|---|
| `app.py` | `application/` + `presentation/shell/` | Split profile actions, file-picker actions, shell rendering, routing/application creation |
| `context.py` | `application/context.py`, possibly `application/session.py` | Preserve contracts; split only if session controller ownership remains clear |
| `profile.py` | `application/profile.py` or `profile/` | Preserve profile parsing/validation semantics |
| `state.py` | `persistence/` | Split schema/database/repositories by persisted concept |
| `cli.py` | `runtime/cli.py` | Mechanical relocation |
| `server.py` | `runtime/server.py` | Mechanical relocation |
| `tray.py` | `runtime/tray.py` | Mechanical relocation |
| `resources.py` | `runtime/resources.py` | Mechanical relocation if import surface remains simple |

## Data

| Current | Candidate target |
|---|---|
| `data/duckdb_reader.py` | `data/duckdb/reader.py` |
| `data/control_plane_reader.py` | `data/control_plane/reader.py` |
| `data/log_reader.py` | `data/logs/reader.py` or retained if package adds no value |
| `data/exports.py` | `data/exports/` only if multiple responsibilities justify it |
| `data/catalog.py` | `data/catalog/{models,surfaces,discovery,compatibility,provenance,facade}.py` |
| `data/cache.py` | retain or relocate under `data/cache/` only if responsibility expands |
| `data/errors.py` | retain near data boundary |

## Semantic

| Current | Candidate target |
|---|---|
| `semantic/datasets.py` | `semantic/datasets/{models,registry,definitions}.py` if definitions dominate |
| `semantic/metrics.py` | `semantic/metrics/{models,registry,definitions}.py` |
| `semantic/guided_metrics.py` | retain under metrics/guided or separate guided package depending current callers |
| `semantic/periods.py` | `semantic/periods/{models,resolver,formatting,query_port}.py` |
| `semantic/filters.py` | retain unless Phase 06 proves meaningful split |
| `semantic/__init__.py` | explicit stable public API only |

## Analytics — Overview

| Current | Candidate target |
|---|---|
| `analytics/overview.py` | `analytics/overview/{models,service}.py` plus narrowly scoped calculation helpers if already distinct |
| `analytics/overview_queries.py` | `analytics/overview/queries.py` or split by existing query family only if file remains too broad |
| `analytics/overview_models.py` | `analytics/overview/models.py` |

## Analytics — Household

| Current | Candidate target |
|---|---|
| `analytics/household.py` | `analytics/household/service.py` + responsibility-specific assembly modules |
| `analytics/household_models.py` | `analytics/household/models.py` |
| `analytics/household_queries.py` | `analytics/household/income.py` or `income_queries.py` |
| `analytics/household_expense_queries.py` | `analytics/household/expense.py` or `expense_queries.py` |
| `analytics/household_budget_cashflow_queries.py` | `analytics/household/budget.py` + `cashflow.py` only if responsibilities can move without semantic rewrite |
| `analytics/household_transaction_queries.py` | `analytics/household/transactions.py` |

## Analytics — Investments

| Current | Candidate target |
|---|---|
| `analytics/investments.py` | `analytics/investments/service.py` |
| `analytics/investments_models.py` | `analytics/investments/models.py` |
| `analytics/investments_queries.py` | split into `allocation.py`, `performance.py`, `lots.py`, plus shared query helpers only where needed |
| `analytics/investments_evidence_queries.py` | `analytics/investments/evidence.py` |

## Analytics — Operations

| Current | Candidate target |
|---|---|
| `analytics/operations.py` | `analytics/operations/service.py` |
| `analytics/operations_models.py` | `analytics/operations/models.py` |
| `analytics/operations_queries.py` | `runs.py`, `sources.py`, `providers.py`, `forensics.py`, `payloads.py` as current responsibilities warrant |

## Analytics — Smaller domains

Wealth, Tax, FIRE, Explorer should be moved into explicit domain packages but not automatically split further.

The rule is:

> package migration is useful; file multiplication is optional.

## Presentation — Shared UI

| Current | Candidate target |
|---|---|
| `ui/cards.py` | `presentation/components/cards.py` |
| `ui/tables.py` | `presentation/components/tables.py` |
| `ui/filters.py` | `presentation/components/filters.py` |
| `ui/formatting.py` | `presentation/formatting.py` or components/formatting depending ownership |
| `ui/theme.py` | `presentation/theme.py` |
| `ui/downloads.py` | presentation component/action ownership |
| `ui/lot_detail_dialog.py` | Investments page/component ownership |

## Presentation — Charts

| Current | Candidate target |
|---|---|
| `ui/charts.py` | `presentation/charts/{base,general}.py` or retain one base module plus domain modules |
| `ui/charts_income.py` | `presentation/charts/household/income.py` |
| `ui/charts_expense.py` | `presentation/charts/household/expense.py` |
| `ui/charts_budget_cashflow.py` | `presentation/charts/household/{budget,cashflow}.py` if cleanly separable |
| `ui/charts_transactions.py` | `presentation/charts/household/transactions.py` |
| `ui/charts_wealth.py` | `presentation/charts/wealth/` or single `wealth.py` depending final size |
| `ui/charts_investments.py` | `presentation/charts/investments/{allocation,performance,lots,tax}.py` |
| `ui/charts_investments_evidence.py` | `presentation/charts/investments/evidence.py` |
| `ui/charts_tax.py` | `presentation/charts/tax/` grouped by current tabs |
| `ui/charts_fire.py` | `presentation/charts/fire.py` unless size warrants submodules |
| `ui/charts_operations.py` | `presentation/charts/operations/` grouped by current tabs |
| `ui/charts_explorer.py` | `presentation/charts/explorer.py` |
| `ui/charts_diagrams.py` | retain as diagram-specific shared module if genuinely cross-domain |

## Presentation — Pages

| Current | Candidate target |
|---|---|
| `pages/overview.py` | `presentation/pages/overview/{page,sections}.py` |
| `pages/household.py` | `presentation/pages/household/{page,income,expense,budget_cashflow}.py` |
| `pages/household_transactions.py` | `presentation/pages/household/transactions.py` |
| `pages/wealth.py` | `presentation/pages/wealth/{page,sections}.py` only if useful |
| `pages/investments.py` | `presentation/pages/investments/{page,overview,performance,lots}.py` |
| `pages/investments_evidence.py` | `presentation/pages/investments/evidence.py` |
| `pages/tax.py` | `presentation/pages/tax/{page,breakdown,reconciliation,events}.py` |
| `pages/fire.py` | `presentation/pages/fire/{page,trajectory,sandbox,runway,provenance}.py` if size warrants |
| `pages/operations.py` | `presentation/pages/operations/{page,runs,sources,providers,forensics,dialogs}.py` |
| `pages/explorer.py` | `presentation/pages/explorer/{page,catalog,guided,saved_views_sql}.py` |
| `pages/reports.py` | `presentation/pages/reports/{page,gallery,result,history,export_actions}.py` |
| `pages/report_editor_ui.py` | Reports page/editor ownership |

## Reports

| Current | Candidate target |
|---|---|
| `reports/exporters.py` | `reports/exporters/{common,pdf,image,xlsx_csv}.py` only along existing format responsibilities |
| `reports/pptx_exporter.py` | `reports/exporters/pptx.py` |
| `reports/service.py` | retain as `reports/service.py` unless clear split emerges |
| `reports/registry.py` | retain |
| `reports/registry_core.py` | review for merge/split based on ownership, not naming symmetry |
| `reports/templates/*` | retain domain template structure unless files have mixed ownership |

## Migration constraints

1. Old import paths may temporarily re-export new owners.
2. Transitional re-exports must delegate only.
3. Compatibility layers receive a removal owner.
4. No migration may alter user-visible output.
5. No target path is mandatory if implementation evidence shows the current module is already cohesive.


# Exhaustive v1.5.2 Source Disposition

This appendix closes the Phase 02 requirement that every one of the 113 production Python files has an explicit target disposition.

Legend:

- **Retain** — keep responsibility/file unless relocation follows package ownership.
- **Relocate** — mechanical move into target package.
- **Split** — decompose by existing responsibilities.
- **Review** — inspect during owning phase; no split is presumed.
- **Compatibility** — temporary re-export/facade may remain during migration.

## Package roots and runtime/application files

| Current file | Disposition | Target / rationale |
|---|---|---|
| `__init__.py` | Retain | package facade/version; update exports only after migrations settle |
| `__main__.py` | Retain | package execution entry point; update import path mechanically if needed |
| `app.py` | Split | application actions + presentation shell composition |
| `cli.py` | Relocate | `runtime/cli.py` |
| `context.py` | Review/Split | `application/context.py`; `session.py` only if ownership remains clear |
| `profile.py` | Relocate/Review | application/profile ownership; preserve validation semantics |
| `resources.py` | Relocate | `runtime/resources.py` if relocation improves ownership |
| `server.py` | Relocate | `runtime/server.py` |
| `state.py` | Split | `persistence/` by existing persisted concept |
| `tray.py` | Relocate | `runtime/tray.py` |

## Analytics

| Current file | Disposition | Target / rationale |
|---|---|---|
| `analytics/__init__.py` | Compatibility | stable public re-exports while domain packages migrate |
| `analytics/explorer.py` | Relocate | `analytics/explorer/service.py` or equivalent |
| `analytics/explorer_models.py` | Relocate | `analytics/explorer/models.py` |
| `analytics/explorer_queries.py` | Relocate/Review | `analytics/explorer/queries.py`; split only if existing responsibilities justify it |
| `analytics/fire.py` | Relocate | `analytics/fire/service.py`; no automatic split |
| `analytics/fire_models.py` | Relocate | `analytics/fire/models.py` |
| `analytics/fire_queries.py` | Relocate | `analytics/fire/queries.py`; no automatic split |
| `analytics/household.py` | Split | `analytics/household/service.py` plus existing subdomain assembly responsibilities |
| `analytics/household_budget_cashflow_queries.py` | Split/Review | budget/cashflow modules only where shared rules allow clean extraction |
| `analytics/household_expense_queries.py` | Relocate | `analytics/household/expense.py` or `expense_queries.py` |
| `analytics/household_models.py` | Relocate | `analytics/household/models.py` |
| `analytics/household_queries.py` | Relocate | income query ownership under `analytics/household/` |
| `analytics/household_transaction_queries.py` | Relocate | `analytics/household/transactions.py` |
| `analytics/investments.py` | Relocate/Split | `analytics/investments/service.py`; extract only existing service responsibilities |
| `analytics/investments_evidence_queries.py` | Relocate | `analytics/investments/evidence.py` |
| `analytics/investments_models.py` | Relocate | `analytics/investments/models.py` |
| `analytics/investments_queries.py` | Split | allocation/performance/lots existing query families |
| `analytics/operations.py` | Relocate/Split | `analytics/operations/service.py` |
| `analytics/operations_models.py` | Relocate | `analytics/operations/models.py` |
| `analytics/operations_queries.py` | Split | runs/sources/providers/forensics/payloads |
| `analytics/overview.py` | Relocate/Split | `analytics/overview/service.py`; helper extraction only where current responsibility is distinct |
| `analytics/overview_models.py` | Relocate | `analytics/overview/models.py` |
| `analytics/overview_queries.py` | Relocate/Review | `analytics/overview/queries.py`; split only if a real query-family boundary remains necessary |
| `analytics/tax.py` | Relocate | `analytics/tax/service.py`; keep cohesive |
| `analytics/tax_models.py` | Relocate | `analytics/tax/models.py` |
| `analytics/tax_queries.py` | Relocate/Review | `analytics/tax/queries.py`; no symmetry-driven split |
| `analytics/wealth.py` | Relocate | `analytics/wealth/service.py`; keep cohesive |
| `analytics/wealth_models.py` | Relocate | `analytics/wealth/models.py` |
| `analytics/wealth_queries.py` | Relocate/Review | `analytics/wealth/queries.py`; no symmetry-driven split |

## Data

| Current file | Disposition | Target / rationale |
|---|---|---|
| `data/__init__.py` | Compatibility | explicit data public API during migration |
| `data/cache.py` | Retain/Relocate | remain focused cache owner; no package unless scope warrants |
| `data/catalog.py` | Split | catalog models/surfaces/discovery/compatibility/provenance/facade |
| `data/control_plane_reader.py` | Relocate | `data/control_plane/reader.py` |
| `data/duckdb_reader.py` | Relocate | `data/duckdb/reader.py` |
| `data/errors.py` | Retain | focused data-boundary errors |
| `data/exports.py` | Retain/Review | split only if multiple current export/stream responsibilities justify it |
| `data/log_reader.py` | Retain/Relocate | dedicated reader; package only if useful |

## Semantic

| Current file | Disposition | Target / rationale |
|---|---|---|
| `semantic/__init__.py` | Compatibility | stable semantic public exports during migration |
| `semantic/datasets.py` | Split/Review | models/registry/definitions if this reduces real responsibility density |
| `semantic/filters.py` | Retain | currently cohesive; relocate only if package layout requires |
| `semantic/guided_metrics.py` | Relocate/Review | stay with semantic metric/guided ownership |
| `semantic/metrics.py` | Split/Review | models/registry/definitions only if implementation remains coherent |
| `semantic/periods.py` | Split | models/resolver/formatting/query protocol by existing responsibility |

## Pages

| Current file | Disposition | Target / rationale |
|---|---|---|
| `pages/__init__.py` | Compatibility | page entry-point re-exports while migration proceeds |
| `pages/explorer.py` | Split | `presentation/pages/explorer/` by catalog/guided/current page concerns |
| `pages/explorer_views.py` | Relocate/Review | Explorer page package; retain existing view responsibility |
| `pages/fire.py` | Split/Review | FIRE page package; split trajectory/sandbox/runway/provenance only if useful |
| `pages/household.py` | Split | Household page package by income/expense/budget-cashflow |
| `pages/household_transactions.py` | Relocate | Household transactions page module |
| `pages/investments.py` | Split | Investments page package by overview/performance/lots |
| `pages/investments_evidence.py` | Relocate | Investments realized/evidence page ownership |
| `pages/operations.py` | Split | Operations page package by runs/sources/providers/forensics/dialogs |
| `pages/overview.py` | Relocate/Review | Overview page package; modest split only |
| `pages/report_editor_ui.py` | Relocate | Reports presentation/editor ownership |
| `pages/reports.py` | Split | Reports page package by block render/gallery/history/export actions |
| `pages/tax.py` | Split | Tax page package by breakdown/reconciliation/events |
| `pages/wealth.py` | Relocate/Review | Wealth page package; preserve cohesion unless clear split |

## UI / presentation helpers and charts

| Current file | Disposition | Target / rationale |
|---|---|---|
| `ui/__init__.py` | Compatibility | presentation re-exports during migration |
| `ui/cards.py` | Relocate | `presentation/components/cards.py` |
| `ui/charts.py` | Split | shared chart infrastructure + existing general builders |
| `ui/charts_budget_cashflow.py` | Relocate/Review | Household chart ownership; split budget/cashflow only if clean |
| `ui/charts_diagrams.py` | Retain/Relocate | shared diagram builder ownership if genuinely cross-domain |
| `ui/charts_expense.py` | Relocate | Household/expense charts |
| `ui/charts_explorer.py` | Relocate | Explorer charts |
| `ui/charts_fire.py` | Relocate/Review | FIRE charts; split only if size/responsibility warrants |
| `ui/charts_income.py` | Relocate | Household/income charts |
| `ui/charts_investments.py` | Split | Investments allocation/performance/lots existing groups |
| `ui/charts_investments_evidence.py` | Relocate | Investments evidence charts |
| `ui/charts_operations.py` | Split/Review | Operations charts grouped by current tabs only if useful |
| `ui/charts_tax.py` | Split | Tax charts grouped by current tab responsibilities |
| `ui/charts_transactions.py` | Relocate | Household transaction charts |
| `ui/charts_wealth.py` | Split/Review | Wealth chart package only where current groups justify it |
| `ui/downloads.py` | Relocate | presentation download action/component ownership |
| `ui/filters.py` | Relocate | `presentation/components/filters.py` |
| `ui/formatting.py` | Relocate | presentation formatting ownership |
| `ui/lot_detail_dialog.py` | Relocate | Investments presentation/dialog ownership |
| `ui/tables.py` | Relocate | `presentation/components/tables.py` |
| `ui/theme.py` | Relocate | presentation theme; preserve exact values/CSS |

## Reports core modules

| Current file | Disposition | Target / rationale |
|---|---|---|
| `reports/__init__.py` | Compatibility | stable report public API |
| `reports/comparison.py` | Retain | current report comparison ownership unless Phase 11 proves overlap |
| `reports/editor.py` | Retain/Review | report-definition editing logic |
| `reports/exporters.py` | Split | format-specific export responsibilities |
| `reports/models.py` | Retain | report domain models |
| `reports/pptx_exporter.py` | Relocate | `reports/exporters/pptx.py` |
| `reports/registry.py` | Retain | compact registry/bootstrap |
| `reports/registry_core.py` | Review | retain/simplify only after ownership inspection; no forced merge |
| `reports/service.py` | Retain | cohesive report execution/context service unless evidence says otherwise |

## Report templates

All current report-template files retain their domain template responsibility under `reports/templates/` unless Phase 11 identifies mixed ownership inside a specific file. No template is renamed or regrouped merely for symmetry.

| Current file | Disposition |
|---|---|
| `reports/templates/__init__.py` | Retain |
| `reports/templates/cashflow.py` | Retain |
| `reports/templates/currency.py` | Retain |
| `reports/templates/evidence.py` | Retain |
| `reports/templates/expense.py` | Retain |
| `reports/templates/financial_year.py` | Retain |
| `reports/templates/fire.py` | Retain |
| `reports/templates/forensic.py` | Retain |
| `reports/templates/income.py` | Retain |
| `reports/templates/investment_tax.py` | Retain |
| `reports/templates/monthly.py` | Retain |
| `reports/templates/operations.py` | Retain |
| `reports/templates/performance.py` | Retain |
| `reports/templates/portfolio.py` | Retain |
| `reports/templates/tax_position.py` | Retain |
| `reports/templates/wealth.py` | Retain |

## Exhaustive-map acceptance rule

Phase 02 implementation must reconcile this appendix against the actual v1.5.2 source tree.

Required assertion:

```text
count(source .py files) == count(explicitly dispositioned source .py files) == 113
```

If the baseline tree changes before implementation begins, regenerate the inventory and explain the delta rather than silently inheriting stale counts.
