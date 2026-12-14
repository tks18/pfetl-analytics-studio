# Phase 32 - Investments Structural Migration

Status: **Implementation specification**
Batch: **4 - Wealth and Investments**
Depends on: **Phases 01-18; may use Wealth/Household reference patterns**
Primary code ownership: **analytics/investments + visualization/domains/investments + presentation/pages/investments**
Change type: **behaviour-preserving structural migration**
Must preserve: **allocation, performance, risk, lots, realized/reconciliation and evidence capability**

## 1. Objective

Decompose the current Investments workspace into explicit subdomains before analytical enrichment.

This phase must preserve all current analytical behavior while removing the largest current hotspots:

- `analytics/investments_queries.py` ~1,700 lines,
- `ui/charts_investments.py` ~1,450 lines,
- `pages/investments.py` ~1,400 lines.

The output is a stable package architecture for Phases 33-38.

## 2. Current model families

Existing typed models already define useful boundaries:

- `AllocationDimension`,
- `InvestmentHoldingRow`,
- `AllocationRow`,
- `AllocationSnapshot`,
- `InvestmentPortfolioSnapshot`,
- `InstrumentDetailSnapshot`,
- `PerformanceHistoryPoint`,
- `ConcentrationSummary`,
- `FxExposureRow`,
- `InvestmentPerformanceSnapshot`,
- `LotFilter`,
- `LotSummaryRow`,
- `LotKpiSummary`,
- `LotPageSnapshot`,
- `LotDetailSection`,
- `LotDetailSnapshot`,
- `RealizedEventFilter`,
- `RealizedEventRow`,
- `ReconciliationEventRow`,
- `ReconciliationGroupRow`,
- `RealizedReconciliationSnapshot`,
- `TradeLineageTrace`,
- `MarketObservationPoint`,
- `BenchmarkObservationPoint`,
- `FxObservationPoint`,
- `MarketEvidenceSnapshot`.

The migration should preserve these concepts but distribute them by owning subdomain.

## 3. Target analytics structure

~~~text
analytics/investments/
├── __init__.py
├── service.py
├── portfolio/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── allocation/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── performance/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── risk/
│   ├── models.py
│   ├── selectors.py
│   └── service.py
├── lots/
│   ├── models.py
│   ├── queries.py
│   ├── service.py
│   └── export.py
├── realized/
│   ├── models.py
│   ├── queries.py
│   └── service.py
└── evidence/
    ├── models.py
    ├── queries.py
    └── service.py
~~~

A thin top-level `InvestmentAnalytics` facade may remain.

## 4. Visualization structure

~~~text
visualization/domains/investments/
├── allocation.py
├── performance.py
├── risk.py
├── lots.py
├── tax.py
├── realized.py
└── evidence.py
~~~

## 5. Presentation structure

~~~text
presentation/pages/investments/
├── __init__.py
├── page.py
├── overview.py
├── allocation.py
├── performance.py
├── risk.py
├── lots.py
├── realized.py
├── evidence.py
└── dialogs.py
~~~

## 6. Tab/workspace architecture

Recommended top-level tabs:

1. Overview / Allocation
2. Performance
3. Risk
4. Lots
5. Realized & Reconciliation
6. Evidence

Tax/Harvesting may be:

- a dedicated subtab under Lots/Risk,
- or a clearly bounded section within Lots,

as finalized by Phase 37.

Do not bury realized/evidence behind unrelated dialogs only.

## 7. Portfolio subdomain

Owns:

- portfolio headline snapshot,
- holdings list,
- current market/book values,
- unrealized P&L,
- overall XIRR headline,
- high-level counts.

It is not the owner of deep performance attribution.

## 8. Allocation subdomain

Owns:

- class/type/subtype/sector/industry/portfolio/geo/country/currency allocation,
- weights,
- target weights,
- drift,
- hierarchy.

## 9. Performance subdomain

Owns:

