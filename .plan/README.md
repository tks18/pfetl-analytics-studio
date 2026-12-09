# PFETL Analytics Studio decision-first refactor

## Product and approval

Studio gives Shan a financial briefing that explains position, material change, evidence, and reasonable follow-up options. The daily experience is a single-user, local-first NiceGUI app. Money Manager remains the household entry system. Core owns ingestion, financial categorization, reconciliation, valuation, FIFO, returns, tax, and simulations. Studio reads both Core databases and keeps its own preferences and saved work in `studio.sqlite`.

Shan confirmed two product choices. Home uses a quiet attention policy, with larger changes, persistent problems, and configured target breaches earning space. Plan offers deterministic spending and reserve what-ifs alongside clearly attributed Core FI results. The release defers career-break projections, automated tax or trading advice, a health score, and a general rule engine.

**Planning status** · Submitted for Shan’s approval. Implementation begins after that approval. Follow the numbered sequence. Shan performs the manual verification for each phase, supplies feedback, and accepts its exit. The final product is accepted when Shan can explain the spending, safety, wealth, investment, tax, and FI stories from Home, follow relevant claims to evidence, and export a coherent review for the same period.

## How the vision governs implementation

Use this README and the active phase for product and financial decisions. Read the pinned source and its tests to establish current behavior. Each phase ends with links to existing definitions in the Studio checkout or the sibling Core checkout. New types, routes and fixture switches described under Add, Extend or proposed contracts are implementation targets. A prerequisite contract must exist in the inherited checkout before its consumer is enabled.

| Vision sections | Implementation authority and observable outcome |
|---|---|
| 1–6, 24, 27 · purpose and personal boundaries | Product and approval, workspace dispositions, and phase 009. Shan can explain a change, inspect its evidence and weigh a bounded option. The reasoning is deterministic. Money Manager owns transaction entry. |
| 7, 14–15 · existing system and ownership | Verified starting point, source inventory and each phase’s baseline definitions. Core owns the published financial methodology. Studio preserves the independent read-only stores, operational diagnostics and specialist investigations. |
| 8–11 · decision domains, metric roles and analytical method | Decision authority, quiet attention policy and the metric inventory. Phases 002–006 specify units, comparable scopes, tested identities, confidence and options. Missing evidence withholds the affected inference. |
| 12–13 · user experience and reports | Product structure and phases 003–008 define the primary narrative, drill targets, legacy report IDs, shared interpretation, exports and saved-state migration. |
| 16–20, 25–26 · planning authority and authoring standard | Implementation ledger, verified source entry points, inherited contracts and individual phase exits. The archived vision records the original assignment. All operative policies belong in this README or the active phase. |
| 21–23 · correctness and incremental delivery | Verification, rollout and ownership, the phase-specific manual cases and phase 009. Shan supplies manual acceptance. Existing automated tests serve as regression references. |

The quiet briefing, spending/reserve what-ifs, and manual acceptance workflow are Shan’s decisions. Numerical thresholds, cache rules, compatibility mechanisms and release estimates are engineering defaults specified by this plan. The committed Core settings and rules govern configured financial targets. A published flag derived from a missing allocation target has no authority to trigger a configured-target alert.

## Verified starting point

- Studio `1.1.3` at `68c9502063f67644748a060f8f01f7fffb933b72` and neighboring Core `12.3.2` at `29b0497e609f8b6647242ab29f299d942bdf73c5`, both on `dev`. The runtime target remains Python 3.13+, NiceGUI, Plotly, DuckDB, Polars, and Windows tray/direct server. Studio `cli.main`, `server.run_server`, `tray.StudioTrayController`, and Core `application/studio.py::StudioLifecycleService` form the launch path. Preserve `/healthz`, runtime file identity, loopback binding, and CLI/desktop launch contracts.
- The Core outputs supplied by Shan match Studio's atlas by physical name. A read-only schema inspection of `Personal_Finance_DB.duckdb` and `Personal_Finance_DB_Raw_Store.sqlite` found **82 surfaces and 1,512 columns**. There are 22 Gold, 24 Silver, 20 Bronze, 6 metadata, and 10 Control Plane surfaces. The inventory below contains schema metadata exclusively. Studio registers **247 metrics**, including 96 foundational and 151 Guided Analytics enrichment metrics across 24 datasets. Reports register **15 templates and 101 block sources** (17 KPI, 57 chart, 27 table). The current state schema is version 5.
- Core `infrastructure/warehouse/contracts.py` maps contract IDs to physical tables. `infrastructure/warehouse/gold.py::GoldLayer.load` replaces the Gold schema during publication. `application/pipeline/lifecycle.py` commits DuckDB, then Control Plane, and records the final status. Historical operations, JSONL, rules snapshots, and report history do not provide historical copies of Gold. Financial dates in the current warehouse can be historical. Their warehouse provenance is still current.
- Studio `PFETLProfile.load` resolves settings, rules, both databases, and the lock path. `DuckDBReader` opens read-only sessions and honors the lock. `ControlPlaneReader` uses SQLite read-only mode and `query_only`. `PFETLCatalog` discovers physical/metadata contracts and evaluates compatibility. `ArchivedLogReader` resolves compressed run logs and archived files. `AppSessionManager` hydrates `AppContext`, `PeriodResolver` resolves calendar boundaries, `FilterSet` normalizes scopes, and `QueryCache` scopes immutable results. Studio state is the separate writable store.
- `app.create_app` registers nine routes. Overview passes `AppContext` into `OverviewService`. Its monthly query already separates summed flows and closing stocks, but it composes KPI cards and broad links. Household, Wealth, Investments, Tax, FIRE, and Operations have independent query/model/page paths. Explorer uses `ExplorerAnalytics` and `DatasetRegistry`/`MetricRegistry` for bounded previews, Guided Analytics, Saved Views, and warehouse/Control Plane read-only SQL. Reports use `ReportService`, the registered sources, `ReportContext` and `ReportResult`; export adapters already handle PDF, PPTX, XLSX, CSV and chart images. Several legacy presentation paths substitute numeric defaults, so decision facts must check raw availability before interpreting those defaults.
- Existing authority includes `tests/fixtures/build_fixture_databases.py`, `tests/test_domain_invariants_and_smoke.py`, `tests/test_foundation_patch.py`, `tests/test_runtime_hardening.py`, and `tests/test_reports.py`. Domain source anchors include Core `domain/wealth/net_worth.py::NetWorthBuilder`, `domain/household/cashflow/summary.py::MonthlyCashflowSummaryBuilder`, `domain/household/budget.py::BudgetForecastBuilder`, `domain/investments/performance/xirr.py::PortfolioXIRRCalculator`, `application/tax/tax_service.py::TaxService`, and `domain/fire/deterministic.py::WealthRiskAnalyticsBuilder`. Core and Studio golden fixtures are evidence for semantics, including cases where a fixture checks arithmetic independently of a producer.

## Product structure and disposition

| Destination | Opening question and reading order | Follow-up and preserved depth |
|---|---|---|
| Home `/` | Latest complete month. Position strip, ranked changes requiring attention, short domain summaries, trust line. | Link to exact domain, period and evidence. `/overview` redirects after phase 007. |
| Spending & Safety `/household` | Cash income, expense, cash surplus, savings rate. Context and drivers, then liquidity and emergency reserve. | Income, Expense, Budget & Cashflow, and Transactions remain detail tabs. Separate Gold totals, transfer/reconciliation evidence, and filtered Silver transactions. |
| Wealth `/wealth` | Market net worth, movement bridge, and liquidity/liability implications. | Existing asset drill, real vs nominal, exposure, drawdown, history, asset groups and composition remain detail. |
| Investments `/investments` | Value and matched benchmark performance, then drift and concentration. | Allocation, Performance, Lots, Realized & Reconciliation, Market Evidence. Display market and FX evidence with its actual measurement basis. |
| Tax `/tax` | Selected FY, readiness, indicative position and material evidence to check. | Income heads, reconciliation, tax events, holding dates and lots. Tax is INR as published by Core. |
| Plan `/fire` | Total-spend FI coverage and gap, trend, assumptions, then spending/reserve what-ifs. | Core trajectory, simulation, assumptions and run provenance. Preserve the route and provide `/plan` as an alias. |
| Explore `/explorer` | Inspect evidence or answer an ad hoc question. | Catalog, Guided Analytics, Saved Views, and read-only SQL remain available, including every whitelisted Core surface and column through bounded inspection. |
| Reports `/reports` | Generate or retrieve a financial review. | Five decision reviews, custom builder and a legacy/specialist catalogue. Existing export formats and block source IDs. |
| Data & System `/operations` | Explain pipeline state, scope and trust. | Run history, sync, sources/artifacts, providers/failures and forensics. Old run inspection remains here. |

Home uses compact text and a small set of outcomes. Domain pages show the relevant history, context, explanation and options in domain-specific order. Chart history uses observed points with visible gaps, one unit per axis, chronological time, and the exact dates of each compared period. A driver grid shows current, baseline, signed difference and evidence. Charts, ratios, tables and configuration have a source and an analytical purpose. Secondary data stays one or two evidence steps away. Saved views, starters, native profile picker, report editor, bounded preview, streaming exports and the loopback launch contract stay usable throughout cutover.

## Decision authority

```mermaid
flowchart LR
    C[Core published facts and provenance] --> A[Studio read-only readers and analytics]
    A --> F[Scoped decision facts]
    F --> D[Comparisons, decisions and evidence references]
    D --> P[Home and domain narratives]
    D --> R[Review composition and export]
    D --> E[On-demand Explorer, domain and Operations evidence]
```

Add one typed `decisions` package. Existing analytics/services remain the source of reusable query logic. Extend nullable typed reads where current services return formatted KPIs or collapse missing values to zero. `decisions` owns financial context, structured interpretation, attention and evidence references. NiceGUI, report registry, state store and files are outside the pure evaluators. User-facing wording consumes decision codes and typed arguments and lives with the presentation adapters. Pages and Reports call the same domain evaluator with equal normalized inputs. Keep output ordering deterministic. Phase 002 defines the public interfaces and later phases extend the fixed decision IDs.

### Scope, coverage and comparisons

- One evaluation uses profile ID, current committed warehouse identity, analytical period and comparator, normalized supported filters, Core/base currency, evaluation date and policy version `decision-v1`. Keep operational inspection identity separate. Phase 001 defines guards and commit states. For unlocked older data after a failed precommit run, display the older observation with its date and a failed-attempt qualifier. For a possible split-store commit, withhold financial results until a verified convergence. Drift uses the committed run’s settings/rules for interpretation. Live settings/rules display as diagnostic evidence of drift.
- Resolve time using `silver.dim_calendar` and a committed data scope. Home starts at the newest eligible complete calendar month with a Gold monthly row and a month-end on or before the earlier of the calendar as-of date and local evaluation date. Latest complete means calendar boundary plus row presence, and coverage is checked for each fact in the requested window. For a selected complete month default to the previous calendar month. Explicit prior-year compares equal calendar month or complete FY boundaries. Multi-month flows compare the immediately preceding equal count of complete months by default, and annual reviews compare the preceding completed FY. For stocks choose the last eligible observation within each window, except investment business-date and tax FY rules in phases 005–006. Flow, stock, ratios, non-additive rates and completeness are handled explicitly in phase 002.
- Use date-aligned day-level drill-downs for custom partial periods. Monthly Gold totals with any partial or missing month are unavailable for conclusions about the selected span. Available monthly observations can appear as separately dated detail. Year totals from `gold.tax_financial_year_summary` never stand in for matched FYTD. Daily evidence can be filtered independently while the workspace surface labels its actual FY basis. Unavailable data, zero and reported zero remain distinguishable. Incomplete ratios and disabled mixed currency comparisons show a reason and the available facts.
- Gold category drivers use stable IDs with full outer matching and coverage on each side. For an entity missing from one reconciled month, use observed absence as zero. Unknown category coverage is unavailable. Preserve a signed residual after ranking by descending absolute contribution and stable ID, and retain all rows in the drill. Reconciliation tolerance is `max(0.01 currency units, 1e-8 × max(1, abs(observed_change), sum(abs(driver_values))))`. Show unexplained residual above tolerance. With a zero or negative baseline show absolute change and no relative delta. Display rates in percent and changes in percentage points. Preserve native unit, basis and denominator metadata.

### Quiet attention policy

These are Studio personal-product defaults. Core configured budget and investment targets keep their meaning. `M` is INR 10,000 times the number of complete months in a flow comparison. On a non-INR profile, require the percentage/point threshold with a known positive baseline. Omit no-baseline money alerts without an INR absolute floor. Thresholds are inclusive except a configured budget breach, which requires being strictly on the adverse side of the target. Monetary change thresholds apply before rounding. Health uncertainty supersedes affected quantitative alerts.

| Decision family | Context and attention | Supported consequence and action |
|---|---|---|
| `spending.expense` | Expense increase `>= M` **and** `>= 10%`, or recent persistent expense increase. An isolated material increase can appear on Home. Zero-baseline candidate requires `>= 2M` in INR and is labeled new activity. Expense decreases stay in context. | Show core and non-core change only where reconciliation supports the split. Investigate observed category evidence or monitor. |
| `spending.income`, `spending.savings` | Cash income decline `>= M` and `>= 10%`. Savings rate decline `>= 5 pp` and cash surplus decline `>= M` for INR, or crossing from nonnegative to negative cash surplus. Sustained declines can also surface via persistence. | Show cash-surplus and budget implications. Investigate change or compare spending inputs; avoid attributing cause without evidence. |
| `safety.reserve` | Published `Emergency_Fund_Gap > 0`, or known reserve coverage drops by `>= 1 month` to `< 3 months`. Three months is a display trigger, not a target. | See published gap, covered categories and assumptions. Review the configured reserve target or investigate accessible balances. |
| `wealth.change` | Market net-worth movement `>= 5%` using a positive opening balance and `>= INR 25,000` for INR. INR without a positive base requires `>= INR 50,000` and explicit baseline qualifier. Also surface growing wealth with negative net savings only if growth meets the usual threshold. | Explain savings, market flow, and residual. Review underlying assets/liabilities when appropriate. |
| `investments.performance`, `investments.allocation` | Relative XIRR below matched benchmark by `>= 3 pp` on latest and preceding valid monthly observations. Any fresh Core `Rebalance_Required` class flag is eligible. Concentration only merits Home when top single holding rises `>= 5 pp` and ends `>= 25%`. | Compare matched performance and review allocation targets or underlying holdings. Positive active return remains domain context. |
| `tax.position` | Check-required events or an increased supported indicative net payable `>= INR 10,000` and `>= 10%` between two completed FYs. A zero prior payable permits `>= INR 10,000` with a new-amount qualifier. Individual opportunities remain Tax detail. | Inspect events, classification, credits or lots. The app presents indicative estimates only. |
| `plan.progress` | A decline of `>= 5 pp` in FI coverage across adjacent complete months, or a further decline after two consecutive month-over-month dips each `>= 2 pp`. | Compare observations/assumptions, inspect provenance, or compare explicit spending/reserve inputs. |
| `trust.data` | A blocking condition, failed latest run, or known current stale/failed inputs affecting a promoted conclusion. Surface one consolidated trust card. Older, explicitly selected observations carry their own dated trust state. | Inspect affected data and run context in Data & System. |

Spending persistence uses the latest three immediately consecutive complete observations against the immediately preceding three complete months. Use the median baseline for each metric independently. A per-month adverse breach is 5% and INR 2,500 for cash flow magnitudes, 3 pp for savings rate accompanied by INR 2,500 lower cash surplus. Non-INR uses the percentage/point gate with positive cash-flow baselines. `persistent` means the newest two or three months breach. `emerging` means newest breaches with no adjacent prior breach. `recovering` means newest is within threshold after two breaches. `normal` means newest within threshold with zero or one prior breach. `insufficient_history` covers any missing month, unusable baseline or incompatible scope in the six-month window. Persistence without a second active month cannot promote a small change. An isolated status describes observed history only. Phase 006 defines the distinct FI policy. Home excludes qualified investment/wealth alerts when freshness or reconciliation needed by the claim is unverified. Absolute facts with explicit qualifications remain accessible.

For wealth movement, compare the absolute magnitude of the signed change to both thresholds; retain the sign in the result. For safety’s coverage-drop trigger use Core’s `Emergency_Fund_Coverage`, measured on twelve-month core spending. For persistence, evaluate each of the newest three observations against the same preceding-three median; recovery requires both prior observations to breach. The tax FY and monthly spending scopes use their distinct source coverage rules.

### Trust and evidence

Confidence is `usable`, `limited`, or `unavailable`. Status is separate from observed/derived/estimate/model/scenario meaning. `limited` includes older trusted stored observations after a failed precommit run, missing corroboration, and a disclosed residual. `unavailable` includes locked, incompatible source contract, unsafe commit split, missing required value or column, invalid denominator, and insufficient comparable history for a specific claim. On the default latest-period briefing, flag an overdue monthly warehouse when the preceding calendar month is still missing seven calendar days after its end. Retain dated usable observations as older context and expose one trust item. Explicit historical selections retain their original observation dates and do not become stale merely through passage of time. Market/benchmark/FX staleness uses the individual observation basis in phase 005. Qualify only the affected conclusions. Explicit source provenance and period follow all evidence links and exports. Missing evidence shows a recoverable message and comparison context; no silent filter widening or warehouse run substitution.

Evidence links carry a typed destination, date range, stable IDs and compatible scope. Applying one creates a reversible page-local drill context. Use current-profile and warehouse-scope validation on click and require a fresh evaluation after switching warehouse. The default evidence surface has bounded previews and streaming exports. Bronze raw data, file registry payloads and opaque JSON are forensic evidence through existing specialist paths. Raw bytes and full config bodies never enter Home, the general fact model, or default financial exports.

### Column coverage and metric promotion

The reference inventory at the end covers every observed physical column and every registered metric ID. Apply dispositions in this order:

