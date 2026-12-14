# Phase 35 - Investment Risk Intelligence

Status: **Implementation specification**
Batch: **4 - Wealth and Investments**
Depends on: **Phases 32-34**
Primary analytical question: **Where is portfolio risk concentrated, which holdings are lagging, and how exposed is the portfolio to concentration, drawdown and FX?**

## 1. Objective

Create a dedicated Investment Risk workspace using existing allocation/performance data plus authoritative risk/concentration fields.

This phase must not create a black-box risk score.

Risk is communicated through transparent dimensions:

- concentration,
- effective holdings,
- drawdown,
- weight,
- return,
- FX exposure,
- laggards,
- target drift.

## 2. Section order

~~~text
1. Risk KPIs
2. Concentration
3. Risk / Return
4. Drawdown / Laggards
5. FX Exposure
6. Target Drift Risk
7. Holding Risk Matrix
8. Drill to Holding / Lots
~~~

## 3. KPI RISK-01: Portfolio HHI

- authoritative HHI.
- Tooltip:
  - HHI,
  - effective holdings,
  - top 5/10 weight if available.

## 4. KPI RISK-02: Effective Holdings

- authoritative.
- Count-equivalent.

## 5. KPI RISK-03: Top Holding Weight

- percent.

## 6. KPI RISK-04: Top 5 Weight

Derived from current holding weights if not already authoritative.

- percent.
- Document derivation.

## 7. KPI RISK-05: Largest Class Weight

- max class allocation.

## 8. KPI RISK-06: Largest Target Drift

- max abs class drift where targets exist.
- Percentage points.

## 9. KPI RISK-07: Foreign Currency Exposure

- percent and amount.

## 10. KPI RISK-08: Worst Holding Return

- lowest valid holding XIRR/local XIRR according to selected basis.
- Label holding.

Do not mix local/base returns without explicit basis.

## 11. KPI RISK-09: Worst Drawdown

If current investment marts expose instrument/portfolio drawdown.

If not, use Wealth/investment history only where authoritative.

Do not synthesize drawdown from sparse snapshots.

## 12. Visual RISK-V01: Concentration Curve

Chart type:

- Pareto:
  - holding weights descending,
  - cumulative portfolio share.

Reference:

- 50%, 80%.

## 13. Visual RISK-V02: HHI / Effective Holdings Trend

If historical concentration fields exist:

- line over time.

If only current values exist:

- use compact KPI diagnostic instead, do not fabricate history.

## 14. Visual RISK-V03: Risk-Return Quadrant

Use current `build_inv_risk_return_scatter_figure` question but improve semantics.

x:

- portfolio weight.

y:

- XIRR/base return.

Bubble:

- market value.

Reference:

- median weight,
- zero or benchmark return.

Quadrant labels factual:

- High Weight / Positive Return,
- High Weight / Negative Return,
- Low Weight / Positive Return,
- Low Weight / Negative Return.

Do not label quadrants "good/bad".

## 15. Visual RISK-V04: Active Return Quadrant

If benchmark per holding/segment exists:

x:

- weight,
y:
- active return.

Otherwise omit.

## 16. Visual RISK-V05: Drawdown / Laggard Ranking

Horizontal diverging bars.

Primary metric:

- drawdown if authoritative,
- otherwise unrealized loss percent clearly labeled.

Do not call unrealized loss "drawdown".

## 17. Visual RISK-V06: Gainers / Losers Matrix

Small multiples or ranked dual bars:

- top gainers,
- top losers.

Use same measure on both sides.

## 18. Visual RISK-V07: FX Exposure by Currency

Bars:

- market value / weight by currency.

Overlay or companion:

- FX P&L.

## 19. Visual RISK-V08: Target Drift Heatmap

Rows:

- asset class/segment.

Columns:

- actual weight,
- target weight,
- drift.

Prefer table/heatmap hybrid.

Only target-enabled dimensions.

## 20. Visual RISK-V09: Holding Risk Matrix

Table/heatmap columns:

- holding,
- weight,
- XIRR,
- alpha,
- unrealized P&L,
- FX P&L,
- target drift,
- LTCG maturity proximity where useful,
- concentration rank.

No composite score.

## 21. Diagnostic signals

Allowed factual signals:

- top holding concentration increased,
- class over/under target,
- negative active return,
- large foreign exposure,
- loss concentration,
- many holdings but low effective holdings.

Threshold source must be documented.

Prefer rank/percentile wording where no configured threshold exists.

## 22. Risk vs Allocation boundary

Allocation owns structure.

Risk interprets structure in concentration/return context.

Do not duplicate allocation visuals unless they gain explicit risk encoding.

## 23. Risk vs Lots boundary

Risk may show maturity/tax context only as diagnostic.

Lot-level tax decisions belong to Phases 36-37.

## 24. Interaction

- click holding -> instrument detail,
- click drift -> Allocation filtered,
- click FX -> Performance/Evidence currency context,
- click laggard -> holding/lots drill.

## 25. Information preservation

Current builders map:

- concentration -> RISK-V01/V02,
- risk-return scatter -> V03,
- gainers/losers -> V06,
- target drift -> V08,
- FX impact/exposure -> V07,
- holding table -> V09.

## 26. Performance

Risk should reuse Allocation/Performance snapshots where possible.

No duplicate holdings/history query per visual.

## 27. Tests

- HHI/effective holdings fidelity,
- cumulative weights,
- quadrant mapping,
- benchmark missing,
- drawdown-vs-loss labeling,
- target missing,
- FX null,
- rank sorting.

## 28. Acceptance criteria

- [ ] risk KPI set implemented;
- [ ] concentration Pareto implemented;
- [ ] historical concentration only if authoritative;
- [ ] risk-return quadrant implemented;
- [ ] drawdown/laggard ranking implemented;
- [ ] gainers/losers implemented;
- [ ] FX exposure risk implemented;
- [ ] target drift risk implemented;
- [ ] holding risk matrix implemented;
- [ ] no opaque risk score introduced;
- [ ] risk/allocation/lots boundaries preserved;
- [ ] current risk analytics preserved;
- [ ] query reuse proven;
- [ ] visual regression passes;
- [ ] full quality gate passes.

## 29. Completion evidence

Provide:

- risk metric source matrix,
- diagnostic threshold/rank rules,
- old/new preservation map,
- snapshot-reuse/query report,
- screenshots.

## 30. Non-goals

Do not issue buy/sell recommendations.

This phase provides transparent risk diagnostics only.
