# Phase 31 - Wealth Risk & Growth Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-3.5 focused engineering days (FED)**
Batch: **4 - Wealth and Investments**
Depends on: **Phase 30**
Primary analytical question: **Which assets are growing productively, which are drawing down, and where is household wealth risk concentrated?**

## 1. Objective

Complete Wealth by adding asset-level growth, drawdown, yield and risk diagnostics.

This phase must distinguish:

- growth due to contribution,
- organic growth/yield,
- market drawdown,
- FX effects,
- liquidity constraints,
- concentration.

It must not duplicate Investments portfolio analytics for tradable securities.

## 2. Section order

~~~text
1. Growth & Risk KPIs
2. Asset Growth / Organic Yield
3. Drawdown from Peak
4. Asset P&L vs FX P&L
5. Wealth Risk Matrix
6. Growth / Liquidity Quadrant
7. Asset History Drill
8. Risk Diagnostics
~~~

## 3. KPI WLT-RK-01: Closing Unrealized P&L

- Source: authoritative monthly wealth field.
- Currency.
- LATEST.

## 4. KPI WLT-RK-02: Asset P&L

- Source: closing asset P&L.
- Currency.
- Distinct from FX P&L.

## 5. KPI WLT-RK-03: FX P&L

- Source: closing forex P&L.
- Currency.
- Null remains unavailable.

## 6. KPI WLT-RK-04: Worst Asset Drawdown

- minimum `drawdown_from_peak` across eligible assets.
- Percent.
- Tooltip:
  - asset,
  - peak,
  - current value,
  - drawdown.

## 7. KPI WLT-RK-05: Median Organic Yield

Only if organic yield is defined across comparable assets.

Prefer value-weighted aggregate if existing semantics define it.

Do not average incompatible yields blindly.

If no defensible aggregate exists, show top/bottom asset yield instead.

## 8. KPI WLT-RK-06: Asset Growth Breadth

Derived presentation metric:

- % of eligible assets with positive YoY growth.

Document eligible denominator and null exclusion.

## 9. Visual WLT-RK-V01: Asset Drawdown Ranking

Chart type:

- horizontal bars.

Sort:

- most negative drawdown first.

Tooltip:

- asset,
- drawdown %,
- all-time high,
- current market value,
- group.

## 10. Visual WLT-RK-V02: Organic Yield Ranking

Chart type:

- horizontal lollipop/bar.

Only assets with valid organic yield.

Sort descending.

Tooltip:

- asset,
- organic yield,
- market value,
- group,
- cashflow context if available.

## 11. Visual WLT-RK-V03: Asset Growth vs Contribution

Analytical question:

> Is an asset larger because of external contributions or organic growth?

Chart type:

- quadrant/scatter.

x:

- cumulative net savings / contribution proxy.

y:

- organic growth value or YoY growth.

Bubble:

- market value.

Do not implement if contribution fields are not comparable at asset level.

Fallback:

- grouped bars of organic growth vs net contribution.

## 12. Visual WLT-RK-V04: Asset P&L vs FX P&L

Chart type:

- stacked/diverging bars by top assets.

Purpose:

> Is value movement coming from the asset itself or currency?

Sort by absolute combined P&L.

## 13. Visual WLT-RK-V05: Growth vs Liquidity Quadrant

x:

- liquidity indicator/runway or binary liquid class mapped clearly.

y:

- YoY growth / organic yield.

Bubble:

- market value.

Because liquidity is partly categorical, preferred implementation may be small multiples:

- Liquid assets,
- Illiquid assets.

Do not force a binary flag onto a fake continuous axis if that harms readability.

## 14. Visual WLT-RK-V06: Asset Risk Matrix

Preferred:

- heatmap/table with assets vs:
  - drawdown,
  - YoY growth,
  - organic yield,
  - FX share/P&L,
  - liquidity.

Use semantic formatting.

This is a diagnostic matrix, not a synthetic risk score.

## 15. Visual WLT-RK-V07: Asset History

On row drill:

- book value trend,
- market value trend,
- drawdown,
- asset P&L,
- FX P&L,
- opening anchor.

Only query selected asset history.

## 16. Opening-anchor context

Show:

- opening anchor amount,
- opening anchor date.

This is provenance/context, not return calculation.

## 17. Risk diagnostics

Create attention signals for factual conditions:

- deep drawdown,
- negative real/YoY growth,
- large FX share,
- low liquidity,
- stale/missing history.

Thresholds:

- use semantic/configured thresholds when available,
- otherwise rank relative to portfolio and say "largest" / "lowest" rather than "high risk".

## 18. Wealth vs Investments boundary

Wealth owns all household assets including cash, property, liabilities and non-tradable categories.

Investments owns tradable portfolio performance/risk/benchmark/lots.

If an investment asset appears in Wealth, Wealth may show household-level value/drawdown context but should drill into Investments for portfolio analytics.