1. The exact promoted fields and derived measures in phases 003–006 take precedence for decision builders. Source identifiers, dates, currencies, flags, denominators, coverage and statuses are consumed as identity, context or guardrails. Published diagnostics such as reconciliation differences, estimate counts, risk, FX, provider results and model fingerprints qualify a result or explain a limitation. They are visible on the relevant specialist surface with their original names.
2. For other domain fields, use the table's paired route in the inventory. Expose measures as optional detail in the corresponding outcome or evidence chain, ranked by the question being asked. Preserve exact registered expressions, dimensions and aggregation for Guided Analytics. A table column without an established financial interpretation still has a searchable schema entry, typed bounded preview, and evidence export where supported. Missing fields show source-unavailable and retain their expected meaning. Every source appears in the catalog even when a particular profile has no rows for it.
3. Technical keys, dates, control flags and hashes support navigation, validation, identity or forensics. Bronze and Control Plane payloads stay in specialist bounded inspection. `cp_file_payloads` uses the existing local run/file detail and download flow and `cp_runs.execution_log` uses `ArchivedLogReader`. Exclude BLOB bodies from generic cells and CSV. This preserves analytical reach without promoting alternate labels for the same financial fact or treating a raw provider amount as canonical.

The phase 007 coverage view verifies this routing against `CatalogSnapshot`, exposes allowed related columns on demand, and opens the correct Explorer source/preview or specialist handler. New discovered columns follow their source's evidence role and are marked unclassified for promotion; an unforeseen required change goes through compatibility review. Phase 009 checks the dispositions for every present column, metric ID and prior analytical surface.

## Implementation ledger

### Contracts inherited by later consumers

| Implemented by | Public result available to the next phase |
|---|---|
| 001 | `AppContext.warehouse_scope` binds profile, committed analytical run, generation, committed snapshots, access and reason. Operational inspection has its own ID. A selection lacking a verifiable publication can still offer an independently readable Operations view. |
| 002 | `resolve_decision_scope(context, request, evaluation_date)` and `DecisionService.evaluate(scope, families)` supply ordered typed results. `Observation`, `Comparison`, `DriverBridge` and `EvidenceRef` carry units, dates, sign, qualifications and scope through presentation and exports. |
| 003 | `spending.expense`, `spending.income`, `spending.savings`, `safety.reserve`. An additive category slice can explain that category; a household-wide rate requires household-wide inputs. |
| 004 | `wealth.change`. The bridge uses the first verified opening, final observed close, summed net savings, market return flow and published residual. FX P&L is already within Core's market term. |
| 005 | `investments.performance`, `investments.allocation`, plus per-anchor market, FX and benchmark coverage. Verify the class is present in committed allocation rules before acting on a rebalance flag. |
| 006 | `tax.position`, `plan.progress`, plus the spending/reserve scenario calculator. Preserve signed INR credits and total-spending FI basis. The scenario changes only the explicitly named arithmetic inputs. |
| 007 | Home composes the nine financial family IDs above plus `trust.data`. Evidence navigation validates the originating profile, analytical run and generation. |
| 008 | Five decision review IDs, existing legacy/custom definitions, and v6 Studio history with distinct analytical and inspection IDs. Exports consume the already evaluated result. |

Where a phase refers to earlier work, resolve these contracts in the inherited checkout. If an accepted prerequisite is absent, record the missing implementation against its ledger entry before enabling the consumer.

| Phase | Depends on | Exit state | Effort estimate | Release |
|---|---|---|---|---|
| [001 Warehouse identity and manual baseline](phases/001-warehouse-identity-and-manual-baseline.md) | Studio/Core baseline | Safe warehouse, provenance and verification fixture paths | 2–3 days | Development |
| [002 Decision facts and comparison contracts](phases/002-decision-facts-and-comparisons.md) | 001 | Reusable types and pure evaluation primitives | 3–4 days | Development |
| [003 Spending and household safety](phases/003-spending-and-household-safety.md) | 002 | First integrated preview, with household evidence | 4–6 days | Optional local `1.2.0` preview |
| [004 Wealth and attribution](phases/004-wealth-and-attribution.md) | 003 | Reconciled net-worth explanation and underlying assets | 3–4 days | Development |
| [005 Investment quality and evidence](phases/005-investment-quality-and-evidence.md) | 004 | Matched return, allocation and risk decisions | 4–5 days | Development |
| [006 Tax and life planning](phases/006-tax-and-life-planning.md) | 005 | Assumption-aware tax and FI review and bounded what-ifs | 4–6 days | Development |
| [007 Home and evidence navigation](phases/007-home-and-evidence-navigation.md) | 006 | Home cutover and comprehensive Core evidence navigation | 4–6 days | Optional local `1.3.0` briefing |
| [008 Decision reviews and report compatibility](phases/008-decision-reviews-and-report-compatibility.md) | 007 | Shared review results, export support and v6 migration | 5–7 days | Development |
| [009 Cutover, coverage and release](phases/009-cutover-coverage-and-release.md) | 008 | Accepted end-to-end product and release candidate | 3–5 days | `2.0.0` candidate |

- [ ] 001 Warehouse identity and manual baseline
- [ ] 002 Decision facts and comparisons
- [ ] 003 Spending and household safety
- [ ] 004 Wealth and attribution
- [ ] 005 Investment quality and evidence
- [ ] 006 Tax and life planning
- [ ] 007 Home and evidence navigation
- [ ] 008 Decision reviews and report compatibility
- [ ] 009 Cutover, coverage and release

Preview versions are local usable boundaries. The final catalogue and provenance changes merit the proposed major release. Follow `.versionrc.js` and `CHANGELOG.md` for synced version fields and notes. The Windows executable uses `main.spec`/`poe build`, whereas the wheel/sdist path uses `uv build`. Publishing follows the existing repo workflow after explicit release approval.

## Verification, rollout and ownership

At each phase, keep the normal tray/direct launcher, read-only profile access and previously accepted routes usable. Implement in the order given, retain the earlier experience until its replacement and evidence pass manual review, then remove superseded paths when the phase authorizes it. For a rollback, retain the prior executable and Studio-only state backup before database migration, and keep the warehouse input untouched. Stage compatibility on copies. Keep expensive evidence and all forensic data lazy; Home only issues summary reads. Batch related queries in read-only sessions, use bounded result pages and chunked CSV, and guard response installation on route/context generation. Cache namespaces include profile, run/generation, comparator, filters, currency, evaluation date and policy. Reuse cache keys across preview and exports where scoped facts are identical.

Shan performs the manual checks and supplies phase acceptance. Record phase/build, profile alias or fixture, period and filters, steps, expected value/state, observed result and redacted screenshot or report excerpt if helpful. For a discrepancy, determine whether the code, contract or data causes it. Use the active phase to record a corrected expected outcome if a signed decision changes, and have Shan retest the cited steps. The current test suite and named tests are behavioral contracts and fixture references. Include the planned structured regression cases in implementation as specified, with test execution arranged separately at Shan’s request. During planning the earlier focused checks passed and the full Studio suite was stopped. Planning verification is source, schema metadata, document and link verification.

Read current source/tests as the authority for what exists, this README for cross-phase target contracts, and the active phase for exact changes. A conflict in current behavior versus target is recorded and tested as an intentional change. When sources disagree about meaning, trace the producer and fixture before changing financial behavior. Recheck touched contracts if either checkout has moved. A new Core dependency requires the missing financial fact, its decision consequence, reconciliation and tests, schema/compatibility contract, and a completed prerequisite phase. The baseline scope uses no new Core contract. Explain unsupported portfolio flow attribution, historic warehouse replay, matched FYTD liability, and career-break forecasting as unavailable or conditional where relevant. Shan approves scope or policy changes; ordinary coding choices stay with the implementer.

## Existing presentation and derived measures

This crosswalk distinguishes facts worth promoting from secondary calculations and audit surfaces. Each current chart, table or KPI inherits the row for its consumer family. Keep the data available at the destination shown. Where multiple existing presentations answer the same question, use the decision version for the primary view and the original measure in detail or legacy review under its source label.

| Existing consumer and behavior | Disposition and financial contract |
|---|---|
| Overview primary/secondary strips, net worth and balance bridge, income/expense cards, allocation and portfolio panels, FIRE trends, health footer | Replace the Overview presentation after cutover. Merge duplicate balances, spending, portfolio, and FI into scoped decision results. Existing Overview stock/flow queries and shared data remain for compatible consumers. Move full chart and evidence detail to the corresponding workspace. Replace the old broad dashboard links with exact comparison context. |
| Household Income efficiency, category composition, accounts, taxability and income shares | Cash-income sustainability is promoted. Composition, active/passive shares, account mix and taxability answer different questions and remain Income detail. Recompute a selected-period cash savings rate from flow components. Preserve Core trailing rates as dated context. |
| Household Expense core and real growth, cash/noncash, heatmap, treemap, account mix and category detail | Promote total/core change and reconciled signed drivers. Keep real/nominal from CPI-qualified Core context. Keep matrix, distribution and account slices as evidence, with their own period and denominator. |
| Budget & Cashflow forecast/actual, rule flags, activity water­fall, trend and transfer tables | Promote verified target breaches and reserve gap. Keep budget health flags as their own signals. Explain changes in cash with Core activity classifications and residual; disclosure of funding/divestments does not change spending. |
| Household Transactions ledger, date/account/kind/pagination/detail, volume and activity exports | Preserve and open from decision-linked IDs. Replace chart prominence with bounded details; show raw transaction and amount variants only after user chooses a slice. |
| Wealth stocks, asset group mix, asset detail/history, drawdown, nominal/real, Forex and asset P&L | Promote market net worth, Core bridge and supported implications. Keep book versus market, grouping, drawdown and liquidity in detailed views. Group balance stocks by snapshot/grain and display actual dates. |
| Investments allocation, holding history, gainers/losers, XIRR/benchmark, FX, concentration, lots, reconciliations and market evidence | Promote matched return, published target flags and concentration; preserve specialist tabs and direct drill. Rate differences and P&L use separate units. Lot returns, return statuses, tax rates and raw price sequences are dated evidence, and no averaging is promoted. |
| Tax position, income head and FY charts, reconciliation and event/lot views | Promote readiness and supported signed indicative net payable. Keep gross income, subhead estimates, full FY views, excluded/adjusting rows, tax context and historic events inspectable. No decision label implying statutory liability or a realizable harvesting amount. |
| FIRE trajectory, runway, model history, velocity, probability, and sensitivity sandbox | Promote Core total-spend coverage and gap. Keep dated model assumptions and projections in detail and replace the sandbox's old financial projection with the approved arithmetic comparison. Core simulations stay separately labeled. |
| Explorer coverage charts, Guided Analytics, preview, Saved Views, SQL and exports | Preserve. Searchable schema paths and user-selected metrics take secondary and novel measures out of the Home briefing while keeping them accessible. |
| Operations runs, syncs, provider tables, artifact events, forensic tree and JSONL, downloads | Preserve and group as Data & System. Promote only a trust signal with the affected decision scope. Logs, payloads and related fields are loaded on demand. |
| Reports built-in sources, charts, comparison tables, editor drafts, saved views and exports | Stage all 15 existing definitions as legacy/specialist. The five decision reviews use shared interpretation and exporter-neutral results; retain explicitly descriptive legacy block behavior with corrected provenance. |

The source inventory below is mechanical evidence for the crosswalk. Per-view calculations remain defined by their code and fixture contracts until replaced by the exact phase-scoped decision definitions above. Stable IDs shared across source files may have multiple consumers.

**KPI references.** The current source contains 144 file-level literal KPI IDs (144 unique).

- `analytics/fire_queries.py` · `fire_avg_income`, `fire_avg_savings`, `fire_avg_spend`, `fire_coverage`, `fire_gap`, `fire_implied_wealth`, `fire_probability`, `fire_runway_p50`, `fire_target_today`, `fire_terminal_p50`, `fire_wealth_velocity`, `fire_years_p50`.
- `analytics/household.py` · `expense_cash_mix`, `expense_concentration`, `expense_core`, `expense_fixed_variable`, `expense_funding_source`, `expense_non_core`, `expense_real_growth`, `expense_to_nw`, `expense_total`, `income_active`, `income_active_dependency`, `income_budget`, `income_cash_mix`, `income_concentration`, `income_gross_deductions`, `income_passive`, `income_taxability`, `income_total`.
- `analytics/household_budget_cashflow_queries.py` · `budget_actual_income`, `budget_core_spend`, `budget_emergency_runway`, `budget_investment_funding`, `budget_non_core_spend`, `cashflow_investing_financing`, `cashflow_net_movement`, `cashflow_operating`, `cashflow_reconciliation`.
- `analytics/investments_evidence_queries.py` · `ev_gap_count`, `ev_imputed_count`, `ev_latest_bm`, `ev_latest_fx`, `ev_latest_price`, `ev_obs_count`, `real_cost_basis`, `real_est_tax`, `real_events_count`, `real_ltcg`, `real_net_pnl`, `real_proceeds`, `real_stcg`, `recon_cost_adj`, `recon_groups`.
- `analytics/investments_queries.py` · `inv_after_tax_xirr`, `inv_benchmark`, `inv_concentration_rebalance`, `inv_current_value`, `inv_fx_pnl`, `inv_invested_value`, `inv_risk_concentration`, `inv_unrealized_pl`, `inv_xirr`, `lot_buy_value`, `lot_close_value`, `lot_harvest_loss`, `lot_lagging`, `lot_ltcg_value`, `lot_maturing_90d`, `lot_tax_if_sold`, `lot_total_count`, `lot_unrealized_pl`, `perf_abs_return`, `perf_active_return`, `perf_after_tax_xirr`, `perf_asset_pnl`, `perf_bm_xirr`, `perf_fx_pnl`, `perf_fy_realized_net`, `perf_hhi`, `perf_laggards`, `perf_ltcg_eligible`, `perf_max_drawdown`, `perf_xirr`.
- `analytics/operations_queries.py` · `for_cache`, `for_errors`, `for_malformed`, `for_ops`, `for_rows`, `for_stages`, `for_total_events`, `for_workers`, `ops_contracts`, `ops_freshness`, `ops_latest_duration`, `ops_latest_status`, `ops_latest_sync`, `ops_prov_attempts`, `ops_prov_cache_hit`, `ops_prov_reqs`, `ops_run_failures`, `ops_run_success_rate`, `ops_src_events`, `ops_src_files`, `ops_src_size`, `ops_src_synced`, `ops_sync_totals`, `ops_tracked_rows`.
- `analytics/overview.py` · `active_dependency`, `book_vs_market`, `fi_coverage`, `indicative_tax_exposure`, `latest_pfetl_run`, `liquid_illiquid_mix`, `liquidity_runway`, `market_net_worth`, `net_cashflow`, `net_investment_flow`, `passive_coverage`, `portfolio_hhi`, `portfolio_value`, `portfolio_xirr`, `savings_rate`, `total_expense`, `total_income`, `wealth_origin`.
- `analytics/tax_queries.py` · `tax_credits`, `tax_est_investment`, `tax_est_ledger`, `tax_event_readiness`, `tax_inv_gain_loss`, `tax_ledger_income`, `tax_net_exposure`, `tax_net_payable`, `tax_total_liability`.
- `analytics/wealth_queries.py` · `wealth_book_nw`, `wealth_debt_to_assets`, `wealth_foreign_exposure`, `wealth_liabilities`, `wealth_liquid_assets`, `wealth_liquidity_ratio`, `wealth_market_nw`, `wealth_real_nw_growth`, `wealth_total_assets`.

**Chart constructors.** 136 named figure builders. Preserve their analysis purpose and legacy consumers per the crosswalk.

