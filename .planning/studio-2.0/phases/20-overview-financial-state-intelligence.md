# Phase 20 - Overview Financial State Intelligence

Status: **Implementation specification**
Estimated implementation effort: **M | 2-3 focused engineering days (FED)**
Batch: **3 - Overview and Household**
Depends on: **Phase 19**
Change type: **analytical + UX enrichment**
Primary question: **What is my current financial state, and is it improving?**

## 1. Objective

Redesign the top half of Overview into a high-density financial-state intelligence layer that communicates current wealth, household performance, portfolio state, tax exposure and FIRE progress immediately, without removing useful secondary metrics.

This phase owns the KPI hierarchy and state/comparison layer. Phase 21 owns deeper attribution, flows and decision diagnostics.

## 2. Analytical jobs

The redesigned state layer must answer:

1. What is my current market net worth?
2. How much income and expense occurred in the selected period?
3. What cash was retained?
4. What proportion of income was saved?
5. How much capital was deployed?
6. What is the portfolio currently worth?
7. What return is the portfolio delivering?
8. How concentrated is it?
9. What indicative tax exposure exists?
10. How close am I to FI?
11. How liquid is the household?
12. How dependent am I on active income?
13. How much of wealth is foreign-currency exposed?
14. Is the selected PFETL run complete/compatible/current?

## 3. Page hierarchy after this phase

Top page structure:

~~~text
Workspace header + period/run/provenance
↓
Financial State Hero Strip
↓
Household Performance Strip
↓
Portfolio & Wealth Strip
↓
Risk / Tax / FIRE Strip
↓
Compact diagnostics / completeness
↓
Phase-21 deeper analysis sections
~~~

The user should understand the financial state before scrolling into attribution visuals.

## 4. Hero KPI group

### KPI OVR-STATE-01: Market Net Worth

- Stable ID: `market_net_worth`
- Source: `gold.core_monthly_fact.Total_Net_Worth_Market`
- Grain: latest monthly observation within selected period
- Aggregation: LATEST
- Format: currency
- Comparison: selected comparison closing NW; fallback MoM where current behaviour does
- Positive direction: increase generally positive, but tooltip must not equate all increases with financial health
- Tooltip:
  - exact amount,
  - comparison amount,
  - delta amount,
  - delta percent,
  - book NW,
  - unrealized cushion,
  - as-of date,
  - source
- Drill: Wealth
- Null: "Unavailable", never 0

### KPI OVR-STATE-02: Net Cashflow

- ID: `net_cashflow`
- Source: `gold.core_monthly_fact.Net_Cashflow_Month` / selected-period additive flow
- Aggregation: SUM over valid selected period
- Format: currency
- Comparison: equivalent prior period
- Positive direction: positive
- Tooltip:
  - income,
  - expense,
  - net,
  - comparison,
  - selected period
- Drill: Household Cashflow

### KPI OVR-STATE-03: Savings Rate

- ID: `savings_rate`
- Source: authoritative Gold efficiency/core flow field currently used
- Aggregation: period-authoritative ratio, not average of monthly percentages unless Core field semantics explicitly define it
- Format: percent
- Comparison: comparison-period savings rate
- Positive direction: higher
- Drill: Household Cashflow/Budget

### KPI OVR-STATE-04: FI Coverage

- ID: `fi_coverage`
- Source: `gold.wealth_fire_analytics`
- Aggregation: LATEST
- Format: percent
- Target: 100%
- Comparison: prior equivalent/latest prior observation
- Positive direction: higher
- Tooltip:
  - current FI coverage,
  - target corpus,
  - current implied corpus,
  - Monte Carlo success probability if available
- Drill: FIRE

These four form the highest-emphasis strip.

## 5. Household performance group

### KPI OVR-HH-01: Total Income