## 19. Information preservation

Map current Wealth charts for:

- drawdown,
- organic yield,
- growth,
- asset P&L,
- FX P&L,
- asset history

to WLT-RK-V01 through V07.

## 20. Responsive layout

Wide:

- KPI strip,
- V01/V02 paired,
- V03/V04 paired,
- V05/V06 paired,
- asset-history drill full width.

Narrow:

- stack,
- matrix horizontal scroll,
- history chart tall.

## 21. Tests

- drawdown sorting,
- null peak/current values,
- FX null,
- organic yield eligibility,
- growth breadth denominator,
- asset-history query bounds,
- risk diagnostic ranking,
- investment drill mapping.

## 22. Eligibility contracts for derived diagnostics

Every derived diagnostic must define its eligible population.

Examples:

### Growth breadth

Eligible assets:

- valid current market value,
- valid YoY growth,
- not excluded by active filter.

Numerator:

- eligible assets with YoY growth > 0.

Denominator:

- eligible assets only.

### Worst drawdown

Eligible assets:

- valid drawdown,
- valid market value.

Do not treat null drawdown as 0%.

### Organic yield ranking

Eligible assets:

- valid organic yield,
- semantically comparable yield definition.

If yield is not meaningful for a class of assets, those assets remain unavailable rather than being assigned zero.

## 23. Risk diagnostic severity

Risk diagnostics use one of two explicit mechanisms:

1. **Configured/semantic threshold**  
   Use the authoritative threshold and cite it in tooltip/methodology.

2. **Relative ranking**  
   Use labels such as:
   - largest drawdown,
   - highest FX contribution,
   - lowest YoY growth,
   - largest negative organic growth.

Do not invent red/amber/green thresholds inside page code.

## 24. Asset P&L vs FX reconciliation

Where both components exist, the implementation must test whether:

~~~text
Asset P&L + FX P&L ≈ total market P&L / change
~~~

for the relevant source grain.

If the source semantics do not define such an identity, do not imply one in chart titles or tooltips.

The visual can still show the components side by side.

## 25. Drawdown semantics

Use the exact source field `drawdown_from_peak` or equivalent.

Do not compute drawdown from sparse monthly current values unless the selected source explicitly has sufficient historical peak context.

The tooltip must show:

- current value,
- all-time/high-water value where available,
- drawdown percent,
- observation date.

## 26. Asset-history view specification

The selected asset history should render:

1. Market vs Book Value trend
2. Drawdown trend
3. Asset vs FX P&L trend
4. Organic growth/yield context
5. Opening anchor marker

The detail view must not query history for all assets.

## 27. Wealth-risk matrix field contract

The diagnostic matrix should use typed columns:

- asset label,
- group,
- market value,
- drawdown,
- YoY growth,
- organic yield,
- asset P&L,
- FX P&L,
- liquid flag,
- currency,
- risk-rank annotations.

Rows sort by an explicit selected metric; default sort is largest market value.

No opaque composite score column.

## 28. Information-preservation table

Every legacy Wealth risk/growth visual must be listed with:

- current builder,
- current question,
- Phase-31 destination,
- retained fields,
- changed representation,
- rationale.

This is required evidence, not optional design notes.

## 29. Cross-domain drill rules

- investment asset -> Investments Performance/Risk,
- cash/liquid asset -> Wealth detail only,
- FX-heavy investment -> Investments Performance/Evidence,
- illiquid/non-investment asset -> Wealth detail.

The drill target is determined by typed asset classification, not string matching in the page.

## 30. Performance and query orchestration

The initial Risk & Growth section reuses the Phase-28/30 current asset snapshot.

Only selected-asset history is queried lazily.

Do not:
- query one history series per visible asset,
- recompute current asset metrics from history,
- reload the current asset breakdown independently for each risk visual.

A query-count test must prove that the matrix, rankings and quadrants reuse shared typed data.

## 31. Acceptance criteria

- [ ] risk/growth KPI set implemented;
- [ ] drawdown ranking implemented;
- [ ] organic yield ranking implemented;
- [ ] growth-vs-contribution view implemented or defensible fallback documented;
- [ ] asset/FX P&L view implemented;
- [ ] growth/liquidity view implemented;
- [ ] diagnostic matrix implemented;
- [ ] asset-history drill implemented;
- [ ] no synthetic opaque risk score introduced;
- [ ] Wealth/Investments boundary preserved;
- [ ] current risk/growth analytics preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 32. Completion evidence

Provide:

- KPI/visual matrix,
- eligibility rules for derived metrics,
- old/new preservation mapping,
- risk diagnostic threshold/ranking rules,
- screenshots,
- asset-history query test.

## 33. Non-goals

Do not produce investment recommendations.

This phase explains household-wealth growth and risk using observed PFETL outputs.