- `ui/charts.py` · `build_asset_class_mix_figure`, `build_cashflow_efficiency_figure`, `build_category_breakup_figure`, `build_deployment_flow_figure`, `build_fire_trajectory_figure`, `build_heatmap_figure`, `build_net_worth_attribution_figure`, `build_portfolio_return_figure`, `build_treemap_figure`, `build_waterfall_figure`, `build_wealth_asset_split_figure`.
- `ui/charts_budget_cashflow.py` · `build_budget_allocation_trend_figure`, `build_budget_health_heatmap_figure`, `build_budget_target_vs_actual_figure`, `build_cashflow_activity_trend_figure`, `build_cashflow_waterfall_figure`, `build_emergency_runway_figure`.
- `ui/charts_expense.py` · `build_expense_account_mix_figure`, `build_expense_cash_vs_noncash_figure`, `build_expense_category_bars_figure`, `build_expense_core_trend_figure`, `build_expense_heatmap_figure`, `build_expense_real_vs_nominal_figure`, `build_expense_treemap_figure`.
- `ui/charts_explorer.py` · `build_catalog_layer_usage_figure`, `build_catalog_top_tables_figure`, `build_guided_explorer_figure`.
- `ui/charts_fire.py` · `build_fire_acceleration_cagr_figure`, `build_fire_corpus_targets_figure`, `build_fire_future_terminal_figure`, `build_fire_gap_coverage_figure`, `build_fire_horizon_years_figure`, `build_fire_income_vs_spend_figure`, `build_fire_monte_carlo_band_figure`, `build_fire_probability_trend_figure`, `build_fire_runway_comparison_figure`, `build_fire_savings_rate_figure`, `build_fire_scenario_projection_figure`, `build_fire_spend_vs_savings_figure`, `build_fire_velocity_accel_figure`.
- `ui/charts_income.py` · `build_income_account_mix_figure`, `build_income_category_bars_figure`, `build_income_composition_figure`, `build_income_trend_figure`, `build_income_ytd_figure`, `build_passive_income_engine_figure`.
- `ui/charts_investments.py` · `build_inv_active_alpha_figure`, `build_inv_allocation_bars_figure`, `build_inv_allocation_treemap_figure`, `build_inv_class_drift_figure`, `build_inv_class_target_drift_figure`, `build_inv_gainers_losers_figure`, `build_inv_holdings_top_figure`, `build_inv_isin_history_figure`, `build_inv_perf_alpha_trend_figure`, `build_inv_perf_asset_vs_fx_pnl_figure`, `build_inv_perf_concentration_figure`, `build_inv_perf_drawdown_figure`, `build_inv_perf_fx_impact_figure`, `build_inv_perf_risk_return_quadrant_figure`, `build_inv_perf_segment_alpha_figure`, `build_inv_perf_xirr_vs_bm_figure`, `build_inv_pnl_decomposition_figure`, `build_inv_risk_return_scatter_figure`, `build_inv_tax_harvest_figure`, `build_lot_alpha_scatter_figure`, `build_lot_days_to_ltcg_figure`, `build_lot_gain_loss_by_class_figure`, `build_lot_harvest_rec_figure`, `build_lot_holding_type_split_figure`, `build_lot_pre_vs_after_tax_figure`.
- `ui/charts_investments_evidence.py` · `build_inv_evidence_benchmark_figure`, `build_inv_evidence_fx_figure`, `build_inv_evidence_normalized_index_figure`, `build_inv_evidence_price_figure`, `build_inv_evidence_provenance_bar_figure`, `build_inv_evidence_value_area_figure`, `build_inv_realized_asset_vs_fx_figure`, `build_inv_realized_fy_pnl_figure`, `build_inv_realized_tax_drag_figure`, `build_inv_realized_tax_type_donut_figure`, `build_inv_recon_adjustments_figure`, `build_inv_recon_qty_bridge_figure`.
- `ui/charts_operations.py` · `build_ops_artifact_events_figure`, `build_ops_duration_trend_figure`, `build_ops_failure_domains_figure`, `build_ops_forensic_severity_figure`, `build_ops_forensic_slowest_ops_figure`, `build_ops_forensic_stage_figure`, `build_ops_forensic_workers_figure`, `build_ops_layer_contracts_figure`, `build_ops_provider_attempts_figure`, `build_ops_provider_status_figure`, `build_ops_source_categories_figure`, `build_ops_source_freshness_timeline_figure`, `build_ops_status_breakdown_figure`, `build_ops_sync_outcomes_figure`, `build_ops_table_row_counts_figure`, `build_ops_version_timeline_figure`.
- `ui/charts_tax.py` · `build_tax_breakdown_yoy_figure`, `build_tax_completeness_figure`, `build_tax_composition_donut_figure`, `build_tax_effective_rate_figure`, `build_tax_events_cumulative_figure`, `build_tax_events_status_source_figure`, `build_tax_events_subhead_figure`, `build_tax_events_timeline_figure`, `build_tax_fy_readiness_figure`, `build_tax_fy_trend_figure`, `build_tax_harvesting_exposure_figure`, `build_tax_harvesting_holding_figure`, `build_tax_head_breakdown_figure`, `build_tax_indicative_exposure_figure`, `build_tax_multi_fy_liability_figure`, `build_tax_recon_bridge_figure`, `build_tax_recon_liability_figure`, `build_tax_recon_yoy_figure`, `build_tax_source_type_figure`, `build_tax_waterfall_figure`.
- `ui/charts_transactions.py` · `build_tx_account_breakdown_figure`, `build_tx_daily_activity_figure`, `build_tx_kind_volume_figure`.
- `ui/charts_wealth.py` · `build_wealth_attribution_trend_figure`, `build_wealth_attribution_waterfall_figure`, `build_wealth_currency_donut_figure`, `build_wealth_drawdown_figure`, `build_wealth_foreign_exposure_trend_figure`, `build_wealth_group_treemap_figure`, `build_wealth_growth_drawdown_bubble_figure`, `build_wealth_investment_book_vs_market_figure`, `build_wealth_liquid_vs_illiquid_figure`, `build_wealth_liquidity_debt_figure`, `build_wealth_nw_comparison_figure`, `build_wealth_pnl_fx_figure`, `build_wealth_savings_vs_market_figure`.
- `reports/comparison.py` · `build_period_comparison_bar_figure`.

**Analytical models.** 128 typed classes with field annotations. The model modules remain the source of field types and mapping; each inherits the disposition of its family above.

- `analytics/explorer_models.py` · `CatalogFilter`, `CatalogCoverageSummary`, `CatalogBrowseResult`, `SurfaceColumnFilter`, `TablePreviewResult`, `GuidedSortSpec`, `ChartSuggestion`, `GuidedQuery`, `GuidedQueryResult`, `SqlQueryRequest`, `SqlQueryResult`.
- `analytics/fire_models.py` · `FireMonthlyPoint`, `SimulationRunRecord`, `FireSummarySnapshot`, `SimulationHistorySnapshot`.
- `analytics/household_models.py` · `IncomeMonthlyPoint`, `IncomeCategoryRow`, `IncomeGroupRow`, `IncomeAccountMixPoint`, `IncomeTaxabilitySummary`, `IncomeTransactionRow`, `IncomeTransactionPage`, `HouseholdIncomeSnapshot`, `ExpenseMonthlyPoint`, `ExpenseCategoryRow`, `ExpenseGroupRow`, `ExpenseAccountMixPoint`, `ExpenseHeatmapData`, `ExpenseTransactionRow`, `ExpenseTransactionPage`, `HouseholdExpenseSnapshot`, `BudgetHealthFlags`, `BudgetMonthlyPoint`, `HouseholdBudgetSnapshot`, `CashflowActivityPoint`, `TransferTransactionRow`, `TransferTransactionPage`, `HouseholdCashflowSnapshot`, `HouseholdTransactionQuery`, `HouseholdTransactionRow`, `TxDailyPoint`, `TxAccountPoint`, `HouseholdTransactionSummary`, `HouseholdTransactionPage`, `HouseholdTransactionDetail`.
- `analytics/investments_models.py` · `InvestmentHoldingRow`, `AllocationRow`, `AllocationSnapshot`, `InvestmentPortfolioSnapshot`, `InstrumentDetailSnapshot`, `PerformanceHistoryPoint`, `ConcentrationSummary`, `FxExposureRow`, `InvestmentPerformanceSnapshot`, `LotFilter`, `LotSummaryRow`, `LotKpiSummary`, `LotPageSnapshot`, `LotDetailSection`, `LotDetailSnapshot`, `RealizedEventFilter`, `RealizedEventRow`, `ReconciliationEventRow`, `ReconciliationGroupRow`, `RealizedReconciliationSnapshot`, `TradeLineageTrace`, `MarketObservationPoint`, `BenchmarkObservationPoint`, `FxObservationPoint`, `MarketEvidenceSnapshot`.
- `analytics/operations_models.py` · `RunSyncSummary`, `OperationRunRecord`, `RunHistoryFilter`, `LayerContractSummary`, `TableRowCountRecord`, `WarehouseHealthSnapshot`, `OperationsSnapshot`, `SourceFileRecord`, `SourceRegistryFilter`, `SourceRegistrySnapshot`, `ArtifactEventRecord`, `ArtifactEventFilter`, `ArtifactEventsSnapshot`, `ProviderRequestRecord`, `ProviderRequestFilter`, `ProviderRequestsSnapshot`, `RunFailureRecord`, `RunFailuresSnapshot`, `SnapshotPayloadRecord`, `SnapshotDiffEntry`, `SnapshotDiffResult`, `ForensicContext`, `ForensicError`, `ForensicEvent`, `ForensicEventFilter`, `OperationTreeNode`, `ForensicSummarySnapshot`, `ForensicEventsSnapshot`, `SourcePayloadResult`.
- `analytics/overview_models.py` · `OverviewBreakupItem`, `OverviewKPI`, `NetWorthPoint`, `CashflowPoint`, `PortfolioPoint`, `FirePoint`, `CategoryBreakupPoint`, `AssetClassPoint`, `WealthAssetSplitPoint`, `AttributionBridgeSummary`, `OverviewRunHealth`, `OverviewSnapshot`.
- `analytics/tax_models.py` · `TaxFYParameters`, `TaxFYSummarySnapshot`, `TaxIncomeBreakdownRow`, `TaxIncomeBreakdownSnapshot`, `TaxReconciliationRow`, `TaxReconciliationSnapshot`, `TaxEventFilter`, `TaxEventRow`, `TaxEventsSnapshot`, `TaxHarvestingSnapshot`.
- `analytics/wealth_models.py` · `WealthMonthlyPoint`, `NetWorthAttributionSnapshot`, `AssetGroupMixRow`, `CurrencyExposureRow`, `WealthAssetRow`, `AssetBreakdownSnapshot`, `WealthSummarySnapshot`.

**Report source IDs.** Phase 008 keeps the compatibility dispatch for these exact IDs.

- kpi_group · `cashflow.kpis`, `currency.kpis`, `evidence.kpis`, `expense.kpis`, `fire.kpis`, `forensic.kpis`, `fy.headline_kpis`, `income.kpis`, `monthly.data_health_kpis`, `monthly.portfolio_tax_fire_kpis`, `ops.health_kpis`, `overview.kpis`, `performance.kpis`, `portfolio.kpis`, `tax_inv.kpis`, `tax_pos.kpis`, `wealth.kpis`.
- chart · `cashflow.activity_waterfall_chart`, `cashflow.budget_vs_actual_chart`, `currency.exposure_chart`, `currency.fx_impact_chart`, `evidence.artifact_events_chart`, `evidence.category_freshness_chart`, `evidence.freshness_timeline_chart`, `expense.category_contribution_chart`, `expense.core_vs_real_trend_chart`, `fire.corpus_targets_chart`, `fire.gap_coverage_chart`, `fire.mc_band_chart`, `fire.runway_chart`, `fire.savings_rate_chart`, `fire.trajectory_chart`, `forensic.severity_outcome_chart`, `forensic.slow_ops_chart`, `forensic.stage_timeline_chart`, `forensic.workers_chart`, `fy.income_expense_mix_chart`, `income.active_vs_passive_trend_chart`, `income.category_composition_chart`, `monthly.alloc_donut_chart`, `monthly.attribution_waterfall`, `monthly.expense_breakup_chart`, `monthly.fire_traj_chart`, `monthly.income_expense_cashflow_chart`, `monthly.portfolio_xirr_chart`, `ops.run_trend_chart`, `ops.status_matrix_chart`, `ops.sync_outcome_chart`, `ops.top_tables_chart`, `ops.warehouse_health_chart`, `overview.net_worth_trend`, `performance.alpha_trend_chart`, `performance.asset_vs_fx_pnl_chart`, `performance.drawdown_chart`, `performance.segment_alpha_chart`, `performance.xirr_vs_benchmark_chart`, `portfolio.class_allocation_chart`, `portfolio.class_drift_chart`, `portfolio.gainers_losers_chart`, `portfolio.pnl_decomp_chart`, `portfolio.sector_allocation_chart`, `portfolio.top_holdings_chart`, `tax_inv.harvest_chart`, `tax_inv.holding_split_chart`, `tax_inv.maturing_ltcg_chart`, `tax_inv.realized_fy_chart`, `tax_pos.comp_donut_chart`, `tax_pos.fy_trend_chart`, `tax_pos.head_breakdown_chart`, `tax_pos.readiness_chart`, `tax_pos.recon_bridge_chart`, `wealth.asset_split_chart`, `wealth.book_vs_market_chart`, `wealth.cum_return_chart`.
- table · `cashflow.monthly_health_table`, `cashflow.statement_table`, `currency.country_breakdown_table`, `currency.fx_breakdown_table`, `evidence.artifact_events_table`, `evidence.payload_availability_table`, `expense.category_table`, `expense.top_transactions_table`, `fire.simulation_provenance_table`, `forensic.events_appendix_table`, `forensic.lineage_failures_table`, `fy.cashflow_statement_table`, `fy.tax_position_table`, `income.category_table`, `income.top_transactions_table`, `monthly.asset_class_mix_table`, `monthly.budget_cashflow_table`, `ops.providers_failures_table`, `ops.run_sync_table`, `overview.monthly_summary_table`, `performance.isin_table`, `portfolio.concentration_table`, `portfolio.holdings_drift_table`, `tax_inv.harvest_lots_table`, `tax_inv.realized_events_table`, `tax_pos.reconciliation_table`, `wealth.asset_subcategory_table`.

## Verified Core column and semantic metric inventory

The schema inventory below is audited against the live output column ordinals and the Studio registry. Names inside each row are exact. Types, primary keys and runtime column discovery remain owned by the source schema and `PFETLCatalog`. Read the preceding coverage rules for individual dispositions and fallback behavior.

### Gold financial publication

