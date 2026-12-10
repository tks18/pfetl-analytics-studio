# PFETL Analytics Studio 1.2.0 | Final patch fixes

Scope: correct the remaining analytical-scope and financial-presentation findings without changing the workspace architecture, report catalogue, read-only contract or existing financial methodology. Paths below are relative to `src/pfetl_analytics_studio/`.

## STUDIO-01 — Invalid filtered portfolio XIRR
**Priority: High**

**Location:** `analytics/investments_queries.py`, `build_investment_kpis()`.

**Issue:** Filtered XIRR is calculated as a market-value-weighted average of instrument XIRRs, with fallback to local-currency XIRR. Neither averaging nonlinear money-weighted returns nor mixing currencies produces a valid selected-portfolio XIRR.

**Fix:** Remove the weighted-average calculation. Use an existing authoritative Core return only when it matches the exact selected universe, currency and observation date. Otherwise mark selected XIRR unavailable; if useful, retain the overall portfolio XIRR separately and explicitly label it global. Suppress selected alpha/benchmark comparisons unless they have the same scope. Do not implement a new XIRR solver in Studio.

**Regression:** Two selected instruments with different dated cashflows and individual XIRRs of 10% and 20% must not automatically yield a selected return of 15%. Local-currency return must never substitute for base-currency portfolio return. Unfiltered Core XIRR remains unchanged.

## STUDIO-02 — Filtered Overview totals are truncated
**Priority: High**

**Location:** `analytics/overview.py`, `OverviewService.get_snapshot()` / `_OverviewQueryBundle`; `analytics/overview_queries.py`, `query_income_breakup()` and `query_expense_breakup()`.

**Issue:** Filtered income and expense KPIs sum chart breakdown rows. The SQL restricts these rows to positive groups and `LIMIT 10`, excluding additional groups and signed corrections/rebates.

**Fix:** Add or reuse a complete signed aggregate query for each KPI using the same Gold table, date predicates and applicable filter mapping as its breakdown. Do not use `HAVING > 0` or a top-N limit in the total. Keep the existing chart queries for visualization. Track filter activation separately from the aggregate's value, so unavailable data cannot silently revert to global totals. Apply equivalent scope to comparison values or omit the comparison. Inspect `filtered_port` similarly to ensure it uses a complete selected valuation, not a truncated chart payload.

**Regression:** Twelve positive groups of 100 plus a negative correction of 50 must yield 1,150, not the top-ten sum of 1,000. Repeat for expense rebates. Chart limits must not affect KPI totals. Missing source is unavailable; verified empty selection is zero.

## STUDIO-03 — Empty filters revert to global values
**Priority: High**

**Location:** `analytics/wealth_queries.py`, `build_wealth_kpis()`; `analytics/investments_queries.py`, `build_investment_kpis()`.

**Issue:** Conditions `if is_filtered and filtered_assets`, `if is_filtered and comp_filtered_assets`, and `if is_filtered and holdings` leave global initial values intact when an active filter matches no rows.

**Fix:** Branch on filter activation, not collection truthiness. For a successfully queried empty selection, return zero for additive values and unavailable for ratios/returns with undefined denominators. For unavailable source or comparison data, preserve unavailable rather than zero. Do not reuse global values under a filtered label. Keep the current unfiltered path unchanged.

**Regression:** Global assets 1,000,000 with a filter matching no assets must not show 1,000,000 as filtered assets. Test empty holdings, empty comparison rows and unavailable comparison separately. A zero comparison denominator must not produce a fabricated relative delta.

## STUDIO-04 — Mixed global and selected investment scope
**Priority: Medium**

**Location:** `analytics/investments_queries.py`, `build_investment_kpis()`; consumers in `pages/investments.py` and relevant investment report templates.

**Issue:** Selected holdings values are displayed alongside portfolio-header benchmark, alpha, after-tax XIRR, HHI, concentration and tax estimates that may still describe the entire portfolio. Some filtered comparisons are intentionally suppressed, but global context is not consistently distinguished.

