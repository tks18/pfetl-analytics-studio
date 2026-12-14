# Phase 45 - Operations Workbench Upgrade

Status: **Implementation specification**
Estimated implementation effort: **XL | 3.5-5.5 focused engineering days (FED)**
Batch: **5 - Specialist workbenches**
Depends on: **Phase 44**
Primary code ownership: **analytics/operations + visualization/domains/operations + presentation/pages/operations**
Change type: **structural refactor + operational intelligence upgrade**
Must preserve: **Runs, sync health, source registry, artifact lifecycle, providers, failures, forensic events, snapshot diffs, payload evidence and warehouse health**

## 1. Objective

Refactor Operations into an enterprise-grade operational workbench for observing, diagnosing and proving PFETL pipeline behavior.

This phase must preserve the existing operational depth while breaking apart the largest Operations hotspots and making telemetry, forensic evidence and source lifecycle easier to reason about.

Operations is not a financial dashboard.

It is the operational truth surface for:

- run lifecycle
- sync outcomes
- source/artifact lifecycle
- provider activity/failures
- warehouse contract/row-count health
- forensic timeline
- snapshot diff
- payload evidence

## 2. Current-state baseline

Operations 1.2.4 already contains rich functionality.

Existing typed models include:

- RunSyncSummary
- OperationRunRecord
- RunHistoryFilter
- LayerContractSummary
- TableRowCountRecord
- WarehouseHealthSnapshot
- OperationsSnapshot
- SourceFileRecord
- SourceRegistryFilter
- SourceRegistrySnapshot
- ArtifactEventRecord
- ArtifactEventFilter
- ArtifactEventsSnapshot
- ProviderRequestRecord
- ProviderRequestFilter
- ProviderRequestsSnapshot
- RunFailureRecord
- RunFailuresSnapshot
- SnapshotPayloadRecord
- SnapshotDiffEntry
- SnapshotDiffResult
- ForensicContext
- ForensicError
- ForensicEvent
- ForensicEventFilter
- OperationTreeNode
- ForensicSummarySnapshot
- ForensicEventsSnapshot
- SourcePayloadResult

Current visual questions include:

- run duration trend
- run status breakdown
- sync outcomes
- version timeline
- layer contract counts
- table row counts
- source categories
- source freshness timeline
- artifact events
- provider status
- provider attempts
- failure domains
- forensic severity/outcomes
- forensic stages
- slowest operations
- worker activity
- cache hit gauge

The current page also supports run detail, snapshot comparison, source-file event detail, provider/failure detail, forensic event detail and payload retrieval.

## 3. Current structural hotspots

Known hotspots:

- pages/operations.py approximately 1,691 lines
- analytics/operations_queries.py approximately 1,460 lines
- analytics models contain dynamic payload fields
- page performs substantial formatting, drawer construction and forensic composition
- source payload handling and export/download concerns sit near analytics query logic
- several operational capabilities are grouped into broad modules because the original topology predated current scale

## 4. Target analytics structure

~~~text
analytics/operations/
├── __init__.py
├── service.py
├── shared_models.py
├── runs/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── sources/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── providers/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── forensics/
│   ├── models.py
│   ├── queries.py
│   ├── normalize.py
│   └── service.py
└── warehouse/
    ├── models.py
    ├── queries.py
    └── service.py
~~~

A thin OperationsAnalytics facade may remain.

## 5. Target presentation structure

~~~text
presentation/pages/operations/
├── __init__.py
├── page.py
├── runs.py
├── sources.py
├── providers.py
├── forensics.py
├── warehouse.py
└── dialogs.py
~~~

## 6. Authoritative tabs

1. Runs & Sync Health
2. Sources & Artifacts
3. Providers & Failures
4. Forensics & Evidence

Warehouse Health is a shared section in Runs or a compact separate subview, not an unrelated fifth product unless implementation evidence shows it needs one.

## 7. Operations ownership boundary

Operations owns:

- Control Plane operational metadata
- run/sync lifecycle
- source registry/lifecycle
- artifact events
- provider request telemetry
- failures
- snapshots/diffs
- execution/forensic event normalization
- warehouse contract/row-count diagnostics
- payload availability/export

Operations does not own:

- financial metric correctness
- domain analytical semantics
- report rendering
- pipeline mutation/recovery actions

Studio remains read-only.

## 8. Dynamic payload policy

Operations legitimately contains dynamic JSON.

Use Phase-04 JsonObject/JsonValue at boundaries.

Known payloads should map to concrete typed records where stable.

Do not use dict[str, Any] for:

- ForensicEvent
- SnapshotDiffEntry
- operation-tree nodes
- provider/failure records

Raw source payload may remain bytes/JSON boundary data.

## 9. Run workstream

### KPI OPS-RUN-01: Latest Run Status

- source: cp_runs
- state/status text
- show run ID and started/finished time