- `gold.cashflow_activity_summary` (24) · Spending · cash movement and reconciliation. `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`, `Opening_Cash_Balance`, `Closing_Cash_Balance`, `Net_Cash_Movement`, `Cash_Inflow_Operating`, `Cash_Outflow_Operating`, `Net_Cashflow_Operating`, `Cash_Inflow_Investing`, `Cash_Outflow_Investing`, `Net_Cashflow_Investing`, `Cash_Inflow_Financing`, `Cash_Outflow_Financing`, `Net_Cashflow_Financing`, `Internal_Transfer_Inflow`, `Internal_Transfer_Outflow`, `Net_Internal_Transfers`, `Total_Cash_Expenses`, `Total_Non_Cash_Expenses`, `Total_Cash_Inflow`, `Total_Cash_Outflow`, `Calculated_Net_Cashflow`, `Unreconciled_Difference`.
- `gold.cashflow_efficiency_analytics` (47) · Spending and Safety · outcomes, targets and run rates. `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`, `Is_Surplus_Month`, `Is_Investment_Target_Met`, `Total_Income`, `Total_Cash_Income`, `Total_Non_Cash_Income`, `Total_Expense`, `Active_Income`, `Passive_Income`, `Dividend_Income`, `Interest_Income`, `Core_Expense`, `NonCore_Expense`, `Total_Cash_Expense`, `Total_Non_Cash_Expense`, `Total_Investment_Deployed`, `Total_Investment_Redeemed`, `Redemption_Gain_Loss_Value`, `Net_Investment_Flow`, `Gross_Surplus`, `Net_Surplus_After_Invest`, `Income_MoM_Delta`, `Expense_MoM_Delta`, `Investment_MoM_Delta`, `Trailing_3M_Avg_Income`, `Trailing_3M_Avg_Expense`, `Trailing_3M_Avg_Investment`, `Savings_Rate_Pct`, `Investment_Rate_Pct`, `Active_Income_Share_Pct`, `Passive_Income_Share_Pct`, `Core_Expense_Share_Pct`, `NonCore_Expense_Share_Pct`, `Income_MoM_Pct`, `Expense_MoM_Pct`, `Trailing_3M_Avg_Savings_Rate`, `Trailing_3M_Avg_Investment_Rate`, `Liquidity_Ratio_Months`, `Debt_to_Asset_Ratio_Pct`, `YoY_Net_Worth_Growth_Pct`, `YoY_Net_Worth_Growth_Pct_Real`, `Expense_to_NW_Ratio`, `Emergency_Fund_Coverage`, `Passive_Income_Core_Expense_Coverage_Ratio`, `Active_Income_Dependency_Pct`.
- `gold.cashflow_expense_breakdown` (15) · Spending · expense drivers and category history. `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`, `CATEGORY_ID`, `CATEGORY_NAME`, `CATEGORY_GROUPS`, `Spend_Type`, `Is_Core_Expense`, `Is_Investment`, `Is_Discretionary`, `Total_Monthly_Spend`, `Cash_Spend`, `Non_Cash_Spend`, `Trailing_3M_Avg_Spend`, `Cumulative_YTD_Spend`.
- `gold.cashflow_income_breakdown` (14) · Spending · income drivers and income quality. `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`, `CATEGORY_ID`, `CATEGORY_NAME`, `CATEGORY_GROUPS`, `Is_Active_Income`, `Is_Passive_Income`, `Is_Dividend_Income`, `Is_Interest_Income`, `Is_Non_Cash_Income`, `Total_Monthly_Income`, `Trailing_3M_Avg_Income`, `Cumulative_YTD_Income`.
- `gold.core_monthly_fact` (45) · Spending, Wealth and Safety · outcomes, movements and balance basis. `MONTH_START_DATE`, `MONTH_END_DATE`, `Months_Elapsed`, `Total_Income`, `Total_Cash_Income`, `Total_Non_Cash_Income`, `Total_Expense`, `Total_Core_Expense`, `Total_Cash_Expense`, `Total_Non_Cash_Expense`, `Net_Cashflow_Month`, `Opening_Balance_Asset`, `Opening_Balance_Asset_Market`, `Closing_Balance_Asset`, `Closing_Balance_Asset_Market`, `Asset_Delta`, `Asset_Market_Delta`, `Total_Assets`, `Total_Assets_Market`, `Opening_Investment_Book_Value`, `Closing_Investment_Book_Value`, `Investment_Book_Value_Delta`, `Opening_Investment_Market_Value`, `Closing_Investment_Market_Value`, `Investment_Market_Value_Delta`, `Liquid_Assets`, `Liquid_Assets_Market`, `Total_Liabilities`, `Total_Net_Worth`, `Total_Net_Worth_Market`, `Total_Foreign_Currency_Exposure`, `Opening_Unrealized_PL`, `Closing_Unrealized_PL`, `Closing_Asset_PnL`, `Closing_Forex_PnL`, `Opening_Investment_XIRR`, `Closing_Investment_XIRR`, `Foreign_Exposure_Pct`, `CPI_INDEX`, `INFLATION_YOY_PCT`, `Net_Savings_Flow`, `Market_Return_Flow`, `Attribution_Residual`, `Inflation_Adjusted_Core_Expense`, `Real_Core_Expense_Growth_Pct`.
- `gold.forecast_budget_variance` (27) · Spending and Safety · configured targets, gap and breach evidence. `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`, `Is_Core_Overspent`, `Is_NonCore_Overspent`, `Is_Investment_Underfunded`, `Is_Income_Volatile`, `Is_Budget_Month_Healthy`, `Total_Income`, `Actual_Income`, `Budget_Income`, `Budget_Core_Expense_Target`, `Budget_NonCore_Expense_Target`, `Budget_Investment_Target`, `Budget_Surplus_Buffer`, `Budget_Total_Expense_Target`, `Actual_Core_Expense`, `Actual_NonCore_Expense`, `Investment_Deployed`, `Investment_Redeemed`, `Actual_Investment`, `Actual_Savings`, `Emergency_Fund_Gap`, `Rule_Core_Pct_Budget`, `Rule_NonCore_Pct_Budget`, `Rule_Investment_Pct_Budget`, `Zero_Income_Runway_Months`.
- `gold.investment_by_class` (22) · Investments · allocation by class. `Closing_Date`, `INSTRUMENT_CLASS`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `XIRR`, `After_Tax_XIRR`, `BM_XIRR`, `Active_Return`, `Max_Drawdown`, `Weight`, `Unrealized_Gain`, `Unrealized_Loss`, `FY_Realized_Gain`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`.
- `gold.investment_by_country` (31) · Investments · country and local/FX evidence. `Closing_Date`, `COUNTRY`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Total_Invested_Value_Local`, `Total_Current_Value_Local`, `Current_FX_Rate`, `Blended_FX_Buy_Rate`, `Currency_Appreciation_Pct`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `XIRR`, `After_Tax_XIRR`, `BM_XIRR`, `Active_Return`, `XIRR_Local`, `BM_XIRR_Local`, `Active_Return_Local`, `FX_XIRR_Impact`, `Max_Drawdown`, `Weight`, `Unrealized_Gain`, `Unrealized_Loss`, `FY_Realized_Gain`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`.
- `gold.investment_by_currency` (31) · Investments · currency and local/FX evidence. `Closing_Date`, `CURRENCY_ID`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Total_Invested_Value_Local`, `Total_Current_Value_Local`, `Current_FX_Rate`, `Blended_FX_Buy_Rate`, `Currency_Appreciation_Pct`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `XIRR`, `XIRR_Local`, `FX_XIRR_Impact`, `After_Tax_XIRR`, `BM_XIRR`, `BM_XIRR_Local`, `Active_Return`, `Active_Return_Local`, `Max_Drawdown`, `Weight`, `Unrealized_Gain`, `Unrealized_Loss`, `FY_Realized_Gain`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`.
- `gold.investment_by_geo` (22) · Investments · geographic allocation. `Closing_Date`, `GEO`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `XIRR`, `After_Tax_XIRR`, `BM_XIRR`, `Active_Return`, `Max_Drawdown`, `Weight`, `Unrealized_Gain`, `Unrealized_Loss`, `FY_Realized_Gain`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`.
- `gold.investment_by_industry` (22) · Investments · industry composition. `Closing_Date`, `INDUSTRY`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `XIRR`, `After_Tax_XIRR`, `BM_XIRR`, `Active_Return`, `Max_Drawdown`, `Weight`, `Unrealized_Gain`, `Unrealized_Loss`, `FY_Realized_Gain`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`.
- `gold.investment_by_instrument_type` (22) · Investments · instrument-type composition. `Closing_Date`, `INSTRUMENT_TYPE`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `XIRR`, `After_Tax_XIRR`, `BM_XIRR`, `Active_Return`, `Max_Drawdown`, `Weight`, `Unrealized_Gain`, `Unrealized_Loss`, `FY_Realized_Gain`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`.
- `gold.investment_by_isin` (46) · Investments · holding outliers, returns and exposure. `Closing_Date`, `ISIN`, `CURRENCY_ID`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Total_Invested_Value_Local`, `Total_Current_Value_Local`, `Current_FX_Rate`, `Blended_FX_Buy_Rate`, `Currency_Appreciation_Pct`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `CAGR`, `XIRR`, `XIRR_Local`, `FX_XIRR_Impact`, `After_Tax_XIRR`, `BM_CAGR`, `BM_XIRR`, `BM_XIRR_Local`, `Active_Return`, `Active_Return_Local`, `Is_Lagging_Benchmark`, `Outperforming_Lot_Ratio`, `Max_Drawdown`, `Weight`, `Unrealized_LTCG`, `Unrealized_STCG`, `Unrealized_Gain`, `Unrealized_LTCL`, `Unrealized_STCL`, `Unrealized_Loss`, `LTCG_Tax_If_Sold`, `STCG_Tax_If_Sold`, `FY_Realized_LTCG`, `FY_Realized_STCG`, `FY_Realized_Gain`, `FY_Realized_LTCL`, `FY_Realized_STCL`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`.
- `gold.investment_by_portfolio` (31) · Investments · matched return, value and risk. `Closing_Date`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `XIRR`, `After_Tax_XIRR`, `BM_XIRR`, `Active_Return`, `Max_Drawdown`, `Weight`, `Unrealized_Gain`, `Unrealized_Loss`, `FY_Realized_Gain`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`, `Top1_Holding_Weight`, `Top5_Holdings_Weight`, `Top10_Holdings_Weight`, `HHI_Score`, `Effective_Holdings_Count`, `LTCG_Maturing_30D`, `LTCG_Maturing_90D`, `LTCG_Maturing_180D`, `LTCG_Maturing_365D`, `LTCG_Mature_Value`.
- `gold.investment_by_sector` (22) · Investments · sector composition. `Closing_Date`, `SECTOR`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `XIRR`, `After_Tax_XIRR`, `BM_XIRR`, `Active_Return`, `Max_Drawdown`, `Weight`, `Unrealized_Gain`, `Unrealized_Loss`, `FY_Realized_Gain`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`.
- `gold.investment_by_subtype` (23) · Investments · subtype composition. `Closing_Date`, `INSTRUMENT_SUBTYPE`, `INSTRUMENT_CLASS`, `Total_Invested_Value`, `Total_Current_Value`, `Total_Quantity`, `Total_Stocks`, `Unrealized_PL`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Absolute_Return`, `XIRR`, `After_Tax_XIRR`, `BM_XIRR`, `Active_Return`, `Max_Drawdown`, `Weight`, `Unrealized_Gain`, `Unrealized_Loss`, `FY_Realized_Gain`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`.
- `gold.investment_portfolio_summary` (32) · Investments · holdings, drift and concentration. `MONTH_START_DATE`, `Max_Closing_Date`, `ISIN`, `CURRENCY_ID`, `INSTRUMENT_NAME`, `INSTRUMENT_CLASS`, `INSTRUMENT_TYPE`, `INSTRUMENT_SUBTYPE`, `SECTOR`, `Rebalance_Required`, `ISIN_Market_Value`, `ISIN_Book_Value`, `ISIN_Market_Value_Local`, `ISIN_Book_Value_Local`, `ISIN_Unrealized_PnL`, `ISIN_Asset_PnL`, `ISIN_Forex_PnL`, `ISIN_Forex_Contribution_Pct`, `ISIN_XIRR_Local`, `ISIN_FX_XIRR_Impact`, `ISIN_BM_XIRR`, `ISIN_BM_XIRR_Local`, `ISIN_Active_Return`, `ISIN_Active_Return_Local`, `ISIN_Weight`, `Class_Weight`, `Class_Target_Weight`, `Class_Drift`, `Sector_Weight`, `Monthly_Market_Value_Change_Pct`, `ISIN_Harvestable_Loss`, `Tax_Harvesting_Priority_Score`.
- `gold.tax_financial_year_summary` (21) · Tax · FY estimates, coverage and event counts. `FY`, `Total_Ledger_Income`, `Total_Investment_Gain_Loss`, `Total_Tax_Credits`, `Total_Estimated_Investment_Tax`, `Investment_Tax_Estimate_Count`, `Investment_Tax_Estimate_Missing_Count`, `Investment_Tax_Estimate_Complete`, `Total_Estimated_Ledger_Tax`, `Ledger_Tax_Estimate_Count`, `Ledger_Tax_Estimate_Missing_Count`, `Ledger_Tax_Estimate_Complete`, `Total_Event_Count`, `Ready_Count`, `Check_Required_Count`, `Indicative_Unrealized_Tax_Liability`, `Indicative_Harvestable_Tax_Savings`, `Indicative_Net_Tax_Exposure`, `Total_Indicative_Tax_Liability`, `Indicative_Net_Tax_Payable`, `Total_Tax_Estimate_Complete`.
- `gold.tax_income_breakdown` (12) · Tax · income head and source evidence. `FY`, `Income_Head`, `Tax_Sub_Head`, `Source_Type`, `Event_Amount_INR`, `Estimated_Tax_INR`, `Estimated_Tax_Event_Count`, `Estimated_Tax_Missing_Count`, `Estimated_Tax_Complete`, `Event_Count`, `Ready_Count`, `Check_Required_Count`.
- `gold.tax_reconciliation` (26) · Tax · ledger/quant reconciliation, credits and completeness. `FY`, `Tax_Sub_Head`, `Ledger_Tax_Event_Amount`, `Excluded_Non_Taxable_Amount`, `Excluded_Non_Taxable_Event_Count`, `Excluded_Investment_Ledger_Amount`, `Excluded_Investment_Ledger_Event_Count`, `Quant_Realized_Gain_Loss`, `Estimated_Investment_Tax`, `Estimated_Tax_Event_Count`, `Estimated_Tax_Missing_Count`, `Estimated_Investment_Tax_Complete`, `Estimated_Ledger_Tax`, `Ledger_Tax_Estimate_Count`, `Ledger_Tax_Estimate_Missing_Count`, `Estimated_Ledger_Tax_Complete`, `Total_Indicative_Tax_Liability`, `Indicative_Net_Tax_Payable`, `Total_Tax_Estimate_Complete`, `Tax_Credit_Amount`, `Tax_Event_Amount`, `Investment_Source_Difference_INR`, `Ledger_Event_Count`, `Quant_Event_Count`, `Tax_Credit_Event_Count`, `Check_Required_Count`.
- `gold.wealth_asset_breakdown` (33) · Wealth and Safety · asset, liability, accessibility, movement and exposure. `MONTH_START_DATE`, `MONTH_END_DATE`, `ASSET_SUBCATEGORY_ID`, `Opening_Balance`, `Closing_Balance`, `Closing_Balance_Market`, `All_Time_High_Balance`, `Liquid_Assets`, `Liquid_Assets_Market`, `Closing_Asset_PnL`, `Closing_Forex_PnL`, `MoM_Balance_Growth_%`, `YoY_Balance_Growth_%`, `Organic_Growth_Value`, `Organic_Yield_%`, `Drawdown_From_Peak`, `Investment_Contribution_Pct`, `Savings_to_NW_Ratio`, `Income_Inflow`, `Cash_Income_Inflow`, `Non_Cash_Income_Inflow`, `Expense_Outflow`, `Core_Expense_Outflow`, `Cash_Expense_Outflow`, `Non_Cash_Expense_Outflow`, `Net_Transfers`, `Net_Cashflow_Month`, `Surplus_Deficit_Month`, `Cumulative_Net_Savings`, `3M_Avg_Expense`, `3M_Avg_Core_Expense`, `3M_Avg_Income`, `Months_of_Runway`.
- `gold.wealth_fire_analytics` (35) · Plan · projections, assumptions, coverage and horizon. `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`, `Projected_FI_Date_P50`, `Total_Income`, `Total_Cash_Income`, `Trailing_6M_Avg_Spend`, `Trailing_12M_Avg_Spend`, `Trailing_6M_Avg_Savings`, `Trailing_12M_Avg_Savings`, `Target_FI_Today`, `Coast_FI_Today`, `Lean_FI_Today`, `Target_FI_Total_Future_Nominal`, `FI_Gap`, `FI_Gap_Monthly_Trend`, `Terminal_Wealth_Nominal_P50`, `Real_Return_Assumed_Pct`, `Wealth_Velocity`, `Wealth_Acceleration`, `Real_NW_CAGR_3Y`, `Current_FI_Coverage_Pct`, `Estimated_Months_To_FI_Linear`, `Months_To_FI_Conservative_P90`, `Months_To_FI_Base_P50`, `Months_To_FI_Aggressive_P10`, `Probability_Of_Success_Pct`, `Years_To_FI_P50`, `Runway_Months_Linear`, `Runway_Months_Stressed_P10`, `Runway_Months_Base_P50`, `Withdrawal_Rate_If_Retired_Now`, `Savings_Rate_Required`, `Savings_Rate_Actual`, `FI_Velocity`.

### Silver evidence and dimensions