- ID: `total_income`
- Source: `gold.core_monthly_fact.Total_Income` or authoritative income breakup under active filters
- Aggregation: SUM
- Format: currency
- Comparison: equivalent prior period
- Positive direction: contextual, not universally positive
- Breakups:
  - active,
  - passive,
  - taxable/non-taxable where available without clutter
- Drill: Household Income

### KPI OVR-HH-02: Total Expense

- ID: `total_expense`
- Source: `gold.core_monthly_fact.Total_Expense` or filtered expense total
- Aggregation: SUM
- Format: currency
- Comparison: equivalent prior period
- Positive direction: lower generally favorable
- Breakups:
  - core,
  - non-core
- Drill: Household Expense

### KPI OVR-HH-03: Capital Deployment

- ID: `net_investment_flow`
- Source: cashflow efficiency / Core authoritative deployment field
- Format: currency
- Comparison: prior period
- Positive direction: contextual
- Tooltip:
  - deployed capital,
  - retained cash,
  - savings base,
  - deployment share if derivable from authoritative values
- Drill: Household Cashflow / Investments

### KPI OVR-HH-04: Passive Coverage

- ID: existing passive-coverage ID
- Source: `gold.cashflow_efficiency_analytics`
- Format: percent/ratio as current semantic definition
- Positive direction: higher
- Tooltip:
  - passive income,
  - core expenses,
  - coverage
- Drill: Household Income/Expense

### KPI OVR-HH-05: Active Dependency

- ID: existing active-dependency ID
- Source: `gold.cashflow_efficiency_analytics`
- Format: percent
- Positive direction: lower dependency
- Drill: Household Income

### KPI OVR-HH-06: Liquidity Runway

- ID: `liquidity_runway`
- Source: authoritative Gold efficiency/wealth metric
- Format: months
- Positive direction: higher within sensible context
- Drill: Wealth

These should render as compact cards after the hero strip.

## 6. Portfolio & wealth group

### KPI OVR-INV-01: Portfolio Market Value

- ID: `portfolio_value`
- Source: `gold.investment_by_portfolio` / current authoritative portfolio summary
- Aggregation: LATEST
- Format: currency
- Comparison: period-close comparison
- Drill: Investments

### KPI OVR-INV-02: Portfolio XIRR

- ID: `portfolio_xirr`
- Source: authoritative portfolio XIRR
- Aggregation: LATEST/non-additive
- Format: percent
- Comparison:
  - benchmark XIRR,
  - active return if available
- Positive direction: relative to benchmark matters more than sign alone
- Tooltip:
  - portfolio XIRR,
  - benchmark XIRR,
  - active return,
  - as-of date,
  - period-close vs latest context
- Drill: Investments Performance

### KPI OVR-INV-03: Concentration / HHI

- ID: `portfolio_hhi`
- Source: investment portfolio summary
- Format: ratio/index/current semantic format
- Positive direction: lower concentration generally better
- Tooltip:
  - HHI,
  - effective holdings if available,
  - top-weight share if available
- Drill: Investments Risk

### KPI OVR-WEALTH-01: Book vs Market

- ID: existing book-vs-market ID
- Source: `gold.core_monthly_fact`
- Format: currency/percent according to current semantics
- Tooltip:
  - book NW,
  - market NW,
  - unrealized cushion
- Drill: Wealth

### KPI OVR-WEALTH-02: Liquid / Illiquid Mix

- ID: existing liquid/illiquid ID
- Source: wealth asset breakdown
- Format: percentage/composition
- Drill: Wealth

### KPI OVR-WEALTH-03: Foreign Exposure

- ID: `foreign_exposure`
- Source: investment/wealth currency exposure authoritative mart
- Format: percent
- Null: unknown != zero
- Drill: Investments / Wealth FX

## 7. Risk, Tax and FIRE group

### KPI OVR-RISK-01: Indicative Tax Exposure

- ID: `indicative_tax_exposure`
- Source: `gold.tax_financial_year_summary`
- Format: currency
- Completeness:
  - display incomplete badge if ledger/investment tax estimates incomplete
