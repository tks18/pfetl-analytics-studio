# Phase 18 - Analytical Loading & Query Orchestration

Status: **Implementation specification**
Estimated implementation effort: **M | 2-3 focused engineering days (FED)**
Batch: **2 - Platform foundations**
Depends on: **Phase 17**
Primary code ownership: **application/analytics orchestration + presentation loading**
Gate: **Architecture & Design-System Gate**
Must preserve: **run/profile cache safety and analytical correctness**

## 1. Objective

Establish the loading, query orchestration and performance model that allows Studio 2.0 to become analytically richer without becoming slow, repetitive or query-heavy.

This phase is the final platform foundation before domain redesign begins.

## 2. Current-state baseline

Studio already has:

- thread-safe in-memory LRU query cache,
- profile/run-aware cache keys,
- async page loading,
- short-lived DuckDB sessions,
- typed analytics services,
- route/page separation.

The redesign will add more:

- KPIs,
- visuals,
- comparisons,
- drill paths,
- tooltip context.

Without explicit orchestration, richer pages could multiply database scans and render latency.

## 3. Performance philosophy

More visuals must not mean one independent query per visual.

Preferred model:

~~~text
page/tab request
   ↓
typed analytical snapshot query plan
   ↓
shared source queries / cache
   ↓
typed snapshot
   ↓
multiple visuals/components
~~~

## 4. Query budget

Every redesigned workspace must eventually define a query budget.

This phase defines the measurement model.

Budget dimensions:

- number of warehouse query groups,
- repeated scans of same table,
- total query wall time,
- snapshot build time,
- first meaningful render time,
- deep-tab load time.

Do not set arbitrary universal numbers without measuring baseline.

## 5. Baseline measurement

Create baseline measurements for representative pages:

- Overview,
- Household,
- Investments,
- Operations.

Capture:

- query count/group count,
- cache hits/misses,
- load duration,
- render duration where measurable.

These become comparison points for later phases.

## 6. Shared snapshots

When several visuals use the same logical data, load once.

Example:

~~~text
investment performance snapshot
  -> XIRR chart
  -> alpha chart
  -> drawdown chart
  -> FX attribution chart
~~~

Do not query `investment_by_portfolio` separately for every chart.

## 7. Snapshot granularity

A snapshot should align with one coherent analytical tab/capability.

Avoid:

- one snapshot per visual,
- one mega-snapshot containing the entire application.

## 8. Query batching

Where practical:

- select all needed columns in one bounded query,
- use grouped projections,
- reuse already-returned rows for several derived presentation views.

Do not over-fetch huge transaction/evidence tables merely to avoid a second query.

## 9. Lazy loading

### Required default

Inactive heavy tabs load on activation.

### Immediate load

Load:

- workspace header/context,
- headline KPI strip,
- first active analytical section.

### Deferred load

Defer:

- deep evidence tables,
- large transaction lists,
- expensive report previews,
- inactive tabs.

## 10. Progressive rendering

Recommended page sequence:

1. shell renders,
2. loading skeleton/card appears,
3. headline snapshot renders,
4. primary visuals render,
5. secondary diagnostics render,
6. deep detail loads on demand.

Do not block the whole page on the slowest component if independent rendering is possible.

## 11. Cache semantics

Preserve key inputs:

- profile ID,
- run ID,
- query name,
- period,
- filters,
- extra arguments.

Cache invalidation must occur on:

- profile change,
- analytical run change,
- relevant refresh.

Do not cache across incompatible Core runs.

## 12. Cache contents

Prefer caching:

- typed analytical snapshots,
- stable query results.

Avoid caching:

- NiceGUI elements,
- raw DB connections,
- mutable page state.

## 13. Cache observability

Expose metrics sufficient to inspect:

- hit,
- miss,
- eviction,
- entries.

Operations may later visualize these.

## 14. Cancellation/stale response safety

Async requests may complete after the user changes:

- profile,
- run,
- period,
- filter.

The framework must reject or ignore stale results using context/refresh identity.

Do not render data from a previous context into the new page.

## 15. Query coordinator

Introduce a small orchestration abstraction only if it materially reduces repeated async/cache boilerplate.

Candidate responsibilities:

- execute cached async analytical load,
- associate context identity,
- return typed result,
- detect stale completion.

Do not create a generic distributed task framework.

