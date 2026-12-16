# Phase 08 — UI & Visualization Structural Refactor

**Programme baseline:** v1.5.2  
**Allowed intentional product change:** **NONE**  
**Depends on:** Phase 07  
**Gate contribution:** Gate B

## 1. Objective

Reorganize existing presentation helpers and Plotly chart builders into maintainable ownership units while generating the same UI and the same figures as v1.5.2.

This phase is intentionally the opposite of the previous Studio 2.0 visualization programme.

It does **not** introduce a visualization architecture.

## 2. Current UI topology

Current `ui/` includes:

- `cards.py`
- `tables.py`
- `filters.py`
- `formatting.py`
- `theme.py`
- `downloads.py`
- `lot_detail_dialog.py`
- `charts.py`
- domain chart modules.

Current chart files include:

- `charts_income.py`
- `charts_expense.py`
- `charts_budget_cashflow.py`
- `charts_transactions.py`
- `charts_wealth.py`
- `charts_investments.py`
- `charts_investments_evidence.py`
- `charts_tax.py`
- `charts_fire.py`
- `charts_operations.py`
- `charts_explorer.py`
- `charts_diagrams.py`

## 3. Explicitly forbidden work

Do not add:

- `FigureSpec`;
- typed figure DSL;
- Plotly adapter layer;
- chart-family abstraction;
- semantic visual grammar;
- new design system;
- new interaction framework;
- new tooltip framework;
- new component architecture;
- new responsive layout system.

Those changes are unnecessary to solve the present maintainability problem and previously caused visual regression risk.

## 4. `ui/charts.py` archaeology

Current ~1,337-line module owns both infrastructure and figures.

Infrastructure/helpers:

- `chart_config`
- `currency_ticks`
- `numeric_ticks`
- `studio_plotly_layout`
- `chart_panel`
- navigation callback
- chart protocols/data-shape protocols

Chart builders include:

- net-worth attribution;
- cashflow efficiency;
- deployment flow;
- portfolio return;
- category breakup;
- asset-class mix;
- FIRE trajectory;
- wealth asset split;
- waterfall;
- treemap;
- heatmap.

### Target intent

Separate generic chart-shell/layout utilities from domain/general figure builders only where doing so is mechanical.

Candidate:

```text
presentation/charts/
├── base.py
├── general.py
├── household/
├── wealth/
├── investments/
├── tax/
├── fire.py
├── operations/
└── explorer.py
```

Exact shape is implementation-driven.

## 5. Investments chart archaeology

`ui/charts_investments.py` is ~1,451 lines and contains 30+ builders.

Existing groups are visible in function names.

### Allocation/portfolio
- allocation treemap;
- allocation bars;
- class drift;
- P&L decomposition;
- top holdings;
- risk-return scatter;
- class target drift;
- tax harvest;
- ISIN history;
- gainers/losers;
- active alpha.

### Performance
- XIRR vs benchmark;
- asset vs FX P&L;
- drawdown;
- segment alpha;
- FX impact;
- concentration;
- alpha trend;
- risk-return quadrant.

### Lots/tax
- holding type split;
- harvest recommendations;
- days to LTCG;
- lot alpha scatter;
- pre vs after-tax;
- gain/loss by class;
- LTCG maturity;
- tax if sold;
- harvest priority;
- alpha/LTCG gauges.

Candidate package:

```text
presentation/charts/investments/
├── allocation.py
├── performance.py
├── lots.py
└── evidence.py
```

Do not alter builders while moving them.

## 6. Wealth chart archaeology

`ui/charts_wealth.py` ~1,224 lines with builders for:

- NW comparison;
- currency sunburst;
- organic yield quadrant;
- attribution waterfall;
- group treemap;
- P&L/FX;
- liquidity/debt;
- drawdown;
- currency donut;
- foreign exposure trend;
- book vs market;
- attribution trend;
- liquid vs illiquid;
- growth/drawdown bubble;
- savings vs market;
- foreign P&L.

A package split is allowed if it follows existing analytical groupings. A single `wealth.py` is also acceptable if extraction of shared infrastructure makes it maintainable.

## 7. Tax chart archaeology

`ui/charts_tax.py` ~1,125 lines and 22 builders spanning:

- FY trend;
- composition;
- exposure;
- income-head breakdown;
- source type;
- reconciliation;
- completeness;
- events timeline;
- readiness;
- harvesting;
- effective rate;
- multi-FY views;
- Sankey/quadrant.

Candidate grouping should mirror existing Tax page tabs, not invent new taxonomy.

## 8. Theme and formatting preservation

`ui/theme.py` is ~239 lines and already cohesive.

It currently owns:

- `StudioColor`;
- `ChartColorRole`;
- `apply_studio_theme`.

Preserve exact values and generated CSS.

No token renaming or CSS cleanup.

`formatting.py` should retain all current number/date/currency formatting semantics.

## 9. Component preservation

Existing reusable UI functions such as:

- `kpi_card`;
- `chart_panel`;
- `bounded_data_table`;
- status/empty/loading/error components;
- filter controls;

must keep signatures and rendering behaviour unless internal-only call sites can be migrated atomically with proven parity.

## 10. Figure parity contract

For every moved chart builder, normalized `plotly.graph_objects.Figure.to_plotly_json()` output should remain equal for representative input.

Do not normalize away meaningful fields.

Compare at minimum:

- trace count/order;
- trace type;
- x/y/z;
- labels;
- names;
- hovertemplate;
- customdata;
- marker/line styling;
- colorscales;
- annotations;
- shapes;
- axis config;
- legend;
- title;
- margins;
- height;
- template/paper/plot background settings.

## 11. NiceGUI boundary typing

Raw NiceGUI callback/event payloads may require `Any`.

Policy:

- leave dynamic value at the smallest boundary;
- do not propagate raw event objects into analytics/data/semantic code;
- do not invent event-domain types unless the shape is reused internally.

## 12. Migration sequence

1. Freeze chart payload baselines.
2. Freeze CSS/theme baseline.
3. Extract/move shared chart infrastructure.
4. Migrate smallest domain chart modules.
5. Migrate Wealth/Tax.
6. Split Investments last.
7. Move cards/tables/filters/formatting/theme under presentation ownership.
8. Preserve old `ui` import paths temporarily if needed.
9. Migrate callers.
10. Remove transitional exports only after page phase if necessary.

## 13. Visual regression policy

If any screenshot differs:

- first assume regression;
- compare figure JSON;
- compare theme/CSS;
- compare component class/style strings;
- compare render order.

Do not accept a difference because the new output is "better".

## 14. Acceptance criteria

- [ ] No new visualization framework exists.
- [ ] Existing chart builders retain semantic behaviour.
- [ ] Representative Plotly payloads match baseline.
- [ ] Theme/CSS output matches baseline.
- [ ] Existing component rendering remains equivalent.
- [ ] Investments/Tax/Wealth chart responsibility concentration is reduced where justified.
- [ ] NiceGUI dynamism is localized.
- [ ] No chart, colour, tooltip, layout, title, annotation, or interaction changes.
- [ ] Full visual and functional regression suites pass.
## 15. Completion evidence

Record:

- final component/chart package tree;
- chart builders moved or split, by original function name;
- normalized Plotly payload parity result;
- theme/CSS parity result;
- representative visual-regression result;
- framework-boundary typing exceptions retained;
- compatibility imports retained/removed;
- focused and full test results;
- implementation commit SHA.

