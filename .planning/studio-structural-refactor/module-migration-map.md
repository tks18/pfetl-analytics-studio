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