- Tooltip:
  - total indicative exposure,
  - estimated ledger tax,
  - estimated investment tax,
  - unrealized tax,
  - harvestable savings,
  - missing estimate counts
- Drill: Tax

### KPI OVR-RISK-02: Wealth Origin

Retain existing wealth-origin diagnostic.

Represent the relative contribution of:

- savings,
- market return,
- residual/other attribution

for the current period or defined window.

Prefer a compact comparison/mini-bar presentation rather than a full KPI if that communicates composition better.

### KPI OVR-RISK-03: Data / Run Health

Retain existing PFETL health summary but move it out of the financial KPI strip.

Show:

- run status,
- selected run,
- Core version,
- compatibility,
- surface coverage,
- profile drift.

This is operational context, not financial performance.

## 8. KPI hierarchy rule

Do not render 18 equal-sized cards.

Use hierarchy:

- 4 hero KPIs,
- 5-6 household compact KPIs,
- 5-6 portfolio/wealth compact KPIs,
- tax/FIRE/health diagnostics.

Density is preserved through hierarchy, not deletion.

## 9. Comparison display standard

Every comparison-capable KPI should use the standardized comparison model from Phase 15.

Do not manually create comparison strings in Overview.

Comparison labels must identify:

- MoM,
- vs prior FY,
- vs comparison period,
- vs benchmark,
- vs target.

## 10. Status/completeness badges

Use explicit badges for:

- partial period,
- tax incomplete,
- benchmark unavailable,
- data stale/unavailable,
- profile drift,
- incompatible surface.

No red/green color alone.

## 11. Mini-visual support

Where the component system supports sparklines/microcharts, the following may use them:

- NW,
- net cashflow,
- savings rate,
- portfolio value,
- FI coverage.

The sparkline source is the existing typed time series.

Do not query separately for sparklines.

## 12. Responsive behaviour

### Wide desktop

- 4 hero cards in one row,
- compact groups in 3-4 column grids.

### Standard laptop

- hero 2x2,
- compact cards 3 per row.

### Narrow

- 1-2 per row,
- preserve all KPIs,
- no deletion.

## 13. Information-preservation mapping

All existing Overview KPIs must be mapped as:

- retained in same role,
- retained but repositioned,
- merged into richer card,
- converted into diagnostic strip.

No silent removal.

The implementation must create this matrix before changing layout.

## 14. Analytical tests

For every KPI:

- source value fixture,
- null fixture,
- comparison fixture,
- partial-period fixture where relevant,
- filter fixture where relevant,
- completeness fixture for tax.

## 15. UX tests

Verify:

- hierarchy renders correctly at wide/narrow breakpoints,
- unavailable values display correctly,
- comparison labels correct,
- drill targets route correctly,
- methodology disclosure shows source.

## 16. Acceptance criteria

- [ ] hero KPI hierarchy implemented;
- [ ] household KPI group implemented;
- [ ] portfolio/wealth KPI group implemented;
- [ ] tax/FIRE/risk group implemented;
- [ ] all current useful KPI questions preserved;
- [ ] no equal-card wall;
- [ ] comparison semantics explicit;
- [ ] null/completeness states truthful;
- [ ] sparkline data reuses existing snapshot;
- [ ] responsive layouts preserve information;
- [ ] information-preservation matrix complete;
- [ ] all KPI source/aggregation tests pass;
- [ ] no Core methodology duplicated;
- [ ] full quality gate passes.

## 17. Completion evidence

Provide:

- KPI specification matrix,
- old-to-new KPI mapping,
- wide/narrow screenshots,
- analytical fixture test report,
- query-count report showing no KPI query explosion.

## 18. Non-goals

Do not add deeper attribution, Sankey redesign, or trend/composition sections here.

Phase 20 makes the financial state legible. Phase 21 explains why.
