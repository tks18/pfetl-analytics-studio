# Phase 01 — Refactor Constitution & Regression Baseline

**Programme baseline:** v1.5.2  
**Allowed intentional product change:** **NONE**  
**Depends on:** none  
**Gate contribution:** Gate A

## 1. Objective

Create a concrete, testable golden master for the existing v1.5.2 product before any structural code movement begins.

This phase exists because the previous Studio 2.0 programme allowed architecture work and product evolution to proceed together. That made regressions difficult to distinguish from intentional changes. This programme reverses that model: v1.5.2 behaviour is authoritative, and structural work must prove equivalence against it.

No production refactor is permitted in this phase.

## 2. Current product surface to preserve

The baseline must cover all nine routes defined by `NAV_ROUTES` in `context.py`:

1. Overview
2. Household
3. Wealth
4. Investments
5. Tax
6. FIRE
7. Operations
8. Explorer
9. Reports

It must also cover shell behaviour currently owned by `app.py`, including:

- profile loading and persistence;
- recent/saved profile rendering;
- native and in-app TOML selection;
- navigation drawer;
- run selection;
- analytical period toolbar;
- global filter toolbar;
- profile diagnostics;
- compatibility/lock banners;
- route dispatch;
- shell header.

## 3. Archaeology inputs

Use `archaeology-snapshot.md` as the inventory starting point.

High-risk presentation modules requiring explicit baseline coverage include:

- `pages/operations.py` — ~1,691 lines;
- `pages/household.py` — ~1,478 lines;
- `pages/investments.py` — ~1,427 lines;
- `pages/tax.py` — ~1,365 lines;
- `pages/explorer.py` — ~1,302 lines;
- `pages/reports.py` — ~1,226 lines;
- `pages/fire.py` — ~859 lines;
- `pages/wealth.py` — ~679 lines;
- `pages/overview.py` — ~619 lines.

High-risk chart modules:

- `ui/charts.py` — ~1,337 lines;
- `ui/charts_investments.py` — ~1,451 lines;
- `ui/charts_wealth.py` — ~1,224 lines;
- `ui/charts_tax.py` — ~1,125 lines.

## 4. Required baseline inventory

Create a machine-readable or test-fixture-backed inventory where practical.

For every workspace record:

- route ID and path;
- tab IDs, labels, and order;
- visible section order;
- KPI IDs/labels/order;
- chart builder functions used;
- table column definitions and ordering;
- dialogs/drawers;
- filter fields consumed;
- report or export actions;
- expected empty/error/loading states.

### Overview
Baseline at minimum:

- KPI strip;
- net-worth attribution bridge;
- money-flow Sankey;
- FIRE gauge;
- health/footer state;
- period/comparison effects.

### Household
Baseline:

- Income tab;
- Expense tab;
- Budget & Cashflow tab;
- Transactions tab;
- category tables;
- Silver transaction drill;
- CSV export;
- transaction detail dialog.

### Wealth
Baseline:

- KPI grid;
- balance-sheet/asset views;
- attribution;
- liquidity;
- asset detail dialog;
- all wealth-specific charts.

### Investments
Baseline:

- Overview/Allocation;
- Performance/Benchmark;
- Lots;
- Realized/Reconciliation;
- Evidence;
- holdings and allocation tables;
- FX table;
- alpha leaderboard;
- lot detail and evidence interactions.

### Tax
Baseline:

- FY overview;
- income-head breakdown;
- reconciliation;
- events/harvesting;
- multi-FY comparisons;
- parameter card;
- all current tax charts.

### FIRE
Baseline:

- trajectory;
- sensitivity sandbox;
- runway;
- provenance;
- rule snapshot display.

### Operations
Baseline:

- Runs & Sync Health;
- Sources & Artifacts;
- Providers & Failures;
- Forensics & Evidence;
- run drawer;
- file-event drawer;
- failure drawer;
- forensic-event drawer;
- payload download behaviour.

### Explorer
Baseline:

- catalog overview;
- surface preview;
- surface filters;
- guided analytics builder;
- guided result rendering;
- saved views;
- read-only SQL flow.

### Reports
Baseline:

- built-in catalog;
- custom report editor integration;
- block rendering;
- history;
- historical run options;
- preview overrides;
- provenance-change warnings;
- PDF/PPTX/XLSX/CSV/PNG/SVG export paths.

## 5. Characterization strategy

Use the strongest stable assertion available for each behaviour.

Preferred hierarchy:

1. deterministic object equality;
2. typed model equality;
3. normalized dict/JSON equality;
4. SQL/result fixture equality;
5. Plotly figure JSON equality after removing known nondeterministic fields;
6. DOM/widget structure or component contract checks;
7. screenshot/visual comparison;
8. documented manual comparison where automation is impractical.

Do not rely solely on screenshot tests when stronger semantic assertions are available.

## 6. Plotly golden-master requirements

For representative charts, capture normalized figure payloads from existing builders.

Normalization may remove only demonstrably nondeterministic fields. It must not remove:

- trace type;
- x/y values;
- labels;
- names;
- customdata;
- hover templates;
- marker/line colours;
- axis configuration;
- title/subtitle;
- legend;
- annotations;
- shapes;
- chart height/width semantics.

The goal is to detect "same data, different-looking chart" regressions.

## 7. Analytics baseline requirements

For representative profiles/fixtures, capture outputs from:

- `OverviewService`;
- `HouseholdAnalytics`;
- `WealthAnalytics`;
- `InvestmentAnalytics`;
- `TaxAnalytics`;
- `FireAnalytics`;
- Operations analytics;
- Explorer semantic execution.

Preserve:

- model fields;
- value/null distinction;
- tuple/list ordering;
- status flags;
- availability indicators;
- comparison values;
- source/provenance fields.

## 8. Existing defects policy

If the baseline reveals a current defect:

- document it;
- write a characterization test if stable;
- do not fix it in this programme unless separately approved;
- do not silently change the expected result to a preferred result.

Refactoring is not a bug-fix backdoor.

## 9. Files expected to change

Planning docs, tests, fixtures, visual baselines, and test-only utilities may change.

Production source under `src/pfetl_analytics_studio/` should remain unchanged unless a tiny testability hook is unavoidable. Any such hook requires explicit justification and must preserve behaviour exactly.

## 10. Tests required

At minimum:

- route inventory test;
- workspace/tab inventory test;
- semantic registry snapshot;
- representative analytics snapshots;
- representative Plotly payload snapshots;
- report-template inventory;
- report/export smoke coverage;
- runtime/profile/state smoke coverage;
- full existing test suite.

## 11. Acceptance criteria

- [ ] All nine routes are represented in the regression matrix.
- [ ] All user-visible tabs are recorded in order.
- [ ] Major KPIs/charts/tables/dialogs are mapped to evidence.
- [ ] Representative chart payload baselines exist.
- [ ] Representative analytics model baselines exist.
- [ ] Semantic registry IDs are snapshotted.
- [ ] Built-in report templates and export formats are inventoried.
- [ ] Known nondeterminism is explicitly listed.
- [ ] Known pre-existing defects are documented without repair.
- [ ] Existing 180-test baseline remains green or the exact updated baseline is explained by added characterization tests only.
- [ ] No intentional product change occurred.

## 12. Completion evidence

Phase completion record must contain:

- commit SHA;
- test count;
- baseline fixture locations;
- screenshot/visual baseline locations;
- regression matrix path;
- known nondeterminism list;
- statement: `Production behaviour remains v1.5.2-equivalent.`
