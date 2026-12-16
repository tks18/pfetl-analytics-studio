# Phase 09 — Page & Workspace Structural Refactor

**Programme baseline:** v1.5.2  
**Allowed intentional product change:** **NONE**  
**Depends on:** Phase 08  
**Gate:** Gate B closes after this phase

## 1. Objective

Decompose oversized workspace/page modules into explicit page packages while preserving exact NiceGUI composition, interaction, async behaviour, visible copy, and chart/table ordering.

This is the highest visual-regression-risk phase. Structural purity never outranks parity.

## 2. Current page inventory

### Overview
`pages/overview.py` — ~619 lines

Functions include:

- `_tone_from_name`
- `_format_kpi_card_inputs`
- `_render_kpi_strip`
- `_render_attribution_bridge`
- `_build_overview_money_flow_sankey`
- `_build_overview_fire_gauge`
- `_render_health_footer`
- `_render_overview_body`
- `render_overview_page`

### Household
`pages/household.py` — ~1,478 lines

Existing functional groups:

- income KPI/body/drill/tab;
- expense body/tab;
- budget health;
- budget/cashflow body/tab;
- page shell.

`pages/household_transactions.py` — ~775 lines:
- transaction filter state;
- row formatting;
- CSV export;
- detail dialog;
- body/tab.

### Wealth
`pages/wealth.py` — ~679 lines:
- KPI grid;
- asset detail dialog;
- body;
- page.

### Investments
`pages/investments.py` — ~1,427 lines:
- page shell;
- overview tab;
- overview body;
- KPI grid;
- chart card;
- detail stat;
- allocation table;
- holdings table;
- performance tab;
- segment table;
- FX table;
- alpha leaderboard;
- lots tab.

`pages/investments_evidence.py` — ~619 lines:
- realized tab;
- evidence tab;
- shared helpers.

### Tax
`pages/tax.py` — ~1,365 lines:
- page shell;
- breakdown loader/body;
- reconciliation loader/body;
- events loader/body;
- multi-FY comparison;
- FY parameter card;
- KPI/chart helpers.

### FIRE
`pages/fire.py` — ~859 lines:
- KPI grid;
- trajectory;
- sensitivity sandbox;
- runway;
- provenance;
- page shell.

### Operations
`pages/operations.py` — ~1,691 lines:
- KPI grid;
- run drawer;
- file-event drawer;
- failure drawer;
- warehouse section;
- sources tab;
- providers tab;
- forensic event drawer;
- tree adapter;
- forensics tab;
- page shell.

### Explorer
`pages/explorer.py` — ~1,302 lines:
- catalog overview;
- surface filter bar;
- surface preview;
- catalog tab;
- guided result rendering;
- guided builder;
- guided tab;
- page shell;
- `_GuidedRecipe`.

### Reports
`pages/reports.py` — ~1,226 lines:
- report-block rendering;
- result rendering;
- gallery pagination;
- catalog cards;
- history;
- guards/header;
- export path;
- initial state;
- run options;
- preview overrides;
- provenance banner;
- synchronous export trigger;
- page shell.

## 3. Target page ownership

Candidate structure:

```text
presentation/pages/
├── overview/
├── household/
├── wealth/
├── investments/
├── tax/
├── fire/
├── operations/
├── explorer/
└── reports/
```

Each package must retain one obvious public page entry point.

Example:

```text
household/
├── page.py
├── income.py
├── expense.py
├── budget_cashflow.py
└── transactions.py
```

The exact split should follow current function groups.

## 4. Page boundary rule

Page modules may own:

- NiceGUI composition;
- workspace-local UI state;
- presentation formatting;
- async load callbacks;
- dialogs/drawers;
- mapping typed analytics models into rows/cards/widgets.

They should not own:

- new SQL;
- new analytical calculations;
- Core financial logic;
- global data-access policy.

Do not move current formatting logic out merely because it could theoretically be shared. Share only if it is already duplicated and semantically identical.

## 5. Async behaviour preservation

Several pages use `asyncio`, `nicegui.run`, generation counters, or running-loop checks.