## 16. Loading-state contract

Presentation should distinguish:

- initial loading,
- deferred section loading,
- stale-refresh loading,
- failed load,
- empty result.

Use standardized Phase 15 components.

## 17. Error isolation

If a secondary diagnostic section fails:

- primary page may remain usable,
- failed section renders explicit error state,
- failure does not silently disappear.

If the primary snapshot fails, page-level error state is appropriate.

## 18. Drill query policy

Drill/evidence queries may be independent because they are on demand.

They must be:

- bounded,
- parameterized,
- paginated/streamed where large.

## 19. Transaction table policy

Never load unbounded transaction history into initial page render.

Use:

- page size,
- filters,
- server-side paging/streaming where appropriate.

## 20. Reports

Report generation may execute a separate deterministic run-pinned query plan.

Interactive page cache must not compromise report reproducibility.

## 21. Performance instrumentation

Add lightweight timing around:

- query execution,
- snapshot assembly,
- cache lookup,
- page/section load.

Avoid invasive telemetry infrastructure.

Local logs/diagnostic records are sufficient.

## 22. Performance regression tests

Create deterministic tests/benchmarks for:

- query-call count using fake ports,
- cache-hit reuse,
- no duplicate source query for sibling visuals,
- lazy inactive tab,
- stale-result suppression.

Wall-clock tests should use generous thresholds or benchmarking harnesses to avoid flaky CI.

## 23. Query-count contract tests

For representative service methods, fake query ports should count calls.

Example:

~~~text
build investment performance snapshot
expected:
- 1 portfolio history query
- 1 holdings/segment query group where required
not:
- 1 query per chart
~~~

Exact budgets are phase-specific.

## 24. Context identity

Use stable identifiers such as:

- profile,
- run,
- period request,
- filter fingerprint,
- refresh token.

A result must match active context before presentation applies it.

## 25. Thread/event-loop safety

Do not block NiceGUI event loop with heavy synchronous work.

Database reads/exports should use current safe async/thread approach.

No global connection sharing across unsafe execution contexts.

## 26. Memory constraints

Cache remains bounded.

Large tables/evidence payloads should not be cached indefinitely.

Do not cache generated static images by default unless justified.

## 27. Gate A requirements

Phase 18 closes Gate A.

Before Gate A is passed, confirm:

- Phase 01-18 acceptance criteria complete,
- architecture audit operational,
- typing-debt audit operational,
- package architecture established,
- persistence modularized,
- analytics domain pattern established,
- presentation architecture established,
- typed visualization contract established,
- Plotly adapter established,
- visualization primitives established,
- analytical components established,
- design system established,
- interaction framework established,
- loading/query orchestration established.

## 28. Gate A audit report

Create a Gate A completion report containing:

- package tree,
- architecture-audit result,
- typing-debt trend,
- remaining approved suppressions,
- compatibility shims and owners,
- quality-gate output,
- performance baseline,
- visual-regression baseline.

## 29. Testing

### Cache

- hit,
- miss,
- eviction,
- profile invalidation,
- run invalidation.

### Async

- successful load,
- failure,
- stale response,
- concurrent sections.

### Lazy

- inactive tab not queried,
- activation triggers query,
- repeated activation uses cache where valid.

### Query count

- shared snapshot reused,
- no N+1 visual pattern.

### Performance

- baseline report generated.

## 30. Acceptance criteria

- [x] performance baseline captured;
- [x] query-budget framework defined;
- [x] shared-snapshot pattern implemented;
- [x] lazy-loading pattern implemented;
- [x] progressive rendering pattern implemented;
- [x] cache semantics preserved;
- [x] stale-result protection exists;
- [x] drill queries bounded;
- [x] transaction/evidence initial loads bounded;
- [x] query-count tests exist;
- [x] performance instrumentation exists;
- [x] Gate A audit report produced;
- [x] no Core correctness compromise;
- [x] full quality gate passes;
- [x] Gate A formally passes.

## 31. Completion evidence

Provide:

- representative query plans,
- cache hit/miss examples,
- stale-response test,
- lazy-tab test,
- before/after performance baseline,
- Gate A audit report.

## 32. Non-goals

Do not optimize prematurely by adding distributed caching, background workers or persistent analytical caches.

The goal is a disciplined local-first orchestration model that supports rich pages safely and quickly.