- `silver.dim_asset_category` (9) · Wealth/Safety · asset grouping and accessibility. `UID`, `ASSET_GROUP`, `TYPE`, `ledger_role`, `cashflow_activity_type`, `settlement_timing`, `Is_Digital_Asset`, `is_cash_pool`, `is_non_cash_pnl`.
- `silver.dim_asset_subcategory` (14) · Wealth/Safety and Transactions · stable asset IDs and accessibility. `UID`, `ASSET_GROUP_ID`, `CURRENCY_ID`, `ASSET_NAME`, `ASSET_DESCRIPTION`, `NOTES`, `ledger_role`, `cashflow_activity_type`, `settlement_timing`, `Is_Liquid`, `Is_Illiquid`, `Is_Digital_Asset`, `is_cash_pool`, `is_non_cash_pnl`.
- `silver.dim_benchmark_master` (4) · Investments · matched benchmark identity. `ID`, `CURRENCY_ID`, `Benchmark_Name`, `yF_Ticker`.
- `silver.dim_calendar` (64) · Financial scopes · period/FY coverage and evidence. `Date`, `Day`, `Day_Name`, `Day_Name_Short`, `Day_Ordinal`, `Day_Ordinal_Name`, `Weekday`, `IS_WEEKEND`, `Week`, `Week_Ordinal`, `Week_Ordinal_Name`, `Week_Name`, `Week_Year`, `Week_Name_Year`, `Start_of_Week`, `End_of_Week`, `Month`, `Month_Name`, `Month_Name_Short`, `Month_Year`, `Short_Month_Year`, `V_Short_Month_Year`, `Month_Ordinal`, `Start_of_Month`, `End_of_Month`, `Days_in_Month`, `Month_Progress_Pct`, `Quarter`, `Quarter_Name`, `Quarter_Year`, `Quarter_Ordinal`, `Start_of_Quarter`, `End_of_Quarter`, `Year`, `Days_in_Year`, `Year_Progress_Pct`, `Financial_Year`, `FY_Year`, `FY_Month`, `FY_Month_Ordinal`, `FY_Quarter`, `FY_Quarter_Name`, `FY_Quarter_Year`, `FY_Quarter_Ordinal`, `FY_Start_of_Month`, `FY_End_of_Month`, `FY_Start_of_Quarter`, `FY_End_of_Quarter`, `Is_Last_Day_Of_Month`, `Is_Last_Day_Of_Quarter`, `Is_Last_Day_Of_Year`, `Is_Last_Day_Of_FY`, `Is_Quarter_End_Month`, `Is_Tax_Harvesting_Season`, `Is_Current_Month`, `Is_Previous_Month`, `Is_Current_Quarter`, `Is_Previous_Quarter`, `Is_Current_Year`, `Is_Previous_Year`, `Is_Current_FY`, `Is_YTD`, `Is_FY_YTD`, `Is_Future_Date`.
- `silver.dim_currency` (7) · Investments and Wealth · currency identity. `UID`, `CURRENCY_NAME`, `ISO`, `Target_Currency_Code`, `yF_Ticker`, `SYMBOL`, `Is_Active`.
- `silver.dim_expense_category` (2) · Spending · expense category labels and keys. `UID`, `CATEGORY_NAME`.
- `silver.dim_expense_subcategory` (4) · Spending · expense transaction linkage. `UID`, `CATEGORY_ID`, `CATEGORY_NAME`, `Is_Core_Expense`.
- `silver.dim_income_category` (3) · Spending · income category labels and keys. `UID`, `CATEGORY_NAME`, `CATEGORY_NAME_SHORT`.
- `silver.dim_income_subcategory` (15) · Spending · income/tax classification and linkage. `UID`, `CATEGORY_ID`, `CATEGORY_NAME`, `CATEGORY_GROUPS`, `Is_Active_Income`, `Is_Passive_Income`, `Is_Dividend_Income`, `Is_Interest_Income`, `Is_Non_Cash_Income`, `Is_Investment_Exclusion`, `Is_Tax_Credits`, `Tax_Income_Head`, `Tax_Sub_Head`, `Taxability`, `Tax_Method`.
- `silver.dim_instrument_master` (17) · Investments · identity and classification. `ISIN`, `CATEGORY_ID`, `BENCHMARK_ID`, `CURRENCY_ID`, `INSTRUMENT_NAME`, `INSTRUMENT_HOUSE`, `INSTRUMENT_CLASS`, `INSTRUMENT_TYPE`, `INSTRUMENT_SUBTYPE`, `SECTOR`, `INDUSTRY`, `COUNTRY`, `GEO`, `GEO_SUBTYPE`, `YAHOO_TICKER`, `TAX_TYPE`, `TAX_SUBTYPE`.
- `silver.fact_currency_fx_rates` (13) · Investments · FX observation evidence. `Date`, `Currency_ID`, `Currency_Code`, `Target_Currency_Code`, `yF_Ticker`, `FX_Rate`, `Data_Provider`, `Extraction_Time`, `Requested_Start`, `Requested_End`, `Is_Closure_Gap`, `Is_Imputed`, `First_Observation_Date`.
- `silver.fact_expense_transactions` (16) · Spending · filtered expense transactions. `UID`, `DATE`, `ASSET_ID`, `CATEGORY_ID`, `CURRENCY_ID`, `TO_ASSET_ID`, `TRANSFER_UID`, `TIME`, `DESCRIPTION`, `PAID`, `TRANSACTION_TYPE`, `Is_Core_Expense`, `BASE_AMOUNT`, `AMOUNT_ACCOUNT`, `LOCAL_AMOUNT`, `EXCH_RATE`.
- `silver.fact_income_transactions` (19) · Spending · filtered income transactions. `UID`, `DATE`, `ASSET_ID`, `CATEGORY_ID`, `CURRENCY_ID`, `TO_ASSET_ID`, `TRANSFER_UID`, `TIME`, `DESCRIPTION`, `PAID`, `TRANSACTION_TYPE`, `Is_Active_Income`, `Is_Dividend_Income`, `Is_Interest_Income`, `Is_Non_Cash_Income`, `BASE_AMOUNT`, `AMOUNT_ACCOUNT`, `LOCAL_AMOUNT`, `EXCH_RATE`.
- `silver.fact_investment_benchmark_data` (12) · Investments · benchmark observation evidence. `Date`, `ID`, `CURRENCY_ID`, `Benchmark_Name`, `yF_Ticker`, `Close`, `Data_Provider`, `Extraction_Time`, `Requested_Start`, `Requested_End`, `Is_Closure_Gap`, `Is_Imputed`.
- `silver.fact_investment_lot_analytics` (88) · Investments and Tax · lot detail, freshness, returns and tax evidence. `Lot_ID`, `Closing_Date`, `ISIN`, `CURRENCY_ID`, `Buy_Date`, `Purchase_ID`, `Lot_Source_Type`, `BENCHMARK_ID`, `TAX_TYPE`, `TAX_SUBTYPE`, `Quantity`, `Execution_Residual`, `Buy_Price`, `Market_Price`, `Buy_Value`, `Close_Value`, `Buy_Value_Local`, `Close_Value_Local`, `Blended_FX_Buy_Rate`, `Buy_Price_Local`, `Market_Price_Local`, `FX_Rate_Buy`, `FX_Rate_Snap`, `Currency_Appreciation_Pct`, `P/L`, `Absolute_Return`, `Absolute_Return_Local`, `Asset_PnL`, `Forex_PnL`, `Forex_Contribution_Pct`, `Asset_Return_Pct`, `Forex_Return_Pct`, `Lot_CAGR`, `Lot_CAGR_Status`, `Lot_CAGR_Local`, `CAGR`, `CAGR_Status`, `XIRR`, `XIRR_Status`, `XIRR_Local`, `FX_XIRR_Impact`, `After_Tax_XIRR`, `BM_Buy_Price`, `BM_Market_Price`, `Lot_BM_Return`, `Lot_BM_CAGR`, `Lot_BM_CAGR_Status`, `Lot_BM_CAGR_Local`, `BM_CAGR`, `BM_CAGR_Status`, `BM_XIRR`, `BM_XIRR_Local`, `Active_Return`, `Active_Return_Local`, `Lot_Alpha`, `Is_Lagging_Benchmark`, `Max_Drawdown`, `Lot_Weight`, `Portfolio_Weight`, `Outperforming_Lot_Ratio`, `Dietz_Day_Weight`, `Age_Days`, `LTCG_Threshold_Days`, `Days_To_LTCG`, `Holding_Type`, `Tax_Rate`, `Unrealized_LTCG`, `Unrealized_STCG`, `Unrealized_Gain`, `Unrealized_LTCL`, `Unrealized_STCL`, `Unrealized_Loss`, `LTCG_Tax_If_Sold`, `STCG_Tax_If_Sold`, `After_Tax_PL`, `After_Tax_Close_Value`, `FY`, `FY_Realized_LTCG`, `FY_Realized_STCG`, `FY_Realized_Gain`, `FY_Realized_LTCL`, `FY_Realized_STCL`, `FY_Realized_Loss`, `FY_Realized_Net_PnL`, `Equity_LTCG_Exemption`, `Stepup_Eligible`, `Can_Harvest_Loss`, `Harvest_Recommendation`.
- `silver.fact_investment_market_data` (22) · Investments · market observations and source evidence. `Date`, `ISIN`, `CURRENCY_ID`, `__file_category__`, `Quantity`, `Closing_Price`, `Buy_Price`, `Closing_Value`, `Buy_Value`, `Closing_Price_Local`, `Buy_Price_Local`, `Closing_Value_Local`, `Buy_Value_Local`, `FX_Rate`, `Unit_PnL`, `Total_PnL`, `Data_Provider`, `Extraction_Time`, `Requested_Start`, `Requested_End`, `Is_Closure_Gap`, `Is_Imputed`.
- `silver.fact_investment_purchases` (11) · Investments · order and lot lineage. `Purchase_ID`, `Date`, `ISIN`, `CURRENCY_ID`, `__file_category__`, `Quantity`, `Price`, `Value`, `Price_Local`, `Value_Local`, `FX_Rate`.
- `silver.fact_investment_realized_events` (24) · Investments and Tax · realized gain and disposal lineage. `Realized_Event_ID`, `Sale_ID`, `Lot_ID`, `Purchase_ID`, `ISIN`, `Acquisition_Date`, `Disposal_Date`, `FY`, `Quantity_Disposed`, `Acquisition_Price`, `Disposed_Cost_Basis`, `Sale_Price`, `Sale_Proceeds`, `Realized_Gain_Loss`, `Holding_Type`, `Tax_Type`, `Tax_Subtype`, `Lot_Source_Type`, `Currency_ID`, `Asset_PnL_Local`, `Asset_PnL`, `Forex_PnL`, `Applied_Rate`, `Estimated_Tax`.
- `silver.fact_investment_reconciliation_events` (17) · Investments · adjustments and reconciliation. `Reconciliation_Group_ID`, `Reconciliation_Event_ID`, `Run_ID`, `ISIN`, `Reconciliation_Date`, `Lot_ID`, `Purchase_ID`, `Adjustment_Type`, `Reason`, `Broker_Quantity`, `Reconstructed_Quantity`, `Quantity_Adjustment`, `Broker_Cost_Basis`, `Reconstructed_Cost_Basis`, `Cost_Basis_Adjustment`, `Original_Unit_Cost`, `Adjusted_Unit_Cost`.
- `silver.fact_investment_sales` (17) · Investments · sales and disposal lineage. `Sale_ID`, `Date`, `ISIN`, `CURRENCY_ID`, `__file_category__`, `Quantity`, `Sell_Price`, `Sell_Value`, `Buy_Price`, `Buy_Value`, `Sell_Price_Local`, `Sell_Value_Local`, `Buy_Price_Local`, `Buy_Value_Local`, `FX_Rate`, `Unit_PnL`, `Total_PnL`.
- `silver.fact_opening_balances` (4) · Wealth/Safety · opening position evidence. `ZASSETUID`, `ZAMOUNTACCOUNT`, `ZTXDATESTR`, `ZUTIME`.
- `silver.fact_tax_events` (15) · Tax · filtered events and readiness. `Tax_Event_ID`, `FY`, `Event_Date`, `Source_Type`, `Source_ID`, `Income_Head`, `Tax_Sub_Head`, `Amount_INR`, `Applied_Rate`, `Estimated_Tax`, `CURRENCY_ID`, `Tax_Status`, `Tax_Status_Reason`, `ISIN`, `Lot_ID`.
- `silver.fact_transfer_transactions` (18) · Spending · transfer lineage and reconciliation. `UID`, `DATE`, `ADJUSTED_DATE_FOR_ANALYSIS`, `ASSET_ID`, `TO_ASSET_ID`, `CATEGORY_ID`, `CURRENCY_ID`, `TRANSFER_UID`, `TIME`, `DESCRIPTION`, `PAID`, `TRANSACTION_TYPE`, `TRANSFER_TYPE`, `BASE_AMOUNT`, `AMOUNT_ACCOUNT`, `AMOUNT_PROPER`, `LOCAL_AMOUNT`, `EXCH_RATE`.
- `silver.ref_financial_year_parameters` (23) · Tax and Plan · FY parameters and model input context. `FY`, `FY_Start_Date`, `FY_End_Date`, `Debt_MF_Cutoff_Date`, `Inflation_Rate`, `Risk_Free_Rate`, `Equity_Listed_LTCG`, `Equity_Listed_STCG`, `Equity_Unlisted_LTCG`, `Equity_Unlisted_STCG`, `Equity_LTCG_Exemption`, `Gold_LTCG`, `Gold_STCG`, `Debt_MF_Pre_Cutoff_LTCG`, `Debt_MF_Pre_Cutoff_STCG`, `Debt_MF_Post_Cutoff_LTCG`, `Debt_MF_Post_Cutoff_STCG`, `Other_Debt_LTCG`, `Other_Debt_STCG`, `Default_LTCG`, `Default_STCG`, `Estimated_Ordinary_Income_Tax_Rate`, `Remarks`.

### Warehouse metadata and Control Plane

- `meta.m_Data_Contracts` (8) · Data & System · compatibility and publication identities. `contract_id`, `layer`, `physical_table`, `domain`, `grain`, `producer`, `is_full_replace`, `publication_order`.
- `meta.m_File_Registry` (10) · Data & System · file provenance. `file_id`, `file_name`, `relative_path`, `file_category`, `file_type`, `file_hash`, `file_size_bytes`, `first_ingested`, `last_ingested`, `row_count`.
- `meta.m_Financial_Rules` (4) · Data & System and Plan · published rules evidence. `Rule_Domain`, `Rule_Type`, `Target_Level`, `Target_ID`.
- `meta.m_Latest_Simulation` (15) · Plan · latest simulation provenance. `simulation_id`, `run_id`, `created_at`, `root_seed`, `iterations`, `horizon`, `input_as_of_date`, `model_implementation_version`, `model_fingerprint`, `input_fingerprint`, `result_fingerprint`, `contract_registry_fingerprint`, `settings_snapshot_id`, `rules_snapshot_id`, `status`.
- `meta.m_Settings` (3) · Data & System · published settings evidence. `Setting_Group`, `Setting_Key`, `Setting_Value`.
- `meta.m_Table_Row_Counts` (4) · Data & System · publication and coverage evidence. `schema_name`, `table_name`, `row_count`, `generated_at`.
- `cp_artifact_run_events` (14) · Data & System · publication and artifact change evidence. `event_id`, `run_id`, `file_id`, `event_type`, `event_at`, `observed_path`, `content_hash`, `previous_status`, `new_status`, `event_reason`, `affected_table`, `detecting_run_id`, `replay_run_id`, `convergence_result`.
- `cp_external_provider_requests` (11) · Data & System · provider and freshness evidence. `request_id`, `run_id`, `provider`, `entity`, `requested_start`, `requested_end`, `attempt_count`, `status`, `failure_class`, `final_error`, `created_at`.
- `cp_file_payloads` (2) · Data & System · existing guarded payload download. `file_id`, `file_bytes`.
- `cp_file_registry` (16) · Data & System · source versions and payload lineage. `file_id`, `file_name`, `relative_path`, `file_category`, `file_type`, `file_hash`, `file_size_bytes`, `sync_status`, `first_seen_run_id`, `first_seen_at`, `last_seen_run_id`, `last_seen_at`, `last_changed_run_id`, `last_changed_at`, `last_synced_run_id`, `last_synced_at`.
- `cp_rules_snapshots` (4) · Data & System and Plan · run-scoped assumptions and drift. `snapshot_id`, `content_hash`, `canonical_payload`, `created_at`.
- `cp_run_failures` (9) · Data & System · recovery, affected sources and failures. `id`, `run_id`, `failed_isin`, `stage`, `error_type`, `error_message`, `traceback_log`, `failure_domain`, `created_at`.
- `cp_run_sync_summaries` (8) · Data & System · affected sync scopes. `run_id`, `actionable_count`, `synced_count`, `healed_count`, `failed_count`, `deferred_count`, `sync_status`, `created_at`.
- `cp_runs` (10) · Data & System · analytical identity, attempts and archived logs. `run_id`, `started_at`, `finished_at`, `status`, `commit_state`, `application_version`, `schema_version`, `settings_snapshot_id`, `rules_snapshot_id`, `execution_log`.
- `cp_settings_snapshots` (4) · Data & System · run-scoped settings and drift. `snapshot_id`, `content_hash`, `canonical_payload`, `created_at`.
- `cp_simulation_runs` (14) · Plan and Data & System · simulation identity, fingerprints and historical operational context. `simulation_id`, `run_id`, `created_at`, `root_seed`, `iterations`, `horizon`, `input_as_of_date`, `settings_snapshot_id`, `rules_snapshot_id`, `input_fingerprint`, `model_fingerprint`, `model_implementation_version`, `status`, `result_fingerprint`.

### Bronze provider and source evidence

- `bronze.benchmark_history` (13) · Explore / Data & System · raw source lineage and bounded preview. `Date`, `Close`, `ID`, `Benchmark_Name`, `yF_Ticker`, `CURRENCY_ID`, `Data_Provider`, `Extraction_Time`, `Requested_Start`, `Requested_End`, `Is_Closure_Gap`, `__file_name__`, `__folder_path__`.
- `bronze.benchmark_master` (6) · Explore / Data & System · raw source lineage and bounded preview. `ID`, `Benchmark_Name`, `yF_Ticker`, `Currency`, `__file_name__`, `__folder_path__`.
- `bronze.column_master` (5) · Explore / Data & System · raw source lineage and bounded preview. `TABLE_NAME`, `OLD_COLUMN`, `NEW_COLUMN`, `__file_name__`, `__folder_path__`.
- `bronze.currency_fx_rates` (14) · Explore / Data & System · raw source lineage and bounded preview. `Date`, `Currency_ID`, `Currency_Name`, `Currency_Code`, `Target_Currency_Code`, `yF_Ticker`, `FX_Rate`, `Data_Provider`, `Extraction_Time`, `Requested_Start`, `Requested_End`, `Is_Closure_Gap`, `__file_name__`, `__folder_path__`.
- `bronze.currency_reference` (8) · Explore / Data & System · raw source lineage and bounded preview. `UID`, `Currency_Code`, `Target_Currency_Code`, `yF_Ticker`, `Currency_Name`, `Is_Active`, `__file_name__`, `__folder_path__`.
- `bronze.financial_year_parameters` (25) · Explore / Data & System · raw source lineage and bounded preview. `FY`, `FY_Start_Date`, `FY_End_Date`, `Debt_MF_Cutoff_Date`, `Inflation_Rate`, `Risk_Free_Rate`, `Estimated_Ordinary_Income_Tax_Rate`, `Equity_LTCG_Exemption`, `Equity_Listed_LTCG`, `Equity_Listed_STCG`, `Equity_Unlisted_LTCG`, `Equity_Unlisted_STCG`, `Gold_LTCG`, `Gold_STCG`, `Debt_MF_Pre_Cutoff_LTCG`, `Debt_MF_Pre_Cutoff_STCG`, `Debt_MF_Post_Cutoff_LTCG`, `Debt_MF_Post_Cutoff_STCG`, `Other_Debt_LTCG`, `Other_Debt_STCG`, `Default_LTCG`, `Default_STCG`, `Remarks`, `__file_name__`, `__folder_path__`.
- `bronze.household_asset_group` (12) · Explore / Data & System · raw source lineage and bounded preview. `DEVICE_ID`, `uid`, `IS_DEL`, `USETIME`, `ACC_GROUP_NAME`, `TYPE`, `ORDERSEQ`, `isSynced`, `syncTime`, `syncVersion`, `__file_name__`, `__folder_path__`.
- `bronze.household_assets` (27) · Explore / Data & System · raw source lineage and bounded preview. `ID`, `CARD_DAY_FIN`, `CARD_DAY_PAY`, `NIC_NAME`, `ORDERSEQ`, `ZDATA`, `ZDATA1`, `ZDATA2`, `IS_TRANS_EXPENSE`, `IS_CARD_AUTO_PAY`, `APP_PACKAGE`, `APP_NAME`, `SMS_TEL`, `SMS_STRING`, `A_UTIME`, `CARD_USAGE_HURDLE_TYPE`, `CARD_USAGE_HURDLE_START_DATE`, `CARD_USAGE_HURDLE_AMOUNT`, `uid`, `currencyUid`, `cardAssetUid`, `groupUid`, `isSynced`, `syncTime`, `syncVersion`, `__file_name__`, `__folder_path__`.
- `bronze.household_currency` (20) · Explore / Data & System · raw source lineage and bounded preview. `ID`, `uid`, `NAME`, `ISO`, `MAIN_ISO`, `IS_DEL`, `ORDER_SEQ`, `RATE`, `SYMBOL`, `INSERT_TYPE`, `SYMBOL_POSITION`, `IS_MAIN_CURRENCY`, `IS_SHOW`, `MODIFY_DATE`, `DECIMAL_POINT`, `isSynced`, `syncTime`, `syncVersion`, `__file_name__`, `__folder_path__`.
- `bronze.household_inoutcome` (37) · Explore / Data & System · raw source lineage and bounded preview. `AID`, `uid`, `assetUid`, `CARDDIVIDMONTH`, `ctgUid`, `toAssetUid`, `ZCONTENT`, `ZDATE`, `WDATE`, `wtime`, `paid`, `DO_TYPE`, `ZMONEY`, `txUidTrans`, `ZDATA`, `SMS_RDATE`, `IN_ZMONEY`, `ASSET_NIC`, `CATEGORY_NAME`, `cardDivideUid`, `CARD_DIVIDE_MONTH_STR`, `MARK`, `txUidFee`, `SMS_ORIGIN`, `SMS_PARSE_CONTENT`, `IS_DEL`, `UTIME`, `currencyUid`, `AMOUNT_ACCOUNT`, `lat`, `lng`, `gstd`, `isSynced`, `syncTime`, `syncVersion`, `__file_name__`, `__folder_path__`.
- `bronze.household_zcategory` (14) · Explore / Data & System · raw source lineage and bounded preview. `ID`, `C_IS_DEL`, `C_UTIME`, `uid`, `NAME`, `ORDERSEQ`, `TYPE`, `STATUS`, `pUid`, `isSynced`, `syncTime`, `syncVersion`, `__file_name__`, `__folder_path__`.
- `bronze.instrument_master` (13) · Explore / Data & System · raw source lineage and bounded preview. `ISIN`, `Sector`, `Industry`, `Benchmark_ID`, `Yahoo_Ticker`, `Tax_Instrument_Type`, `Tax_Instrument_Subtype`, `Country`, `Geo`, `Geo_Subtype`, `Ticker`, `__file_name__`, `__folder_path__`.
- `bronze.mf_market_data` (15) · Explore / Data & System · raw source lineage and bounded preview. `Scheme Name`, `AMC`, `Category`, `Sub-category`, `Folio No.`, `Source`, `Units`, `Invested Value`, `Current Value`, `Returns`, `XIRR`, `__file_name__`, `__folder_path__`, `Month Date`, `__file_category__`.
- `bronze.mf_transactions` (10) · Explore / Data & System · raw source lineage and bounded preview. `Scheme Name`, `Transaction Type`, `Units`, `NAV`, `Amount`, `Date`, `__file_name__`, `__folder_path__`, `Month Date`, `__file_category__`.
- `bronze.mutual_fund_instrument_mapping` (4) · Explore / Data & System · raw source lineage and bounded preview. `INSTRUMENT_NAME`, `ISIN`, `__file_name__`, `__folder_path__`.
- `bronze.opening_balances` (55) · Explore / Data & System · raw source lineage and bounded preview. `Z_PK`, `Z_ENT`, `Z_OPT`, `ZASSET_GROUP`, `ZASSET_ID`, `ZCATEGORY_ID`, `ZOPPOSITEAID`, `ZAID`, `ZCATEGORYID`, `ZCURRENCYID`, `ZFEE_ID`, `ZISDEL`, `ZISSYNCED`, `ZMARK`, `ZSYNCCHECK`, `ZSYNCVERSION`, `ZUTIME`, `ZDATE`, `ZAMOUNT`, `ZAMOUNTACCOUNT`, `ZAMOUNTSUB`, `ZSYNCTIME`, `ZASSET_NAME`, `ZASSET_NIC`, `ZCARDDIVIDID`, `ZCATEGORY_NAME`, `ZCONTENT`, `ZDO_TYPE`, `ZMONEY`, `ZASSETUID`, `ZCARDDIVIDEMONTH`, `ZCARDDIVIDEMONTHSTR`, `ZCARDDIVIDEUID`, `ZCARDTIMESTAMPSTR`, `ZCATEGORYUID`, `ZCURRENCY`, `ZCURRENCYUID`, `ZGSTD`, `ZLAT`, `ZLNG`, `ZMEMO`, `ZPAID`, `ZSMSORIGINE`, `ZSMSPARSECONTENTS`, `ZSMSRDATE`, `ZTOASSETUID`, `ZTXDATESTR`, `ZTXUIDFEE`, `ZTXUIDTRANS`, `ZUID`, `ZWTIME`, `ZZDATA1`, `ZZDATA2`, `__file_name__`, `__folder_path__`.
- `bronze.stock_market_data` (15) · Explore / Data & System · raw source lineage and bounded preview. `Stock name`, `ISIN`, `Quantity`, `Buy date`, `Buy price`, `Buy value`, `Closing date`, `Closing price`, `Closing value`, `Unrealised P&L`, `Remark`, `__file_name__`, `__folder_path__`, `Month Date`, `__file_category__`.
- `bronze.stock_transactions` (13) · Explore / Data & System · raw source lineage and bounded preview. `Stock name`, `Symbol`, `ISIN`, `Type`, `Quantity`, `Value`, `Exchange`, `Exchange Order Id`, `Execution date and time`, `Order status`, `__file_name__`, `__folder_path__`, `__file_category__`.
- `bronze.us_stock_prices` (11) · Explore / Data & System · raw source lineage and bounded preview. `Date`, `ISIN`, `yF_Ticker`, `Closing_Price_Local`, `Data_Provider`, `Extraction_Time`, `Requested_Start`, `Requested_End`, `Is_Closure_Gap`, `__file_name__`, `__folder_path__`.
- `bronze.us_stock_transactions` (18) · Explore / Data & System · raw source lineage and bounded preview. `Stock Name`, `ISIN`, `Stock Symbol`, `Yahoo Ticker`, `Order Date`, `Currency`, `Transaction Type`, `Order Type`, `Quantity`, `Price ($)`, `Order Amount ($)`, `Brokerage ($)`, `Exch Rate`, `Order Amount (INR)`, `Brokerage (INR)`, `__file_name__`, `__folder_path__`, `__file_category__`.