Preserve:

- loading state timing semantics;
- stale-result prevention already present;
- callback order;
- tab-load behaviour;
- error propagation/display;
- current caching behaviour.

Do not introduce a new loading coordinator.

## 6. Workspace-specific target guidance

### Overview
Likely modest split:
- `page.py`;
- `sections.py` or targeted section modules.

Do not over-split 619 lines.

### Household
Strong split:
- page;
- income;
- expense;
- budget/cashflow;
- transactions.

Preserve `render_transactions_tab` behaviour exactly.

### Wealth
May remain mostly one page file after relocation if cohesive. Dialog may split only if it materially clarifies ownership.

### Investments
Strong split:
- page/shell;
- overview/allocation;
- performance;
- lots;
- realized/evidence.

### Tax
Strong split aligned with current tabs:
- page;
- breakdown;
- reconciliation;
- events/harvesting;
- possibly shared presentation helpers.

### FIRE
Split only if it reduces real page responsibility:
- trajectory;
- sandbox;
- runway;
- provenance.

### Operations
Strong split:
- page;
- runs;
- sources;
- providers;
- forensics;
- dialogs.

### Explorer
Likely:
- page;
- catalog;
- guided;
- saved-view/SQL presentation if current code supports clean extraction.

### Reports
Likely:
- page;
- block rendering;
- gallery;
- history;
- export actions.

## 7. Visible copy preservation

Strings displayed to the user are part of the regression contract.

Do not casually change:

- headings;
- chart titles;
- subtitles;
- tooltip text;
- table titles;
- badges;
- empty/error text;
- descriptions;
- drawer labels;
- button labels.

Mechanical import/file moves must not become copy-edit passes.

## 8. Render-order preservation

Preserve exact order of:

- KPI cards;
- chart rows;
- chart pairs;
- tables;
- sections;
- tabs;
- provenance/source notes.

This is specifically designed to prevent the Overview regression observed in the previous programme.

## 9. Compatibility

Public entry points such as:

- `render_overview_page`;
- `render_household_page`;
- `render_investments_page`;
- etc.

should remain stable through re-export or updated central route registration.

The shell should not care how a page is internally decomposed.

## 10. Testing

Required per workspace:

- route renders;
- expected tabs/order;
- major visible section order;
- chart-builder invocation set/order where practical;
- representative table column definitions;
- dialog/drawer smoke;
- async error/empty/loading state;
- screenshot/visual baseline.

High-risk visual comparison:
- Overview;
- Household;
- Investments;
- Tax;
- Operations;
- Explorer;
- Reports.

## 11. Migration order

Recommended:

1. Overview
2. Wealth
3. FIRE
4. Household
5. Tax
6. Investments
7. Explorer
8. Operations
9. Reports

After each workspace:
- focused tests;
- visual parity;
- no pending "we'll fix layout later".

## 12. Gate B requirements

Gate B closes only when Phases 05–09 are proven together:

- Data migrated;
- Semantic migrated;
- Analytics migrated;
- UI/Charts migrated;
- Pages migrated;
- user-visible v1.5.2 parity intact.

If Gate B detects visual divergence, Phase 10 does not begin until resolved.

## 13. Acceptance criteria

- [ ] Every workspace has an obvious page entry point.
- [ ] Large page modules are split by current responsibility where justified.
- [ ] Smaller pages are not fragmented unnecessarily.
- [ ] Route/tab/section order matches baseline.
- [ ] Visible text matches baseline.
- [ ] Existing async/callback behaviour matches baseline.
- [ ] No new query/analytical logic exists in presentation.
- [ ] Visual baselines pass.
- [ ] Gate B certifies no intentional product change.
## 14. Completion evidence

For every workspace record:

- original page module(s) and final owners;
- route/tab/section-order parity result;
- visible-copy parity result;
- interaction/async smoke result;
- representative visual-regression result;
- compatibility page entry points retained/removed.

Phase-level completion records Gate B certification, full quality-gate result, and implementation commit SHA.