- XIRR history,
- benchmark history,
- active alpha,
- asset vs FX P&L,
- local/base return context,
- segment performance.

## 10. Risk subdomain

Owns analytical views over:

- concentration,
- HHI/effective holdings,
- drawdown,
- risk-return relationships,
- laggards/gainers,
- FX concentration.

It should consume allocation/performance DTOs when possible instead of duplicate querying.

## 11. Lots subdomain

Owns:

- lot summary,
- lot filtering,
- lot rows,
- lot detail,
- holding type,
- days to LTCG,
- pre/post-tax lot context,
- lot-level alpha.

## 12. Realized subdomain

Owns:

- realized disposal events,
- realized P&L,
- LTCG/STCG grouping,
- realized tax,
- reconciliation groups/events.

## 13. Evidence subdomain

Owns:

- trade lineage,
- market price evidence,
- benchmark evidence,
- FX evidence,
- imputed/closure-gap provenance,
- market observation diagnostics.

## 14. Query migration map

At minimum:

| Current function | Target |
|---|---|
| `query_portfolio_header` | portfolio |
| `query_portfolio_holdings` | portfolio |
| `query_allocation` | allocation |
| `query_instrument_detail` | portfolio/detail |
| `query_portfolio_performance_history` | performance |
| `query_fx_exposure` | performance/risk, one authoritative owner |
| `query_lot_summary_and_kpis` | lots |
| `query_lot_rows` | lots |
| `query_lot_detail` | lots |
| `query_realized_events` | realized |
| `query_reconciliation_events` | realized |
| `query_trace_lineage` | evidence |
| `query_market_evidence` | evidence |

## 15. Current chart migration map

All builders in current `charts_investments.py` and `charts_investments_evidence.py` must be classified into their target subdomain.

No generic builder remains in the old module after migration.

## 16. Public API strategy

Top-level exports should include only:

- `InvestmentAnalytics` facade if retained,
- major snapshot types.

Subdomain-specific models/services are imported from subpackages.

## 17. Typing cleanup

Current functions such as:

- `Sequence[Any]` chart inputs,
- raw dict query returns,
- broad casts

must be replaced during migration with concrete models/protocols.

This phase must not merely move `Any`.

## 18. Cache strategy

Each analytical subdomain uses profile/run/period/filter-aware cache identity.

Lots/realized/evidence filters include their specific filter fingerprint.

Do not cache large streamed lot/export payloads.

## 19. Performance strategy

Initial Investments page loads:

- portfolio headline,
- current allocation,
- essential performance summary.

Heavy:

- lots,
- realized history,
- evidence series

load lazily by tab/selection.

## 20. Report compatibility

Existing investment-tax report templates must continue to consume shared analytics.

No report-only shadow queries.

## 21. Documentation

Apply PFETL Core convention throughout:

- NumPy public docstrings,
- ownership blocks.

## 22. Tests

Migrate tests into:

~~~text
tests/analytics/investments/
  portfolio/
  allocation/
  performance/
  risk/
  lots/
  realized/
  evidence/
~~~

Preserve parity fixtures.

## 23. Acceptance criteria

- [ ] investment analytics decomposed by subdomain;
- [ ] visualization builders decomposed;
- [ ] presentation tabs decomposed;
- [ ] current model families assigned clear ownership;
- [ ] current query functions mapped;
- [ ] current chart functions mapped;
- [ ] top-level facade thin;
- [ ] heavy tabs lazy-load;
- [ ] public APIs typed;
- [ ] no generic Any-based chart contracts;
- [ ] reports preserved;
- [ ] current analytical capability preserved;
- [ ] Core documentation convention applied;
- [ ] full quality gate passes.

## 24. Completion evidence

Provide:

- before/after tree,
- query migration matrix,
- chart migration matrix,
- capability-preservation matrix,
- test migration map,
- typing-debt delta,
- initial-load query count.

## 25. Non-goals

Do not change portfolio financial methodology or add new analytics.

This phase creates durable ownership before enrichment.