### Registered semantic metrics

Each group inherits its dataset's physical publication, route, grain, and evidence disposition from the schema inventory. The expression references the existing Core-column contract or its registered composition. Each ID carries its registered operation and unit. `latest` registry behavior is for Guided Analytics. The decision comparison rules above govern the chosen measurement basis. F indicates foundational and G indicates guided enrichment.

#### `cashflow_activity_summary` · Month

Published source `gold.cashflow_activity_summary`. Time field `MONTH_END_DATE`. Dataset dimensions `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `calculated_net_cashflow` F | `"Calculated_Net_Cashflow"` | flow / additive | base_currency | Sum of operating, investing, financing, and transfer cashflows. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `closing_cash_balance` F | `"Closing_Cash_Balance"` | registered latest | base_currency | Closing liquid cash balance at end of month (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `net_financing_cashflow` F | `"Net_Cashflow_Financing"` | flow / additive | base_currency | Monthly net financing inflows/repayments. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `net_internal_transfers` F | `"Net_Internal_Transfers"` | flow / additive | base_currency | Net cash movement between internal cash-pool accounts (not income/expense). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `net_investing_cashflow` F | `"Net_Cashflow_Investing"` | flow / additive | base_currency | Monthly net cash deployed into or redeemed from investments. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `net_operating_cashflow` F | `"Net_Cashflow_Operating"` | flow / additive | base_currency | Monthly operating cash inflows minus outflows. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `opening_cash_balance` F | `"Opening_Cash_Balance"` | registered latest | base_currency | Opening liquid cash balance at start of month (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `unreconciled_difference` F | `"Unreconciled_Difference"` | flow / additive | base_currency | Residual difference between actual cash change and calculated net cashflow. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |

#### `cashflow_efficiency_analytics` · Month

Published source `gold.cashflow_efficiency_analytics`. Time field `MONTH_END_DATE`. Dataset dimensions `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `active_income_dependency_pct` F | `"Active_Income_Dependency_Pct"` | registered latest | percent | Share of household income derived from active sources (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `debt_to_asset_ratio_pct` F | `"Debt_to_Asset_Ratio_Pct"` | registered latest | percent | Household liabilities relative to total market assets (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `expense_cash_total` F | `"Total_Cash_Expense"` | flow / additive | base_currency | Cash and card-settled household expenses summed across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `expense_core_share` F | `"Core_Expense_Share_Pct"` | registered latest | percent | Share of total expenses classified as Core essentials (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `expense_core_total` F | `"Core_Expense"` | flow / additive | base_currency | Essential core household expenses summed safely across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `expense_non_cash_total` F | `"Total_Non_Cash_Expense"` | flow / additive | base_currency | Non-cash amortizations and asset depreciations summed across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `expense_non_core_share` F | `"NonCore_Expense_Share_Pct"` | registered latest | percent | Share of total expenses classified as Non-Core lifestyle (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `expense_non_core_total` F | `"NonCore_Expense"` | flow / additive | base_currency | Discretionary and lifestyle expenses summed safely across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `expense_to_nw` F | `"Expense_to_NW_Ratio"` | registered latest | percent | Monthly expense relative to total market net worth (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `expense_trailing_3m_avg` F | `"Trailing_3M_Avg_Expense"` | registered latest | base_currency | 3-month rolling average monthly household spend (non-additive across months). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `income_active_share` F | `"Active_Income_Share_Pct"` | registered latest | percent | Latest share of total income derived from active work (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `income_active_total` F | `"Active_Income"` | flow / additive | base_currency | Active salary and earned income summed safely across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `income_cash_total` F | `"Total_Cash_Income"` | flow / additive | base_currency | Cash-realized household income summed safely across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `income_dividend_total` F | `"Dividend_Income"` | flow / additive | base_currency | Dividend income summed safely across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `income_interest_total` F | `"Interest_Income"` | flow / additive | base_currency | Interest income summed safely across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `income_non_cash_total` F | `"Total_Non_Cash_Income"` | flow / additive | base_currency | Non-cash income (EPF contributions, accrued PF interest) summed across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `income_passive_share` F | `"Passive_Income_Share_Pct"` | registered latest | percent | Latest share of total income derived from passive sources (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `income_passive_total` F | `"Passive_Income"` | flow / additive | base_currency | Passive dividend and interest income summed safely across months. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `income_trailing_3m_avg` F | `"Trailing_3M_Avg_Income"` | registered latest | base_currency | 3-month rolling average monthly income (non-additive across months). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `investment_rate_pct` F | `"Investment_Rate_Pct"` | registered latest | percent | Monthly capital deployment rate percentage (native/latest, non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `liquidity_ratio_months` F | `"Liquidity_Ratio_Months"` | registered latest | months | Liquid assets divided by trailing monthly core expenses (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `passive_coverage_ratio` F | `"Passive_Income_Core_Expense_Coverage_Ratio"` | registered latest | ratio | Ratio of passive income to core household expenses (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `savings_rate_pct` F | `"Savings_Rate_Pct"` | registered latest | percent | Monthly canonical savings rate percentage (native/latest, non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `yoy_nw_growth_pct` F | `"YoY_Net_Worth_Growth_Pct"` | registered latest | percent | Canonical nominal year-over-year net worth growth rate (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `yoy_nw_growth_real_pct` F | `"YoY_Net_Worth_Growth_Pct_Real"` | registered latest | percent | Canonical inflation-adjusted year-over-year net worth growth rate (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |

#### `cashflow_expense_breakdown` · Month-ExpenseCategory

Published source `gold.cashflow_expense_breakdown`. Time field `MONTH_END_DATE`. Dataset dimensions `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`, `CATEGORY_ID`, `CATEGORY_NAME`, `CATEGORY_GROUPS`, `Spend_Type`, `Is_Core_Expense`, `Is_Investment`, `Is_Discretionary`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `expense_bd_trailing_3m_avg` G | `"Trailing_3M_Avg_Spend"` | registered latest | base_currency | Trailing 3-month rolling average spend (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH, CATEGORY_ID, CATEGORY_NAME, CATEGORY_GROUPS, Spend_Type, Is_Core_Expense, Is_Investment, Is_Discretionary |
| `expense_breakdown_amount` F | `"Total_Monthly_Spend"` | flow / additive | base_currency | Monthly expense flow grouped by category/group/core classification. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH, CATEGORY_NAME, CATEGORY_GROUPS, Spend_Type, Is_Core_Expense |
| `expense_cash_spend` G | `"Cash_Spend"` | flow / additive | base_currency | Monthly cash-settled expense spend. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH, CATEGORY_ID, CATEGORY_NAME, CATEGORY_GROUPS, Spend_Type, Is_Core_Expense, Is_Investment, Is_Discretionary |
| `expense_cumulative_ytd` F | `"Cumulative_YTD_Spend"` | non-additive / unaggregated | base_currency | Cumulative fiscal year-to-date expense at category grain (non-additive). | YEAR_MONTH, CATEGORY_NAME, CATEGORY_GROUPS |
| `expense_non_cash_spend` G | `"Non_Cash_Spend"` | flow / additive | base_currency | Monthly non-cash expense spend. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH, CATEGORY_ID, CATEGORY_NAME, CATEGORY_GROUPS, Spend_Type, Is_Core_Expense, Is_Investment, Is_Discretionary |

#### `cashflow_income_breakdown` · Month-IncomeCategory

Published source `gold.cashflow_income_breakdown`. Time field `MONTH_END_DATE`. Dataset dimensions `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`, `CATEGORY_ID`, `CATEGORY_NAME`, `CATEGORY_GROUPS`, `Is_Active_Income`, `Is_Passive_Income`, `Is_Dividend_Income`, `Is_Interest_Income`, `Is_Non_Cash_Income`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `income_bd_trailing_3m_avg` G | `"Trailing_3M_Avg_Income"` | registered latest | base_currency | Trailing 3-month rolling average income (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH, CATEGORY_ID, CATEGORY_NAME, CATEGORY_GROUPS, Is_Active_Income, Is_Passive_Income, Is_Dividend_Income, Is_Interest_Income, Is_Non_Cash_Income |
| `income_breakdown_amount` F | `"Total_Monthly_Income"` | flow / additive | base_currency | Monthly income flow grouped by category/group/classification. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH, CATEGORY_NAME, CATEGORY_GROUPS, Is_Active_Income, Is_Passive_Income |
| `income_cumulative_ytd` F | `"Cumulative_YTD_Income"` | non-additive / unaggregated | base_currency | Cumulative fiscal year-to-date income at category grain (non-additive across months). | YEAR_MONTH, CATEGORY_NAME, CATEGORY_GROUPS |

#### `core_monthly_fact` · Month

Published source `gold.core_monthly_fact`. Time field `MONTH_END_DATE`. Dataset dimensions `MONTH_START_DATE`, `MONTH_END_DATE`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `asset_delta` F | `"Asset_Delta"` | flow / additive | base_currency | Monthly change in book asset balance. | MONTH_START_DATE, MONTH_END_DATE |
| `asset_market_delta` F | `"Asset_Market_Delta"` | flow / additive | base_currency | Monthly change in mark-to-market asset balance. | MONTH_START_DATE, MONTH_END_DATE |
| `attribution_residual` F | `"Attribution_Residual"` | flow / additive | base_currency | Unallocated residual reconciling Asset_Market_Delta = Net_Savings_Flow + Market_Return_Flow + Residual. | MONTH_START_DATE, MONTH_END_DATE |
| `closing_asset_pnl` F | `"Closing_Asset_PnL"` | registered latest | base_currency | Point-in-time price/asset P&L component (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `closing_forex_pnl` F | `"Closing_Forex_PnL"` | registered latest | base_currency | Point-in-time FX translation P&L component (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `closing_unrealized_pl` F | `"Closing_Unrealized_PL"` | registered latest | base_currency | Point-in-time cumulative unrealized gain/loss across portfolio (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `expense_inflation_adjusted_core` F | `"Inflation_Adjusted_Core_Expense"` | flow / additive | base_currency | Real inflation-adjusted core household expense from Gold core fact. | MONTH_START_DATE, MONTH_END_DATE |
| `expense_real_core_growth` F | `"Real_Core_Expense_Growth_Pct"` | registered latest | percent | Canonical real inflation-adjusted core expense growth rate (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `foreign_exposure_amount` F | `"Total_Foreign_Currency_Exposure"` | registered latest | base_currency | Point-in-time assets denominated in non-base currencies (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `foreign_exposure_pct` F | `"Foreign_Exposure_Pct"` | registered latest | percent | Share of gross wealth in foreign currencies (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `liquid_assets_book` F | `"Liquid_Assets"` | registered latest | base_currency | Point-in-time liquid book wealth balance (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `liquid_assets_market` F | `"Liquid_Assets_Market"` | registered latest | base_currency | Point-in-time liquid market wealth balance (non-additive across months). | MONTH_START_DATE, MONTH_END_DATE |
| `market_return_flow` F | `"Market_Return_Flow"` | flow / additive | base_currency | Monthly net-worth change attributable to market price and FX movement. | MONTH_START_DATE, MONTH_END_DATE |
| `net_cashflow_month` F | `"Net_Cashflow_Month"` | flow / additive | base_currency | Monthly net household savings flow (income minus expenses). | MONTH_START_DATE, MONTH_END_DATE |
| `net_savings_flow` F | `"Net_Savings_Flow"` | flow / additive | base_currency | Monthly net-worth change attributable to net household savings. | MONTH_START_DATE, MONTH_END_DATE |
| `net_worth_book` F | `"Total_Net_Worth"` | registered latest | base_currency | Point-in-time book net worth at month end (non-additive across months). | MONTH_START_DATE, MONTH_END_DATE |
| `net_worth_market` F | `"Total_Net_Worth_Market"` | registered latest | base_currency | Point-in-time mark-to-market net worth at month end (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `total_assets_book` F | `"Total_Assets"` | registered latest | base_currency | Point-in-time gross book assets at month end (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `total_assets_market` F | `"Total_Assets_Market"` | registered latest | base_currency | Point-in-time gross market assets at month end (non-additive). | MONTH_START_DATE, MONTH_END_DATE |
| `total_core_expense` F | `"Total_Core_Expense"` | flow / additive | base_currency | Essential recurring household expense classified by Core rules. | MONTH_START_DATE, MONTH_END_DATE |
| `total_expense` F | `"Total_Expense"` | flow / additive | base_currency | Total monthly household expense (core + non-core). | MONTH_START_DATE, MONTH_END_DATE |
| `total_income` F | `"Total_Income"` | flow / additive | base_currency | Total monthly cash + non-cash household income across canonical flows. | MONTH_START_DATE, MONTH_END_DATE |
| `total_liabilities` F | `"Total_Liabilities"` | registered latest | base_currency | Point-in-time total household liabilities at month end (non-additive). | MONTH_START_DATE, MONTH_END_DATE |

#### `forecast_budget_variance` · Month

Published source `gold.forecast_budget_variance`. Time field `MONTH_END_DATE`. Dataset dimensions `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `actual_core_expense` F | `"Actual_Core_Expense"` | flow / additive | base_currency | Canonical actual Core essential expenses against budget. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `actual_investment` F | `"Actual_Investment"` | flow / additive | base_currency | Canonical actual household investment funding against budget. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `actual_non_core_expense` F | `"Actual_NonCore_Expense"` | flow / additive | base_currency | Canonical actual Non-Core discretionary expenses against budget. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `budget_core_expense` F | `"Budget_Core_Expense_Target"` | flow / additive | base_currency | Canonical monthly budget target for Core essential expenses. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `budget_investment` F | `"Budget_Investment_Target"` | flow / additive | base_currency | Canonical monthly budget target for household investment funding. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `budget_non_core_expense` F | `"Budget_NonCore_Expense_Target"` | flow / additive | base_currency | Canonical monthly budget target for Non-Core discretionary expenses. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `budget_surplus_buffer` F | `"Budget_Surplus_Buffer"` | flow / additive | base_currency | Unallocated rule buffer available for discretionary spend or extra investment. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `emergency_fund_gap` F | `"Emergency_Fund_Gap"` | registered latest | base_currency | Point-in-time shortfall/surplus vs emergency fund target (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `emergency_fund_runway_months` F | `"Zero_Income_Runway_Months"` | registered latest | months | Months of core expense coverage from liquid emergency funds (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |

#### `investment_by_class` · Date-Class

Published source `gold.investment_by_class`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`, `INSTRUMENT_CLASS`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `inv_class_absolute_return` G | `"Absolute_Return"` | registered latest | percent | Cumulative return over cost basis in investment_by_class (non-additive). | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_active_return` G | `"Active_Return"` | registered latest | percent | Portfolio XIRR minus Benchmark XIRR in investment_by_class (non-additive). | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_after_tax_xirr` G | `"After_Tax_XIRR"` | registered latest | percent | After-tax annualized XIRR in investment_by_class (non-additive). | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_asset_pnl` G | `"Asset_PnL"` | flow / additive | base_currency | Price-driven asset P&L excluding FX in investment_by_class. | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_bm_xirr` G | `"BM_XIRR"` | registered latest | percent | Benchmark annualized XIRR in investment_by_class (non-additive). | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_current_value` G | `"Total_Current_Value"` | flow / additive | base_currency | Market valuation in investment_by_class (additive within a closing date). | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_forex_pnl` G | `"Forex_PnL"` | flow / additive | base_currency | FX translation P&L contribution in investment_by_class. | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_fy_realized_net_pnl` G | `"FY_Realized_Net_PnL"` | flow / additive | base_currency | Financial-year net realized P&L in investment_by_class. | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_invested_value` G | `"Total_Invested_Value"` | flow / additive | base_currency | Cost basis invested in investment_by_class (additive within a closing date). | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_max_drawdown` G | `"Max_Drawdown"` | registered latest | percent | Peak-to-trough drawdown in investment_by_class (non-additive). | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_unrealized_pl` G | `"Unrealized_PL"` | flow / additive | base_currency | Total unrealized profit/loss in investment_by_class. | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_weight` G | `"Weight"` | registered latest | percent | Share of total portfolio market value in investment_by_class (non-additive). | Closing_Date, INSTRUMENT_CLASS |
| `inv_class_xirr` G | `"XIRR"` | registered latest | percent | Canonical annualized XIRR in investment_by_class (non-additive). | Closing_Date, INSTRUMENT_CLASS |

#### `investment_by_country` · Date-Country

Published source `gold.investment_by_country`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`, `COUNTRY`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `inv_country_absolute_return` G | `"Absolute_Return"` | registered latest | percent | Cumulative return over cost basis in investment_by_country (non-additive). | Closing_Date, COUNTRY |
| `inv_country_active_return` G | `"Active_Return"` | registered latest | percent | Portfolio XIRR minus Benchmark XIRR in investment_by_country (non-additive). | Closing_Date, COUNTRY |
| `inv_country_after_tax_xirr` G | `"After_Tax_XIRR"` | registered latest | percent | After-tax annualized XIRR in investment_by_country (non-additive). | Closing_Date, COUNTRY |
| `inv_country_asset_pnl` G | `"Asset_PnL"` | flow / additive | base_currency | Price-driven asset P&L excluding FX in investment_by_country. | Closing_Date, COUNTRY |
| `inv_country_bm_xirr` G | `"BM_XIRR"` | registered latest | percent | Benchmark annualized XIRR in investment_by_country (non-additive). | Closing_Date, COUNTRY |
| `inv_country_current_value` G | `"Total_Current_Value"` | flow / additive | base_currency | Market valuation in investment_by_country (additive within a closing date). | Closing_Date, COUNTRY |
| `inv_country_forex_pnl` G | `"Forex_PnL"` | flow / additive | base_currency | FX translation P&L contribution in investment_by_country. | Closing_Date, COUNTRY |
| `inv_country_fx_xirr_impact` G | `"FX_XIRR_Impact"` | registered latest | percent | FX impact on annualized XIRR in investment_by_country (non-additive). | Closing_Date, COUNTRY |
| `inv_country_fy_realized_net_pnl` G | `"FY_Realized_Net_PnL"` | flow / additive | base_currency | Financial-year net realized P&L in investment_by_country. | Closing_Date, COUNTRY |
| `inv_country_invested_value` G | `"Total_Invested_Value"` | flow / additive | base_currency | Cost basis invested in investment_by_country (additive within a closing date). | Closing_Date, COUNTRY |
| `inv_country_max_drawdown` G | `"Max_Drawdown"` | registered latest | percent | Peak-to-trough drawdown in investment_by_country (non-additive). | Closing_Date, COUNTRY |
| `inv_country_unrealized_pl` G | `"Unrealized_PL"` | flow / additive | base_currency | Total unrealized profit/loss in investment_by_country. | Closing_Date, COUNTRY |
| `inv_country_weight` G | `"Weight"` | registered latest | percent | Share of total portfolio market value in investment_by_country (non-additive). | Closing_Date, COUNTRY |
| `inv_country_xirr` G | `"XIRR"` | registered latest | percent | Canonical annualized XIRR in investment_by_country (non-additive). | Closing_Date, COUNTRY |
| `inv_country_xirr_local` G | `"XIRR_Local"` | registered latest | percent | Local-currency XIRR in investment_by_country (non-additive). | Closing_Date, COUNTRY |

#### `investment_by_currency` · Date-Currency

Published source `gold.investment_by_currency`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`, `CURRENCY_ID`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `inv_currency_absolute_return` G | `"Absolute_Return"` | registered latest | percent | Cumulative return over cost basis in investment_by_currency (non-additive). | Closing_Date, CURRENCY_ID |
| `inv_currency_active_return` G | `"Active_Return"` | registered latest | percent | Portfolio XIRR minus Benchmark XIRR in investment_by_currency (non-additive). | Closing_Date, CURRENCY_ID |
| `inv_currency_after_tax_xirr` G | `"After_Tax_XIRR"` | registered latest | percent | After-tax annualized XIRR in investment_by_currency (non-additive). | Closing_Date, CURRENCY_ID |
| `inv_currency_asset_pnl` G | `"Asset_PnL"` | flow / additive | base_currency | Price-driven asset P&L excluding FX in investment_by_currency. | Closing_Date, CURRENCY_ID |
| `inv_currency_bm_xirr` G | `"BM_XIRR"` | registered latest | percent | Benchmark annualized XIRR in investment_by_currency (non-additive). | Closing_Date, CURRENCY_ID |
| `inv_currency_current_value` G | `"Total_Current_Value"` | flow / additive | base_currency | Market valuation in investment_by_currency (additive within a closing date). | Closing_Date, CURRENCY_ID |
| `inv_currency_forex_pnl` G | `"Forex_PnL"` | flow / additive | base_currency | FX translation P&L contribution in investment_by_currency. | Closing_Date, CURRENCY_ID |
| `inv_currency_fx_xirr_impact` G | `"FX_XIRR_Impact"` | registered latest | percent | FX impact on annualized XIRR in investment_by_currency (non-additive). | Closing_Date, CURRENCY_ID |
| `inv_currency_fy_realized_net_pnl` G | `"FY_Realized_Net_PnL"` | flow / additive | base_currency | Financial-year net realized P&L in investment_by_currency. | Closing_Date, CURRENCY_ID |
| `inv_currency_invested_value` G | `"Total_Invested_Value"` | flow / additive | base_currency | Cost basis invested in investment_by_currency (additive within a closing date). | Closing_Date, CURRENCY_ID |
| `inv_currency_max_drawdown` G | `"Max_Drawdown"` | registered latest | percent | Peak-to-trough drawdown in investment_by_currency (non-additive). | Closing_Date, CURRENCY_ID |
| `inv_currency_unrealized_pl` G | `"Unrealized_PL"` | flow / additive | base_currency | Total unrealized profit/loss in investment_by_currency. | Closing_Date, CURRENCY_ID |
| `inv_currency_weight` G | `"Weight"` | registered latest | percent | Share of total portfolio market value in investment_by_currency (non-additive). | Closing_Date, CURRENCY_ID |
| `inv_currency_xirr` G | `"XIRR"` | registered latest | percent | Canonical annualized XIRR in investment_by_currency (non-additive). | Closing_Date, CURRENCY_ID |
| `inv_currency_xirr_local` G | `"XIRR_Local"` | registered latest | percent | Local-currency XIRR in investment_by_currency (non-additive). | Closing_Date, CURRENCY_ID |

#### `investment_by_geo` · Date-Geo

Published source `gold.investment_by_geo`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`, `GEO`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `inv_geo_absolute_return` G | `"Absolute_Return"` | registered latest | percent | Cumulative return over cost basis in investment_by_geo (non-additive). | Closing_Date, GEO |
| `inv_geo_active_return` G | `"Active_Return"` | registered latest | percent | Portfolio XIRR minus Benchmark XIRR in investment_by_geo (non-additive). | Closing_Date, GEO |
| `inv_geo_after_tax_xirr` G | `"After_Tax_XIRR"` | registered latest | percent | After-tax annualized XIRR in investment_by_geo (non-additive). | Closing_Date, GEO |
| `inv_geo_asset_pnl` G | `"Asset_PnL"` | flow / additive | base_currency | Price-driven asset P&L excluding FX in investment_by_geo. | Closing_Date, GEO |
| `inv_geo_bm_xirr` G | `"BM_XIRR"` | registered latest | percent | Benchmark annualized XIRR in investment_by_geo (non-additive). | Closing_Date, GEO |
| `inv_geo_current_value` G | `"Total_Current_Value"` | flow / additive | base_currency | Market valuation in investment_by_geo (additive within a closing date). | Closing_Date, GEO |
| `inv_geo_forex_pnl` G | `"Forex_PnL"` | flow / additive | base_currency | FX translation P&L contribution in investment_by_geo. | Closing_Date, GEO |
| `inv_geo_fy_realized_net_pnl` G | `"FY_Realized_Net_PnL"` | flow / additive | base_currency | Financial-year net realized P&L in investment_by_geo. | Closing_Date, GEO |
| `inv_geo_invested_value` G | `"Total_Invested_Value"` | flow / additive | base_currency | Cost basis invested in investment_by_geo (additive within a closing date). | Closing_Date, GEO |
| `inv_geo_max_drawdown` G | `"Max_Drawdown"` | registered latest | percent | Peak-to-trough drawdown in investment_by_geo (non-additive). | Closing_Date, GEO |
| `inv_geo_unrealized_pl` G | `"Unrealized_PL"` | flow / additive | base_currency | Total unrealized profit/loss in investment_by_geo. | Closing_Date, GEO |
| `inv_geo_weight` G | `"Weight"` | registered latest | percent | Share of total portfolio market value in investment_by_geo (non-additive). | Closing_Date, GEO |
| `inv_geo_xirr` G | `"XIRR"` | registered latest | percent | Canonical annualized XIRR in investment_by_geo (non-additive). | Closing_Date, GEO |

#### `investment_by_industry` · Date-Industry

Published source `gold.investment_by_industry`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`, `INDUSTRY`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `inv_industry_absolute_return` G | `"Absolute_Return"` | registered latest | percent | Cumulative return over cost basis in investment_by_industry (non-additive). | Closing_Date, INDUSTRY |
| `inv_industry_active_return` G | `"Active_Return"` | registered latest | percent | Portfolio XIRR minus Benchmark XIRR in investment_by_industry (non-additive). | Closing_Date, INDUSTRY |
| `inv_industry_after_tax_xirr` G | `"After_Tax_XIRR"` | registered latest | percent | After-tax annualized XIRR in investment_by_industry (non-additive). | Closing_Date, INDUSTRY |
| `inv_industry_asset_pnl` G | `"Asset_PnL"` | flow / additive | base_currency | Price-driven asset P&L excluding FX in investment_by_industry. | Closing_Date, INDUSTRY |
| `inv_industry_bm_xirr` G | `"BM_XIRR"` | registered latest | percent | Benchmark annualized XIRR in investment_by_industry (non-additive). | Closing_Date, INDUSTRY |
| `inv_industry_current_value` G | `"Total_Current_Value"` | flow / additive | base_currency | Market valuation in investment_by_industry (additive within a closing date). | Closing_Date, INDUSTRY |
| `inv_industry_forex_pnl` G | `"Forex_PnL"` | flow / additive | base_currency | FX translation P&L contribution in investment_by_industry. | Closing_Date, INDUSTRY |
| `inv_industry_fy_realized_net_pnl` G | `"FY_Realized_Net_PnL"` | flow / additive | base_currency | Financial-year net realized P&L in investment_by_industry. | Closing_Date, INDUSTRY |
| `inv_industry_invested_value` G | `"Total_Invested_Value"` | flow / additive | base_currency | Cost basis invested in investment_by_industry (additive within a closing date). | Closing_Date, INDUSTRY |
| `inv_industry_max_drawdown` G | `"Max_Drawdown"` | registered latest | percent | Peak-to-trough drawdown in investment_by_industry (non-additive). | Closing_Date, INDUSTRY |
| `inv_industry_unrealized_pl` G | `"Unrealized_PL"` | flow / additive | base_currency | Total unrealized profit/loss in investment_by_industry. | Closing_Date, INDUSTRY |
| `inv_industry_weight` G | `"Weight"` | registered latest | percent | Share of total portfolio market value in investment_by_industry (non-additive). | Closing_Date, INDUSTRY |
| `inv_industry_xirr` G | `"XIRR"` | registered latest | percent | Canonical annualized XIRR in investment_by_industry (non-additive). | Closing_Date, INDUSTRY |

#### `investment_by_instrument_type` · Date-Type

Published source `gold.investment_by_instrument_type`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`, `INSTRUMENT_TYPE`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `inv_type_absolute_return` G | `"Absolute_Return"` | registered latest | percent | Cumulative return over cost basis in investment_by_instrument_type (non-additive). | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_active_return` G | `"Active_Return"` | registered latest | percent | Portfolio XIRR minus Benchmark XIRR in investment_by_instrument_type (non-additive). | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_after_tax_xirr` G | `"After_Tax_XIRR"` | registered latest | percent | After-tax annualized XIRR in investment_by_instrument_type (non-additive). | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_asset_pnl` G | `"Asset_PnL"` | flow / additive | base_currency | Price-driven asset P&L excluding FX in investment_by_instrument_type. | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_bm_xirr` G | `"BM_XIRR"` | registered latest | percent | Benchmark annualized XIRR in investment_by_instrument_type (non-additive). | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_current_value` G | `"Total_Current_Value"` | flow / additive | base_currency | Market valuation in investment_by_instrument_type (additive within a closing date). | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_forex_pnl` G | `"Forex_PnL"` | flow / additive | base_currency | FX translation P&L contribution in investment_by_instrument_type. | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_fy_realized_net_pnl` G | `"FY_Realized_Net_PnL"` | flow / additive | base_currency | Financial-year net realized P&L in investment_by_instrument_type. | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_invested_value` G | `"Total_Invested_Value"` | flow / additive | base_currency | Cost basis invested in investment_by_instrument_type (additive within a closing date). | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_max_drawdown` G | `"Max_Drawdown"` | registered latest | percent | Peak-to-trough drawdown in investment_by_instrument_type (non-additive). | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_unrealized_pl` G | `"Unrealized_PL"` | flow / additive | base_currency | Total unrealized profit/loss in investment_by_instrument_type. | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_weight` G | `"Weight"` | registered latest | percent | Share of total portfolio market value in investment_by_instrument_type (non-additive). | Closing_Date, INSTRUMENT_TYPE |
| `inv_type_xirr` G | `"XIRR"` | registered latest | percent | Canonical annualized XIRR in investment_by_instrument_type (non-additive). | Closing_Date, INSTRUMENT_TYPE |

#### `investment_by_isin` · Date-ISIN

Published source `gold.investment_by_isin`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`, `ISIN`, `CURRENCY_ID`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `inv_isin_absolute_return` G | `"Absolute_Return"` | registered latest | percent | Cumulative return over cost basis in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_active_return` G | `"Active_Return"` | registered latest | percent | Portfolio XIRR minus Benchmark XIRR in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_after_tax_xirr` G | `"After_Tax_XIRR"` | registered latest | percent | After-tax annualized XIRR in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_asset_pnl` G | `"Asset_PnL"` | flow / additive | base_currency | Price-driven asset P&L excluding FX in investment_by_isin. | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_bm_xirr` G | `"BM_XIRR"` | registered latest | percent | Benchmark annualized XIRR in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_cagr` G | `"CAGR"` | registered latest | percent | Compound annual growth rate in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_current_value` G | `"Total_Current_Value"` | flow / additive | base_currency | Market valuation in investment_by_isin (additive within a closing date). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_forex_pnl` G | `"Forex_PnL"` | flow / additive | base_currency | FX translation P&L contribution in investment_by_isin. | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_fx_xirr_impact` G | `"FX_XIRR_Impact"` | registered latest | percent | FX impact on annualized XIRR in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_fy_realized_net_pnl` G | `"FY_Realized_Net_PnL"` | flow / additive | base_currency | Financial-year net realized P&L in investment_by_isin. | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_invested_value` G | `"Total_Invested_Value"` | flow / additive | base_currency | Cost basis invested in investment_by_isin (additive within a closing date). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_max_drawdown` G | `"Max_Drawdown"` | registered latest | percent | Peak-to-trough drawdown in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_unrealized_pl` G | `"Unrealized_PL"` | flow / additive | base_currency | Total unrealized profit/loss in investment_by_isin. | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_weight` G | `"Weight"` | registered latest | percent | Share of total portfolio market value in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_xirr` G | `"XIRR"` | registered latest | percent | Canonical annualized XIRR in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |
| `inv_isin_xirr_local` G | `"XIRR_Local"` | registered latest | percent | Local-currency XIRR in investment_by_isin (non-additive). | Closing_Date, ISIN, CURRENCY_ID |

#### `investment_by_portfolio` · Date

Published source `gold.investment_by_portfolio`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `portfolio_active_return` F | `"Active_Return"` | non-additive / unaggregated | percent | Portfolio XIRR minus benchmark XIRR (strictly non-additive). | Closing_Date |
| `portfolio_bm_xirr` F | `"BM_XIRR"` | non-additive / unaggregated | percent | Native money-weighted benchmark annualized return (strictly non-additive). | Closing_Date |
| `portfolio_cagr` F | `"CAGR"` | registered latest | percent | Canonical compound annual growth rate (non-additive). | Closing_Date |
| `portfolio_current_value` F | `"Total_Current_Value"` | registered latest | base_currency | Total portfolio mark-to-market value at closing date (non-additive across dates). | Closing_Date |
| `portfolio_effective_holdings` F | `"Effective_Holdings_Count"` | registered latest | count | Effective equal-weighted holdings equivalent derived from HHI (non-additive). | Closing_Date |
| `portfolio_forex_contribution_pct` F | `"Forex_Contribution_Pct"` | registered latest | percent | Share of portfolio return attributable to FX translation (non-additive). | Closing_Date |
| `portfolio_hhi_score` F | `"HHI_Score"` | registered latest | index | Herfindahl-Hirschman portfolio concentration index (non-additive). | Closing_Date |
| `portfolio_invested_value` F | `"Total_Invested_Value"` | registered latest | base_currency | Total open-lot cost basis at closing date (non-additive across dates). | Closing_Date |
| `portfolio_max_drawdown` F | `"Max_Drawdown"` | registered latest | percent | Maximum historical portfolio drawdown (non-additive). | Closing_Date |
| `portfolio_top10_weight` F | `"Top10_Holdings_Weight"` | registered latest | percent | Combined portfolio weight of top 10 holdings (non-additive). | Closing_Date |
| `portfolio_top1_weight` F | `"Top1_Holdings_Weight"` | registered latest | percent | Portfolio weight of the largest single holding (non-additive). | Closing_Date |
| `portfolio_top5_weight` F | `"Top5_Holdings_Weight"` | registered latest | percent | Combined portfolio weight of top 5 holdings (non-additive). | Closing_Date |
| `portfolio_unrealized_pl` F | `"Unrealized_PL"` | registered latest | base_currency | Point-in-time portfolio unrealized gain/loss (non-additive). | Closing_Date |
| `portfolio_xirr` F | `"XIRR"` | non-additive / unaggregated | percent | Native money-weighted annualized portfolio XIRR (strictly non-additive). | Closing_Date |
| `total_current_value` F | `"Total_Current_Value"` | registered latest | base_currency | Point-in-time total mark-to-market portfolio value (non-additive). | Closing_Date |
| `total_invested_value` F | `"Total_Invested_Value"` | registered latest | base_currency | Point-in-time total invested cost basis across portfolio (non-additive). | Closing_Date |

#### `investment_by_sector` · Date-Sector

Published source `gold.investment_by_sector`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`, `SECTOR`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `inv_sector_absolute_return` G | `"Absolute_Return"` | registered latest | percent | Cumulative return over cost basis in investment_by_sector (non-additive). | Closing_Date, SECTOR |
| `inv_sector_active_return` G | `"Active_Return"` | registered latest | percent | Portfolio XIRR minus Benchmark XIRR in investment_by_sector (non-additive). | Closing_Date, SECTOR |
| `inv_sector_after_tax_xirr` G | `"After_Tax_XIRR"` | registered latest | percent | After-tax annualized XIRR in investment_by_sector (non-additive). | Closing_Date, SECTOR |
| `inv_sector_asset_pnl` G | `"Asset_PnL"` | flow / additive | base_currency | Price-driven asset P&L excluding FX in investment_by_sector. | Closing_Date, SECTOR |
| `inv_sector_bm_xirr` G | `"BM_XIRR"` | registered latest | percent | Benchmark annualized XIRR in investment_by_sector (non-additive). | Closing_Date, SECTOR |
| `inv_sector_current_value` G | `"Total_Current_Value"` | flow / additive | base_currency | Market valuation in investment_by_sector (additive within a closing date). | Closing_Date, SECTOR |
| `inv_sector_forex_pnl` G | `"Forex_PnL"` | flow / additive | base_currency | FX translation P&L contribution in investment_by_sector. | Closing_Date, SECTOR |
| `inv_sector_fy_realized_net_pnl` G | `"FY_Realized_Net_PnL"` | flow / additive | base_currency | Financial-year net realized P&L in investment_by_sector. | Closing_Date, SECTOR |
| `inv_sector_invested_value` G | `"Total_Invested_Value"` | flow / additive | base_currency | Cost basis invested in investment_by_sector (additive within a closing date). | Closing_Date, SECTOR |
| `inv_sector_max_drawdown` G | `"Max_Drawdown"` | registered latest | percent | Peak-to-trough drawdown in investment_by_sector (non-additive). | Closing_Date, SECTOR |
| `inv_sector_unrealized_pl` G | `"Unrealized_PL"` | flow / additive | base_currency | Total unrealized profit/loss in investment_by_sector. | Closing_Date, SECTOR |
| `inv_sector_weight` G | `"Weight"` | registered latest | percent | Share of total portfolio market value in investment_by_sector (non-additive). | Closing_Date, SECTOR |
| `inv_sector_xirr` G | `"XIRR"` | registered latest | percent | Canonical annualized XIRR in investment_by_sector (non-additive). | Closing_Date, SECTOR |

#### `investment_by_subtype` · Date-Subtype

Published source `gold.investment_by_subtype`. Time field `Closing_Date`. Dataset dimensions `Closing_Date`, `INSTRUMENT_SUBTYPE`, `INSTRUMENT_CLASS`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `inv_subtype_absolute_return` G | `"Absolute_Return"` | registered latest | percent | Cumulative return over cost basis in investment_by_subtype (non-additive). | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_active_return` G | `"Active_Return"` | registered latest | percent | Portfolio XIRR minus Benchmark XIRR in investment_by_subtype (non-additive). | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_after_tax_xirr` G | `"After_Tax_XIRR"` | registered latest | percent | After-tax annualized XIRR in investment_by_subtype (non-additive). | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_asset_pnl` G | `"Asset_PnL"` | flow / additive | base_currency | Price-driven asset P&L excluding FX in investment_by_subtype. | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_bm_xirr` G | `"BM_XIRR"` | registered latest | percent | Benchmark annualized XIRR in investment_by_subtype (non-additive). | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_current_value` G | `"Total_Current_Value"` | flow / additive | base_currency | Market valuation in investment_by_subtype (additive within a closing date). | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_forex_pnl` G | `"Forex_PnL"` | flow / additive | base_currency | FX translation P&L contribution in investment_by_subtype. | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_fy_realized_net_pnl` G | `"FY_Realized_Net_PnL"` | flow / additive | base_currency | Financial-year net realized P&L in investment_by_subtype. | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_invested_value` G | `"Total_Invested_Value"` | flow / additive | base_currency | Cost basis invested in investment_by_subtype (additive within a closing date). | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_max_drawdown` G | `"Max_Drawdown"` | registered latest | percent | Peak-to-trough drawdown in investment_by_subtype (non-additive). | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_unrealized_pl` G | `"Unrealized_PL"` | flow / additive | base_currency | Total unrealized profit/loss in investment_by_subtype. | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_weight` G | `"Weight"` | registered latest | percent | Share of total portfolio market value in investment_by_subtype (non-additive). | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |
| `inv_subtype_xirr` G | `"XIRR"` | registered latest | percent | Canonical annualized XIRR in investment_by_subtype (non-additive). | Closing_Date, INSTRUMENT_SUBTYPE, INSTRUMENT_CLASS |

#### `investment_portfolio_summary` · Month-ISIN

Published source `gold.investment_portfolio_summary`. Time field `Max_Closing_Date`. Dataset dimensions `MONTH_START_DATE`, `Max_Closing_Date`, `ISIN`, `CURRENCY_ID`, `INSTRUMENT_NAME`, `INSTRUMENT_CLASS`, `INSTRUMENT_TYPE`, `INSTRUMENT_SUBTYPE`, `SECTOR`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `ips_active_return` G | `"ISIN_Active_Return"` | registered latest | percent | ISIN XIRR minus benchmark XIRR (non-additive). | MONTH_START_DATE, Max_Closing_Date, ISIN, CURRENCY_ID, INSTRUMENT_NAME, INSTRUMENT_CLASS, INSTRUMENT_TYPE, INSTRUMENT_SUBTYPE, SECTOR |
| `ips_book_value` G | `"ISIN_Book_Value"` | flow / additive | base_currency | Monthly ISIN cost basis / book value. | MONTH_START_DATE, Max_Closing_Date, ISIN, CURRENCY_ID, INSTRUMENT_NAME, INSTRUMENT_CLASS, INSTRUMENT_TYPE, INSTRUMENT_SUBTYPE, SECTOR |
| `ips_class_drift` G | `"Class_Drift"` | registered latest | percent | Asset class weight minus target allocation weight (non-additive). | MONTH_START_DATE, Max_Closing_Date, ISIN, CURRENCY_ID, INSTRUMENT_NAME, INSTRUMENT_CLASS, INSTRUMENT_TYPE, INSTRUMENT_SUBTYPE, SECTOR |
| `ips_harvestable_loss` G | `"ISIN_Harvestable_Loss"` | flow / additive | base_currency | Tax-loss harvesting eligible unrealized loss. | MONTH_START_DATE, Max_Closing_Date, ISIN, CURRENCY_ID, INSTRUMENT_NAME, INSTRUMENT_CLASS, INSTRUMENT_TYPE, INSTRUMENT_SUBTYPE, SECTOR |
| `ips_market_value` G | `"ISIN_Market_Value"` | flow / additive | base_currency | Monthly ISIN market value (additive across ISINs within a month). | MONTH_START_DATE, Max_Closing_Date, ISIN, CURRENCY_ID, INSTRUMENT_NAME, INSTRUMENT_CLASS, INSTRUMENT_TYPE, INSTRUMENT_SUBTYPE, SECTOR |
| `ips_unrealized_pnl` G | `"ISIN_Unrealized_PnL"` | flow / additive | base_currency | Monthly ISIN unrealized profit or loss. | MONTH_START_DATE, Max_Closing_Date, ISIN, CURRENCY_ID, INSTRUMENT_NAME, INSTRUMENT_CLASS, INSTRUMENT_TYPE, INSTRUMENT_SUBTYPE, SECTOR |
| `isin_weight` F | `"ISIN_Weight"` | non-additive / unaggregated | percent | Native weight of an ISIN inside portfolio at month close (non-summable). | MONTH_START_DATE, ISIN, INSTRUMENT_CLASS, SECTOR |

#### `silver_fact_expense_transactions` · Transaction

Published source `silver.fact_expense_transactions`. Time field `DATE`. Dataset dimensions `DATE`, `TIME`, `CATEGORY_ID`, `ASSET_ID`, `CURRENCY_ID`, `TRANSFER_UID`, `PAID`, `DESCRIPTION`, `Is_Core_Expense`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `silver_expense_base_amount` G | `"BASE_AMOUNT"` | flow / additive | base_currency | Canonical Silver expense transaction base amount. | DATE, TIME, CATEGORY_ID, ASSET_ID, CURRENCY_ID, TRANSFER_UID, PAID, DESCRIPTION, Is_Core_Expense |

#### `silver_fact_income_transactions` · Transaction

Published source `silver.fact_income_transactions`. Time field `DATE`. Dataset dimensions `DATE`, `TIME`, `CATEGORY_ID`, `ASSET_ID`, `CURRENCY_ID`, `TRANSFER_UID`, `PAID`, `DESCRIPTION`, `Is_Active_Income`, `Is_Dividend_Income`, `Is_Interest_Income`, `Is_Non_Cash_Income`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `silver_income_base_amount` G | `"BASE_AMOUNT"` | flow / additive | base_currency | Canonical Silver income transaction base amount. | DATE, TIME, CATEGORY_ID, ASSET_ID, CURRENCY_ID, TRANSFER_UID, PAID, DESCRIPTION, Is_Active_Income, Is_Dividend_Income, Is_Interest_Income, Is_Non_Cash_Income |

#### `silver_fact_opening_balances` · Balance

Published source `silver.fact_opening_balances`. Time field `ZTXDATESTR`. Dataset dimensions `ZASSETUID`, `ZTXDATESTR`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `silver_opening_balance_amount` G | `"ZAMOUNTACCOUNT"` | registered latest | account_currency | Account opening balance in account currency (non-additive across currencies). | ZASSETUID, ZTXDATESTR |

#### `silver_fact_transfer_transactions` · Transaction

Published source `silver.fact_transfer_transactions`. Time field `ADJUSTED_DATE_FOR_ANALYSIS`. Dataset dimensions `DATE`, `TIME`, `ADJUSTED_DATE_FOR_ANALYSIS`, `ASSET_ID`, `TO_ASSET_ID`, `TRANSFER_UID`, `TRANSFER_TYPE`, `TRANSACTION_TYPE`, `CURRENCY_ID`, `PAID`, `DESCRIPTION`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `silver_transfer_base_amount` G | `"BASE_AMOUNT"` | flow / additive | base_currency | Canonical Silver transfer transaction base amount. | DATE, TIME, ADJUSTED_DATE_FOR_ANALYSIS, ASSET_ID, TO_ASSET_ID, TRANSFER_UID, TRANSFER_TYPE, TRANSACTION_TYPE, CURRENCY_ID, PAID, DESCRIPTION |

#### `tax_financial_year_summary` · FY

Published source `gold.tax_financial_year_summary`. Time field `FY`. Dataset dimensions `FY`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `tax_credits` G | `"Total_Tax_Credits"` | flow / additive | base_currency | Total tax credits recorded in the financial year. | FY |
| `tax_est_investment_tax` G | `"Total_Estimated_Investment_Tax"` | flow / additive | base_currency | Estimated tax on realized investment disposals. | FY |
| `tax_est_ledger_tax` G | `"Total_Estimated_Ledger_Tax"` | flow / additive | base_currency | Estimated tax on ledger income streams. | FY |
| `tax_indicative_harvest_savings` G | `"Indicative_Harvestable_Tax_Savings"` | registered latest | base_currency | Point-in-time indicative tax savings from harvestable losses (non-additive). | FY |
| `tax_indicative_net_exposure` F | `"Indicative_Net_Tax_Exposure"` | flow / additive | INR | Indicative net tax exposure summed safely across selected FY grain. | FY |
| `tax_indicative_unrealized_liability` G | `"Indicative_Unrealized_Tax_Liability"` | registered latest | base_currency | Point-in-time indicative tax on unrealized gains (non-additive). | FY |
| `tax_investment_gain_loss` G | `"Total_Investment_Gain_Loss"` | flow / additive | base_currency | Total realized investment gain/loss in the financial year. | FY |
| `tax_ledger_income` G | `"Total_Ledger_Income"` | flow / additive | base_currency | Total taxable ledger income in the financial year. | FY |

#### `wealth_asset_breakdown` · Month-Asset

Published source `gold.wealth_asset_breakdown`. Time field `MONTH_END_DATE`. Dataset dimensions `MONTH_START_DATE`, `MONTH_END_DATE`, `ASSET_SUBCATEGORY_ID`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `asset_closing_balance_book` G | `"Closing_Balance"` | registered latest | base_currency | Point-in-time asset book balance (non-additive across months). | MONTH_START_DATE, MONTH_END_DATE, ASSET_SUBCATEGORY_ID |
| `asset_closing_balance_market` F | `"Closing_Balance_Market"` | registered latest | base_currency | Point-in-time market balance per asset subcategory at month end. | MONTH_START_DATE, MONTH_END_DATE, ASSET_SUBCATEGORY_ID |
| `asset_expense_outflow` G | `"Expense_Outflow"` | flow / additive | base_currency | Monthly expense outflow debited from the asset. | MONTH_START_DATE, MONTH_END_DATE, ASSET_SUBCATEGORY_ID |
| `asset_income_inflow` G | `"Income_Inflow"` | flow / additive | base_currency | Monthly income inflow credited to the asset. | MONTH_START_DATE, MONTH_END_DATE, ASSET_SUBCATEGORY_ID |
| `asset_liquid_market` G | `"Liquid_Assets_Market"` | registered latest | base_currency | Point-in-time liquid asset market balance (non-additive across months). | MONTH_START_DATE, MONTH_END_DATE, ASSET_SUBCATEGORY_ID |
| `asset_net_cashflow_month` G | `"Net_Cashflow_Month"` | flow / additive | base_currency | Monthly net cashflow for the asset. | MONTH_START_DATE, MONTH_END_DATE, ASSET_SUBCATEGORY_ID |
| `asset_organic_growth` G | `"Organic_Growth_Value"` | flow / additive | base_currency | Monthly organic balance growth excluding transfers. | MONTH_START_DATE, MONTH_END_DATE, ASSET_SUBCATEGORY_ID |

#### `wealth_fire_analytics` · Month

Published source `gold.wealth_fire_analytics`. Time field `MONTH_END_DATE`. Dataset dimensions `MONTH_START_DATE`, `MONTH_END_DATE`, `YEAR_MONTH`.

| ID | Source expression | Aggregation | Unit | Registry meaning | Allowed dimensions |
|---|---|---|---|---|---|
| `fire_coast_today` F | `"Coast_FI_Today"` | registered latest | base_currency | Coast FI corpus required today under active rules (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `fire_coverage_pct` F | `"Current_FI_Coverage_Pct"` | registered latest | percent | Current wealth relative to Today's FI corpus target (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `fire_gap` F | `"FI_Gap"` | registered latest | base_currency | Remaining wealth gap between current net worth and Target FI Today. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `fire_lean_today` F | `"Lean_FI_Today"` | registered latest | base_currency | Lean FI corpus required today under active rules (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `fire_months_p50` F | `"Months_To_FI_Base_P50"` | registered latest | months | Median Monte Carlo months remaining to reach FI (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `fire_runway_p50` F | `"Runway_Months_Base_P50"` | registered latest | months | Median Monte Carlo portfolio runway in months (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `fire_success_probability` F | `"Probability_Of_Success_Pct"` | non-additive / unaggregated | percent | Simulated trajectory probability of success (non-additive). | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
| `fire_target_today` F | `"Target_FI_Today"` | registered latest | base_currency | Financial independence corpus required today under active rules. | MONTH_START_DATE, MONTH_END_DATE, YEAR_MONTH |