### KPI OPS-RUN-02: Latest Run Duration

- seconds/minutes
- unavailable for unfinished run

### KPI OPS-RUN-03: Success Rate

- bounded recent-run window
- explicit denominator/window

### KPI OPS-RUN-04: Unfinished / Stale Runs

- count under active window
- distinguish running from stale only using existing status/timing semantics

### KPI OPS-RUN-05: Sync Actionable Count

- latest run sync summary

### KPI OPS-RUN-06: Sync Failed Count

- latest run

### Visual OPS-V01: Run Duration Trend

- line/bar over run start time
- color/status marker
- unfinished runs excluded from duration value but marked separately

### Visual OPS-V02: Run Status Distribution

- bars by status
- count

### Visual OPS-V03: Sync Outcome Composition

- stacked bars by run:
  - synced
  - healed
  - failed
  - deferred

Do not stack actionable separately if it is the denominator rather than an outcome.

### Visual OPS-V04: Version / Schema Timeline

- step/marker timeline
- application version
- schema version

Purpose:

Which runtime/schema versions produced which runs?

## 10. Run detail

Run detail must show:

- run ID
- status
- commit state
- start/end
- duration
- app version
- schema version
- settings snapshot
- rules snapshot
- execution-log availability
- sync summary

It must also support snapshot comparison to a selected/prior successful run.

## 11. Snapshot diff contract

Structural JSON diff must return typed entries:

- path
- change type
- before
- after

Dynamic values use JsonValue.

The UI must distinguish:

- added
- removed
- changed
- unchanged omitted from diff

Do not compare raw JSON using string order.

## 12. Warehouse health workstream

### KPI OPS-WH-01: Contract Count

- total contract count

### KPI OPS-WH-02: Tracked Tables

- count

### KPI OPS-WH-03: Tracked Rows

- total latest row count

### KPI OPS-WH-04: Row-Count Generated At

- freshness timestamp

### Visual OPS-V05: Contracts by Layer

Bar by Bronze/Silver/Gold/Meta/Control Plane where available.

### Visual OPS-V06: Largest Tracked Tables

Horizontal bars by row count.

### Visual OPS-V07: Contract / Table Coverage Matrix

Rows:

- layer/domain

Columns:

- contract count
- tracked table count
- missing/unavailable if detectable

Do not infer missing contract compliance beyond available metadata.

## 13. Sources & Artifacts workstream

### KPI OPS-SRC-01: Registered Sources

### KPI OPS-SRC-02: Recently Changed Sources

Window must be explicit.

### KPI OPS-SRC-03: Unsynced / Failed Sources

Based on source sync status.

### KPI OPS-SRC-04: Artifact Events

Count under active window/filter.

### Visual OPS-V08: Source Category Distribution

Bars by file category/type.

### Visual OPS-V09: Source Freshness Timeline

Use timestamps:

- first seen
- last seen
- last changed
- last synced

Preferred representation:

- lifecycle timeline/dot plot per selected source or top sources

Do not flatten four timestamps into one misleading "freshness score".

### Visual OPS-V10: Artifact Lifecycle Events

Timeline or stacked bars by event type over time.

### Visual OPS-V11: Artifact Status Transition Flow

If previous/new status fields form meaningful transitions:

- Sankey from previous status -> new status
- value = event count

This is a legitimate lifecycle-flow use.

## 14. Source registry table

Columns:

- file ID
- file name
- relative path
- category
- type
- size
- sync status
- first seen
- last seen
- last changed
- last synced
- run identifiers

Search/filter is parameterized.

Paths are displayed safely for a local user and sanitized in exports.

## 15. Artifact event detail

Show:

- event ID
- run ID
- file ID
- event type/time
- observed path
- content hash
- previous/new status
- reason
- affected table
- detecting/replay run
- convergence result

No mutation actions.

## 16. Providers & Failures workstream

### KPI OPS-PRV-01: Provider Requests

### KPI OPS-PRV-02: Provider Success Rate

Explicit denominator.

### KPI OPS-PRV-03: Failed Requests

### KPI OPS-PRV-04: Retry / Attempt Load

Use total attempts or average attempts with explicit formula.

### Visual OPS-V12: Provider Status

Stacked bars by provider/status.

### Visual OPS-V13: Provider Attempts

Box plot or ranked bars?

Use a distribution primitive only if request-level attempt counts provide a meaningful distribution and enough observations.

Preferred default:

- histogram or box plot per provider only when sample size is adequate
- otherwise ranked average/max attempts bars

This is a bounded evidence-based choice, documented during implementation.

### Visual OPS-V14: Failure Domain / Class

Ranked bars by failure class/domain.

### Visual OPS-V15: Provider Failure Timeline

Timeline of failed provider requests.

Tooltip:

- provider
- entity
- requested date range
- attempts
- failure class
- final error
- run ID

## 17. Forensics workstream

