# Phase 30 - Wealth Allocation & Liquidity Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-3.5 focused engineering days (FED)**
Batch: **4 - Wealth and Investments**
Depends on: **Phase 29**
Primary analytical question: **What is wealth made of, how liquid is it, and where are currency/debt exposures concentrated?**
Primary sources: **gold.wealth_asset_breakdown, gold.core_monthly_fact, relevant Silver asset dimensions**

## 1. Objective

Redesign Wealth composition around asset groups, liquidity, debt and currency exposure.

The page must distinguish:

- asset allocation,
- book vs market value,
- liquid vs illiquid wealth,
- cash-pool assets,
- liabilities,
- debt burden,
- currency exposure,
- foreign-exchange contribution.

## 2. Section order

~~~text
1. Allocation & Liquidity KPIs
2. Asset-Group Market / Book Composition
3. Liquid vs Illiquid Wealth
4. Liquidity Runway / Emergency Coverage
5. Liability & Debt Context
6. Currency Exposure
7. Foreign Asset vs FX P&L
8. Asset-Level Table / Drill
~~~

## 3. KPI WLT-AL-01: Total Market Assets

- LATEST.
- Currency.
- Source: authoritative monthly/asset breakdown.

## 4. KPI WLT-AL-02: Total Liabilities

- LATEST.
- Currency.
- Preserve sign/display convention consistently.

## 5. KPI WLT-AL-03: Liquid Assets

- LATEST liquid market value.
- Currency.

## 6. KPI WLT-AL-04: Liquid Asset Share

- liquid market assets / eligible total market assets.
- Percent.
- Do not include liabilities in denominator unless semantic definition explicitly says so.

## 7. KPI WLT-AL-05: Liquidity Runway

- authoritative `liquidity_ratio_months` / months-of-runway metric.
- Months.
- No invented target.

## 8. KPI WLT-AL-06: Emergency Coverage

- authoritative field.
- Format based on semantic definition.
- Tooltip explains denominator.

## 9. KPI WLT-AL-07: Debt-to-Asset

- authoritative field.
- Percent.
- Lower generally favorable but no advice threshold without configured rule.

## 10. KPI WLT-AL-08: Foreign Exposure

- currency/base exposure amount and percent.
- Unknown != zero.

## 11. Visual WLT-AL-V01: Asset-Group Market vs Book

Chart type:

- grouped horizontal bars.

y:

- asset group.

x:

- market value,
- book value.

Sort:

- descending market absolute value.

Tooltip:

- group,
- market,
- book,
- difference,
- share,
- asset count.

## 12. Visual WLT-AL-V02: Wealth Hierarchy

Chart type:

- treemap.

Hierarchy:

- Asset Group
  -> Asset/Subcategory

Value:

- market value.

Color:

- liquidity status or asset-group semantic palette.

Liabilities should be either:

- separate hierarchy branch with clear sign handling,
- or excluded from area encoding if negative values make treemap invalid and shown in liability section.

Do not use absolute liability values without labeling.

## 13. Visual WLT-AL-V03: Liquid vs Illiquid Composition

Chart type:

- 100% stacked bar or compact composition bar.

Buckets:

- liquid,
- illiquid.

Optional:

- cash pool subset as annotation rather than third bucket if it is contained within liquid.

## 14. Visual WLT-AL-V04: Liquidity Runway Trend

Chart type:

- monthly line in months.

Tooltip:

- runway months,
- liquid assets,
- core/expense denominator if available.

No arbitrary target line unless configured.

## 15. Visual WLT-AL-V05: Emergency Coverage Trend

Separate line if semantically distinct from liquidity runway.

If both are effectively the same metric under different naming, do not duplicate.

The phase implementation must prove distinct definitions before keeping both.

## 16. Visual WLT-AL-V06: Debt-to-Asset Trend

Chart type:

- monthly percent line.

Reference:

- none unless rules define one.

Tooltip:

- debt ratio,
- liabilities,
- assets.

## 17. Visual WLT-AL-V07: Currency Exposure

Chart type:

- ranked horizontal bars by currency.

x:

- market value.

Secondary annotation:

- portfolio share.

Color:

- base vs foreign semantic.

Tooltip:

- currency,
- market value,
- book value,
- share,
- asset count,
- asset P&L,
- FX P&L.

## 18. Visual WLT-AL-V08: Asset vs FX P&L by Currency

Chart type:

- grouped/stacked bars:
  - asset P&L,
  - FX P&L.

Purpose:

> Did foreign wealth movement come from underlying assets or exchange rates?

Do not display FX P&L as zero if unavailable.

## 19. Visual WLT-AL-V09: Asset Liquidity Matrix

If useful and data exists:

- rows: asset groups/subcategories,
- columns: liquid flag / cash-pool flag / runway contribution,
- values: market value.

Preferred representation:

- ranked table with embedded bars rather than exotic matrix if dimensions are mostly binary.

## 20. Asset table

Required columns:

- asset name,
- group,
- currency,
- market value,
- book value,
- liquid flag,
- cash-pool flag,
- drawdown,
- organic yield,
- asset P&L,
- FX P&L,
- months runway where applicable.

Click row -> asset detail/history.

## 21. Filters

Wealth-local:

- asset group,
- currency,
- liquid,
- cash pool.

Filtered scope must be visible.

Global NW headline may remain whole-portfolio if filter semantics cannot legally apply; label scope clearly.

## 22. Information preservation

Current asset-group, liquidity, debt, currency and foreign-exposure visuals map to WLT-AL-V01 through V09/table.

