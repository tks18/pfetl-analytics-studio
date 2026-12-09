# 008 · Publish reviews from the shared financial decisions

After phase 007, Home and the five financial destinations use scoped decisions. Reports still centers on `DEFAULT_REPORT_REGISTRY`, `ReportService.resolve_context/render`, `ReportDefinition`, discriminated block models, `ReportResult`, custom drafts and the v5 state store. Legacy report IDs, source IDs, and exported data are in use. Add a decision review path and enforce accurate provenance across old and new output.

## Catalogue and analytical behavior

Add new IDs; retain each old ID, block source, source executor, definition JSON and draft selection. Make “Decision reviews” the first catalogue section, “Custom reports” second and “Legacy and specialist” collapsed. An existing legacy ID opens its old descriptive report under the corrected provenance rules. Each legacy card names the relevant decision review. Saved custom report JSON, labels, ID, rules, chart options, and saved views remain intact. In the builder expose existing block sources plus the new decision block as a named data element; retain structural and manually written narrative blocks. Existing history entries still identify the original report and output path when present.

| New stable ID | Period defaults and contents, in order |
|---|---|
| `decision_monthly_review` · Monthly Financial Review | Latest complete month, prior month. Opening position, ranked attention, Spending & Safety, Wealth bridge, Investments, Plan progress, and trust. Add a short Tax readiness context for the selected analytical FY. |
| `decision_annual_review` · Annual Financial Review | Last completed FY, preceding complete FY. Summed spending/savings with recalculated rate, stock-to-stock wealth bridge, end-year portfolio matched XIRR context, completed FY tax, FI and trust. If FY coverage is incomplete, show observed sections with their own limitations and cap the summary at supported comparisons. |
| `decision_investment_review` · Investment Review | Latest complete month, preceding month. Value, matched XIRR, drift, concentration, FX, market trust and evidence. |
| `decision_tax_review` · Tax Position Review | Tax FY containing the active analytical date. Selected FY completeness and signed indicative position, reconciled drivers when supported, events and qualified lot watch. Completed FY override permits supported YoY. |
| `decision_plan_review` · Independence and Planning Review | Latest complete month. FI coverage and gap, supported movement, assumptions and simulation provenance, base reserve and cash-surplus facts. Include scenario consequences only if explicitly passed with validated inputs and visible assumption values. |

| Existing built-in ID | Where its decision purpose is promoted; legacy behavior accessible |
|---|---|
| `monthly_financial_review` | Monthly financial review |
| `financial_year_review` | Annual financial review |
| `cashflow_budget_review` | Monthly Spending & Safety |
| `expense_lifestyle_review` | Monthly Spending & Safety |
| `income_resilience_review` | Monthly Spending & Safety |
| `net_worth_wealth_attribution` | Monthly and annual Wealth |
| `portfolio_review` | Investment review |
| `investment_performance_benchmark` | Investment review |
| `multi_currency_exposure_review` | Investment review FX detail |
| `investment_tax_harvesting` | Tax review lot evidence |
| `tax_position_review` | Tax review |
| `fire_planning_review` | Independence and planning review |
| `data_health_operations` | Data & System report, keep in specialist catalogue |
| `run_forensic` | Data & System report, keep in specialist catalogue |
| `source_evidence_change` | Data & System report, keep in specialist catalogue |

## Use one evaluation and an exporter-neutral result

- **Extend** `reports/models.py::ReportBlock` with frozen `DecisionBlock` of type `decision`, `block_id`, and tuple of explicit supported decision IDs. Add frozen `RenderedDecisionBlock` carrying ordered decision-card data and evidence summaries as a member of `RenderedBlock`. A rendered card stores the structured `Decision`, a display title/summary, comparison rows, driver values and qualifications produced by the same presentation formatting as the equivalent financial view. Use simple existing render fragments for charts/tables and normal provenance blocks for metadata. Keep current model discriminators and all other block formats. Extend editor validation with registered decision IDs and scope limitations of each. For unsupported currencies/filters retain block structure and typed unavailable results. Accept explicit `ScenarioInputs` through generation-only overrides for planning, and do not persist a live slider or use it by default.
- **Extend** `ReportService` to resolve a `DecisionScope` once for the selected period/currency and evaluate requested families from shared service and cache. Accept only compatible scopes for the decision family, echo any disabled override and retain unchanged legacy filtered block behavior where valid. Financial review blocks use the full-profile scope or an approved additive subset in custom reports. Default review commands reuse Home's evaluation date and normalized scope. Create review sections from the order above and fail a missing required profile/scope with existing `ReportResolutionError`; use reasons on unavailable financial blocks when other sections remain usable. A generation change during execution returns a retry state and does not record a completed report. Legacy renderers/exports reuse the existing typed KPIGroup, Chart and Table classes. Keep legacy narrative text visibly descriptive and use the canonical decision facts for corresponding new report sections.
- **Extend** `pages/reports.py::_render_single_block` and exporter handling. Render a decision block as title, optional paragraph, comparison rows, small signed driver table, and confidence/source line. Preserve numeric cells and units in XLSX, supply decision/metric/basis/current/baseline/delta/confidence/evidence columns for the block's data CSV, and use the same already-rendered outputs for PDF and editable PPTX. Use existing Plotly chart conversion for supported standalone PNG/SVG. Report artifacts include stable human-readable source names, profile label, dates, selected IDs and reason for qualifications; they do not embed live ephemeral evidence tokens. Missing Kaleido remains the existing graceful image export failure, while textual exports continue. Exports execute no new warehouse queries.

## Store the actual identities