Forensic events remain normalized from execution log/control-plane evidence.

Required typed fields include:

- timestamp
- run/operation ID
- stage/domain
- severity
- outcome
- worker
- duration
- message
- lineage/source identifiers where present

## 18. KPI OPS-FOR-01: Forensic Event Count

## 19. KPI OPS-FOR-02: Failure / Error Count

## 20. KPI OPS-FOR-03: Slowest Operation

- label + duration

## 21. KPI OPS-FOR-04: Worker Count

## 22. Visual OPS-V16: Severity / Outcome Matrix

Heatmap/table by severity and outcome.

## 23. Visual OPS-V17: Stage Timeline

Timeline / Gantt-like interval representation only where start/end/duration data supports it.

If events are point observations, use temporal scatter instead of pretending intervals.

## 24. Visual OPS-V18: Slowest Operations

Ranked horizontal bars by duration.

## 25. Visual OPS-V19: Worker Activity

Small multiples or stacked timeline by worker.

Do not create a concurrency graph unless timestamps support it.

## 26. Visual OPS-V20: Operation Tree

Render typed operation tree as expandable hierarchy.

This may be a tree component rather than Plotly.

Each node shows:

- operation/stage
- status
- duration
- child count
- error state

## 27. Cache observability

Retain current cache hit diagnostic only if Phase-18 cache metrics are actually exposed.

Prefer:

- hit/miss counts
- hit rate
- entries/evictions

A gauge is appropriate only for bounded hit rate, but a compact KPI + trend may be clearer.

## 28. Payload evidence

Payload availability is checked per selected source/event.

Rules:

- payload bytes are not loaded on initial page
- inline view only below configured size threshold
- larger payload streams to temporary export/download
- binary payload does not get decoded as text blindly

## 29. Security/privacy

Do not expose:

- credentials
- tokens
- secret headers
- unrelated filesystem secrets

Operational error messages may be shown locally but exports must sanitize sensitive values where required.

### Interaction contract

All operational detail navigation uses typed identifiers and local selection state:

- run row/chart selection -> run detail
- source selection -> source lifecycle/artifact detail
- artifact event selection -> event detail
- provider/failure selection -> provider/failure detail
- forensic event/tree node selection -> forensic detail
- snapshot comparison -> explicit selected run pair

No visual click mutates Control Plane state or constructs raw SQL.

## 30. Information preservation

Every current Operations visual/function must map to:

- Runs
- Warehouse
- Sources
- Providers
- Forensics

No current drawer, diff, payload or forensic capability is silently removed.

## 31. Responsive layout

Wide:

- run/warehouse KPI rows
- paired operational visuals
- tables full width
- forensic hierarchy and detail side-by-side where useful

Narrow:

- charts stack
- tables scroll
- operation tree and detail use full-height drawer
- timelines grow vertically
- no IDs/status/evidence fields disappear

## 32. Performance

- tabs lazy-load
- run list bounded
- source/event/provider/failure lists bounded
- forensic normalization only for selected run/window
- payload lazy
- snapshot diff only on explicit comparison
- no full Control Plane scan per visual

## 33. Tests

Cover:

- successful/failed/unfinished run
- sync outcomes
- version changes
- source lifecycle timestamps
- artifact transitions
- provider failure/retry
- snapshot diff add/remove/change
- forensic normalization
- operation tree
- payload unavailable/small/large
- sensitive-value sanitization
- locked warehouse while Control Plane remains available

## 34. Architecture and typing

After Phase 45:

- no giant page-level rendering function
- no broad operations_queries mega-module
- dynamic JSON boundary typed
- page no SQL
- forensic normalization pure/testable
- payload streaming isolated from analytics semantics

## 35. Acceptance criteria

- [ ] Operations package decomposed into Runs/Sources/Providers/Forensics/Warehouse
- [ ] run KPIs/visuals implemented
- [ ] warehouse health upgraded
- [ ] source/artifact lifecycle upgraded
- [ ] provider/failure diagnostics upgraded
- [ ] forensic diagnostics upgraded
- [ ] snapshot diff typed
- [ ] operation tree typed
- [ ] payload evidence bounded/lazy
- [ ] security sanitization preserved
- [ ] current operational capability preserved
- [ ] tabs/query budgets pass
- [ ] visual regression passes
- [ ] no internal Any except approved dynamic boundary types
- [ ] Core documentation convention applied
- [ ] full quality gate passes

## 36. Completion evidence

Provide:

- before/after Operations tree
- function/model ownership matrix
- current-to-new capability map
- query-count/lazy-load report
- snapshot-diff fixtures
- forensic normalization fixtures
- payload handling tests
- wide/narrow screenshots
- typing-debt delta

## 37. Non-goals

Do not add controls that mutate PFETL runs, retry providers, repair artifacts or alter Control Plane state.

Operations remains an observability and forensic workbench.