No current information loss.

## 23. Performance

Asset breakdown current-period query supports most visuals.

Asset history is lazy.

Currency aggregation occurs over typed asset rows, not additional query unless materially more efficient.

## 24. Tests

- liquid + illiquid reconciliation,
- liabilities handling,
- currency shares,
- base/foreign classification,
- FX null vs zero,
- filtered totals,
- debt ratio source fidelity,
- row drill.

## 25. Source-grain contract

The implementation must document the exact source grain for each displayed value.

Required distinctions:

- `gold.core_monthly_fact`: household-level monthly stock/ratio state,
- `gold.wealth_asset_breakdown`: asset/subcategory monthly state,
- Silver asset dimensions: classification metadata only.

Do not combine fields at mismatched grain without explicit aggregation.

Examples:

- total liabilities from monthly fact must not be reconstructed from a filtered asset subset unless the mart explicitly represents all liabilities,
- currency shares derived from asset rows must use the same filtered asset universe as the denominator,
- liquidity ratio/months from Core must not be recomputed from a filtered asset subset and then presented under the same KPI ID.

## 26. Filter-scope labelling

When local Wealth filters are active, every affected KPI/visual must declare one of:

- **Filtered scope**: value recomputed from filtered asset rows,
- **Whole household**: value remains global because the authoritative metric is household-level,
- **Unavailable under filter**: metric cannot be legally recomputed for the selected subset.

The UI must show this scope in methodology/tooltip text.

Do not silently mix filtered and unfiltered values in one comparison.

## 27. Asset hierarchy contract

The canonical display hierarchy is:

~~~text
Asset Group
  -> Asset Subcategory / Asset
~~~

If a separate category dimension exists and is stable:

~~~text
Asset Group
  -> Category
  -> Asset/Subcategory
~~~

Only populated levels are rendered.

Every node carries:

- stable identifier,
- display label,
- market value,
- book value where available,
- liquid flag at leaf level,
- currency at leaf level.

Parent values must reconcile to the sum of displayed children within tolerance.

## 28. Liability treatment contract

Negative-value assets/liabilities require explicit handling.

Treemap/hierarchy visuals must not encode negative values as positive area.

Preferred handling:

- positive assets in the hierarchy,
- liabilities in a dedicated liability card/bar section.

If the underlying asset mart represents liabilities as negative balances inside asset groups, the phase must preserve sign in tables and exclude those rows from positive-area hierarchy calculations unless the visualization supports signed area faithfully.

## 29. Currency exposure denominator

Currency exposure share uses positive eligible market asset value as denominator unless the existing semantic contract defines otherwise.

The implementation must test:

- base currency,
- one foreign currency,
- multiple foreign currencies,
- negative/zero market values,
- unknown currency,
- all-zero denominator.

Unknown-currency rows must remain visible as `Unclassified` rather than being silently treated as base currency.

## 30. Asset-table drill contract

Clicking a row opens a Wealth asset detail view carrying:

- asset ID,
- selected period,
- active Wealth filters.

The detail view loads:

- asset history,
- opening anchor,
- current book/market value,
- drawdown,
- organic yield,
- asset P&L,
- FX P&L,
- liquidity/cash-pool flags.

If the row maps to an investment instrument, provide an explicit navigation action to Investments rather than duplicating portfolio analytics.

## 31. Completeness and unknown-state rules

The following must remain distinct:

- zero liabilities,
- liabilities unavailable,
- zero FX P&L,
- FX P&L unavailable,
- zero foreign exposure,
- foreign exposure unavailable,
- no asset rows under filter,
- source surface unavailable.

Each state receives a typed presentation status.

## 32. Visual preservation table requirement

Before implementation, create a concrete table with these columns:

- current Wealth chart/function,
- analytical question,
- source,
- Phase-30 replacement,
- information preserved,
- new information added.

The phase is not complete until every allocation/liquidity-related legacy visual has an entry.

## 33. Responsive layout

Wide desktop:
- KPI strip remains compact above analytical sections.
- Asset-group market/book and hierarchy views may render side by side only when labels remain readable.
- Liquidity/runway and debt/currency sections use paired layouts where both panels retain full axis labels.
- Asset table uses full available width.

Standard laptop:
- two-column analytical rows remain only for standard-height charts with readable legends.
- hierarchy and currency-exposure views stack when category labels would truncate.

Narrow layout:
- all major visuals stack vertically,
- treemap receives a taller viewport,
- currency and asset tables allow horizontal scroll,
- no KPI, exposure bucket, liability section or asset row is removed merely to reduce width.

## 34. Acceptance criteria

- [ ] allocation/liquidity KPI set implemented;
- [ ] market/book group chart implemented;
- [ ] hierarchy implemented;
- [ ] liquid/illiquid composition implemented;
- [ ] runway implemented;
- [ ] debt trend implemented;
- [ ] currency exposure implemented;
- [ ] asset vs FX P&L implemented;
- [ ] asset table enriched;
- [ ] liability sign semantics truthful;
- [ ] unknown FX remains unknown;
- [ ] current allocation/liquidity analytics preserved;
- [ ] query budget passes;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 35. Completion evidence

Provide:

- allocation/liquidity data-contract matrix,
- liability treatment decision,
- currency reconciliation tests,
- old/new preservation map,
- screenshots,
- query-count report.

## 36. Non-goals

Do not perform portfolio target allocation here.

This phase describes total household wealth composition, not investment portfolio optimization.