1. Add `analytical_run_id: str | None`, `inspection_run_id: str | None`, and `provenance_kind` to `ReportContext` and `ReportRunRecord`. Kinds `financial_current, operational, mixed, legacy_unverified`. Keep `pfetl_run_id` readable for v5 data and encode the primary verified identity on newly written rows. If primary is unavailable use the existing non-null column sentinel `unavailable`, with typed IDs staying null. Separate metadata and labels on the page/export. Financial report generation selects and reads the phase 001 verified warehouse, with its committed snapshots. For operational blocks accept the selected inspect run. Mixed custom reports carry both. Classify `ops.*`, `forensic.*`, `evidence.*` as operational, Saved Views Control Plane as operational-current unless their query explicitly scopes a run, and other current source executors/decision blocks as financial. A Saved View with no explicit run selection is labeled “Control Plane query at generation”, and is never presented as a historical snapshot. Route each declared source using only the appropriate identity. Site-wide historical selection never changes financial scope. If an explicit old ID is requested through the old override API, allow it for an operational report, bind only the operational part for mixed, and reject it for a finance-only report with a clear current-warehouse rerender option.
2. **Migrate** `StudioStateStore._init_database` to v6. Before the first v5→v6 write create a consistent Studio-only SQLite backup via SQLite's backup API alongside the state database with suffix `.before-decision-v6`. If backup already exists and the v5 migration is being retried, retain it and verify it opens; abort with a clear message if unusable. In one transaction add nullable analytical/inspection columns and a non-null provenance kind defaulting to `legacy_unverified`, then bump `PRAGMA user_version`. For a fresh store use normal forward creation and do not create a v5 backup. Existing rows retain old IDs, captions and paths. Show “Recorded run label · warehouse identity unverified” for legacy rows. Existing export files stay readable when present. A missing artifact offers “Generate with current warehouse” without claiming to reproduce the earlier dataset.
3. Update `record_report_run`, the explicit row mapper, both listing paths, and report UI history/diff labels. Store current analytical ID and scope on each newly recorded export. Keep operation-only reports usable while warehouse finance is blocked if their own Control Plane data is available. Finance-required blocks become broken/unavailable as appropriate. For rollback close Studio, use the prior executable and the pre-migration Studio-state backup. Never back up or mutate Core data as part of Studio state migration.

## Shan checks exports and upgrade

Extend manual fixture preparation with `report-v5` to produce an isolated v5 state database containing a custom clone of `monthly_financial_review`, a renamed Saved View with one SQL block, a prior export entry and two distinct operational/current run IDs. Add read-only fixture selection mode `--launch --variant report-v5 --output outputs/decision-manual/report-v5` to the fixture command. After validating the existing fixture directory and marker, patch `pfetl_analytics_studio.state.get_studio_state_path` within that test process using the standard library's mock context and call `cli.main_server` with its synthetic profile. The only writable state is the fixture’s `studio.sqlite`; production launch behavior keeps using its existing state path.

| Action and fixture | Expected |
|---|---|
| Open November household Home and Monthly Financial Review. Export PDF/PPTX/XLSX and block CSV; inspect the same expense driver. | November ₹60,000, prior ₹50,000, +₹10,000 (20%), Travel +₹9,000, matching evidence dates, trust and policy. Numeric spreadsheet values are usable, presentation text editable, and export has the same warehouse ID. |
| Open the completed tax FY review and Plan review with and without scenario. Generate before/after selecting an old operation. | Signed tax remains indicative, no FYTD comparison substituted. Explicit scenario states assumptions and leaves Core forecast unaltered. Current financial render keeps its warehouse ID; a forensic render uses selected operation ID. |
| Start with report-v5, open the legacy clone, history and Saved View. Restart twice; run a current export and re-open v5 backup with old executable on a copy. | Existing IDs and names preserved, history's old run label unverified, new row has real separate identities and v6 appears once. Old executable reads backup; rollback leaves Core untouched. |
| Trigger missing chart export support and delete or hide a synthetic prior artifact path. | Textual/report data remains exportable where supported. The history shows missing artifact with a present-day rerender option. |

Extend `test_report_definition_json_roundtrip_in_studio_sqlite`, `test_custom_report_lifecycle_export_and_rerun_across_runs`, `test_all_15_prebuilt_reports_render_without_broken_blocks` and `test_exporters_handle_missing_kaleido_prerequisite_gracefully`. Replace prior expectations that an old run label identifies historical financial contents. Add v5→v6 idempotence, rollback, mixed-report blocked financial section, and cross-consumer result identity. Shan approves upgraded reporting before legacy Overview presentation is removed.

Annual review calls the same evaluator with a complete FY scope. For an annual stock or non-additive rate use the last eligible observation in the FY, label its date, and compare the equivalent prior-FY endpoint. Monthly persistence requires contiguous monthly observations ending at that endpoint. For a custom review with an explicitly selected historical operations run, any financial block retains the current analytical run. Put both IDs in the provenance block whenever they differ.

## Verified baseline entry points

- [`ReportService.resolve_context`](../../src/pfetl_analytics_studio/reports/service.py#L194) · Studio `reports/service.py`
- [`validate_report_draft`](../../src/pfetl_analytics_studio/reports/editor.py#L345) · Studio `reports/editor.py`
- [`StudioStateStore._init_database`](../../src/pfetl_analytics_studio/state.py#L260) · Studio `state.py`
- [`build_pptx_deck`](../../src/pfetl_analytics_studio/reports/pptx_exporter.py#L494) · Studio `reports/pptx_exporter.py`