**Fix:** Keep selected additive facts scoped to the selected holdings. Clearly label retained portfolio-wide facts as overall portfolio context, or suppress them when they would imply a selected result. Never combine a selected return with a global benchmark as selected alpha. Use existing authoritative selected aggregates where available. Also normalize the `gain_pct` fallback in this function: the existing `unr_pl / inv_val * 100.0` fallback conflicts with fractional percentage values used by the other branch; use the established fractional convention consistently.

**Regression:** A filter selecting one holding must not display whole-portfolio HHI or tax as selected. A gain of 20 on cost 100 renders 20%, including when `Absolute_Return` is absent. Verify matching labels and values in pages and reports.

## STUDIO-05 — Monthly bucket overlap is not exact partial-period history
**Priority: Medium**

**Location:** `analytics/overview_models.py`, `month_overlaps_period()`; consumers in Overview, Wealth, Household and reports using monthly Gold observations.

**Issue:** The overlap fix correctly includes current-month observations, but a historical October 1–10 selection can also include the entire October monthly fact. It is not an exact October 10 snapshot or ten-day flow.

**Fix:** Preserve the useful overlap behavior. Clearly distinguish selected dates, month-bucket observation dates and verified data-through dates. Label monthly facts and comparisons as monthly/bucket-based. Suppress exact partial-period deltas where equivalent elapsed-period data is unavailable. Only use exact date-range aggregation where existing authoritative daily/transaction-grain data supports the same financial definition; do not recreate Core methodology. Also clarify Overview savings-rate labels: latest monthly rate is not an aggregate rate for a multi-month selection.

**Regression:** Historical October 1–10 may select an October bucket but must not claim an exact October 10 valuation or ten-day flow. Do not compare a partial current month against a full prior month as matched elapsed days. Preserve complete-month and existing stock/flow semantics.

## STUDIO-06 — Missing tax and exposure facts must remain unavailable
**Priority: Medium**

**Location:** `analytics/investments_queries.py`, `build_investment_kpis()` and lot-tax query/mapping paths; `analytics/investments.py`; foreign-exposure consumers in Overview/Wealth and relevant reports.

**Issue:** The portfolio tax fallback adds a known component to zero when the other component is missing. Lot query paths also use `COALESCE` and `or 0.0`. These can conceal missing estimates. Core's companion patch will publish nullable undefined exposure ratios and incomplete tax estimates.

**Fix:** Preserve nullable values through query results, DTOs, cards, charts and report exports. Only derive total tax when both component estimates are known (or explicitly non-applicable under the Core contract). Render unavailable values as N/A, not zero. Retain known-zero estimates. Label tax-if-sold as indicative, not a guaranteed consolidated tax bill. Foreign exposure relative to net worth may legitimately exceed 100%; do not clamp it or imply it is a portfolio allocation weight.

**Regression:** LTCG 100 and unknown STCG yields unavailable total; known 100 + known 0 yields 100. Undefined foreign-exposure ratio renders unavailable. Older compatible Gold schemas missing the new columns must not crash or imply zero tax.

## Closure gate

- Extend `tests/analytics/test_overview_service.py`, `test_wealth_service.py`, `test_investment_queries.py`, `test_household_service.py` and affected report/semantic tests with the concrete cases above. Preserve existing read-only and compatibility tests.
- Run the repository's existing fast/full quality tasks (use the exact task names in its `pyproject.toml`) and test with the patched Core warehouse plus an older compatible schema fixture.
- Manually verify Overview, Wealth, Investments and affected reports with no filters, matching filters, empty filters, and comparison enabled. Check missing-value rendering and confirm Core files remain unchanged.
- Keep the current Gold-first design; Silver evidence joins are intentional and are not a patch defect. Do not redesign navigation, introduce a decision engine or add new report families.

Audit status: source-confirmed findings and proposed fixes; production code has not been modified. Live tests were blocked in the audit environment by unavailable locked dependencies.
