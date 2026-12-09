# PFETL Analytics Studio: Decision-First Product Transformation and Authoritative Implementation Planning

## 1. Your assignment

You are acting as the principal software architect, personal-finance domain specialist, product designer, analytical methodology specialist, and implementation planner for PFETL Analytics Studio.

Your assignment is to perform comprehensive repository archaeology, rethink the product from first principles, and create a complete, implementation-ready refactor program that transforms the existing PFETL Analytics Studio from a metric-centric analytical application into a sophisticated, narrative-driven personal financial decision-support system.

**Do not implement the refactor yet.**

The immediate deliverable is an authoritative implementation plan grounded in the actual current repositories.

The final implementation program must be sufficiently detailed that an implementation agent can execute any phase using only:

- The current repository and its actual implementation.
- `.plan/README.md`.
- The currently active phase document under `.plan/phases/`.

No additional conversation history, external planning documents, architectural interpretation, unresolved financial methodology, or independent product-design decisions should be required.

Ordinary local coding judgment is acceptable. Inventing product behavior, financial semantics, architectural contracts, or decision policies during implementation is not.

---

## 2. Project background and strategic direction

PFETL is a personal-finance software ecosystem developed primarily for me, Shan.

It is a single-user, local-first system. It is not intended to become an enterprise platform, SaaS product, multi-tenant financial application, or generic analytics framework.

The ecosystem currently consists of:

- Personal Finance ETL, referred to as PFETL Core.
- PFETL Analytics Studio.
- Existing external operational financial sources, including Money Manager by Realbyte and other financial data providers.

A separate PFETL Household Android/Windows application was previously planned and partially implemented. I have discontinued that initiative because the implementation and maintenance effort substantially outweighed the personal value it would return.

Money Manager already adequately serves my operational household transaction-entry requirements.

Do not revive PFETL Household, propose replacing Money Manager, or expand this initiative into another operational finance application.

My current strategic priority is:

1. Transform PFETL Analytics Studio into an exceptionally useful personal financial decision-support system.
2. Make targeted PFETL Core improvements only when a genuinely valuable analytical question requires a financial fact that Core cannot currently provide.
3. Reduce complexity and improve usability rather than continuously accumulating features and abstractions.

The existing PFETL Core is already sophisticated. It is not the primary refactor target.

Analytics Studio is the primary product initiative.

---

## 3. Implementation authority and source hierarchy

Perform fresh archaeology of the repositories available in the current workspace.

Previous discussions used PFETL Core 12.3.2 and Analytics Studio 1.1.3. These versions are historical context only. Determine the actual current versions, repository state, architecture, and implementation from the source.

Use the following authority hierarchy:

1. Actual current repository implementation and executable tests.
2. Verified financial-domain requirements and explicitly confirmed product decisions.
3. The final master planning README.
4. Completed phase contracts and the currently active phase document.
5. Historical documentation and previous planning material as reference only.

If any previous understanding conflicts with actual implementation, investigate the discrepancy and resolve it explicitly.

Do not blindly preserve an existing implementation merely because it exists. Equally, do not rewrite proven implementation merely because a new abstraction looks cleaner.

If the current repository contains a `.plan` directory or previous planning documents for this initiative, treat them as rejected authoring attempts unless I explicitly identify otherwise.

They may inform requirements coverage, but must not become the base text, template, or structure for the new plan.

Create the new planning documents independently from a blank slate.

Do not modify production application code during the planning exercise.

---

## 4. The fundamental product problem

The current Analytics Studio has accumulated a large number of:

- Workspaces.
- Tabs.
- KPIs.
- Financial metrics.
- Charts.
- Tables.
- Analytical breakdowns.
- Reports.
- Diagnostic surfaces.

Many of these are financially meaningful and technically well implemented.

However, the product largely presents them as collections of metrics grouped by financial domain.

The application gives me the numbers but expects me to perform the synthesis, interpretation, prioritization, and decision-making myself.

This is the fundamental problem to solve.

I do not want a dashboard that simply tells me:

- My net worth.
- My expenses.
- My portfolio return.
- My savings rate.
- My tax exposure.
- My financial independence coverage.

I want an application that helps me understand:

- How am I doing financially?
- What has materially changed?
- Why did it change?
- Is that change temporary or structural?
- Is it expected or concerning?
- What does it mean for my financial position?
- Does it require attention?
- What reasonable options are available to me?
- What are the consequences of those options?
- What should I investigate before making a decision?
- How reliable is the underlying evidence?

The application should help me make better decisions about my actual life, not merely provide an impressive collection of financial statistics.

---

## 5. Target product philosophy

The target transformation is:

```text
Financial data
    ↓
Authoritative financial facts
    ↓
Relevant analytical questions
    ↓
Comparable observations
    ↓
Material changes
    ↓
Driver analysis
    ↓
Financial interpretation
    ↓
Consequences and trade-offs
    ↓
Decision options
    ↓
Supporting evidence
```

The existing metric-first experience should become a decision-first experience.

The fundamental product unit should no longer be an isolated KPI.

It should be a coherent financial decision narrative.

A decision narrative should establish, wherever relevant:

1. The question being answered.
2. The current financial state.
3. The relevant historical, target, or benchmark context.
4. What changed.
5. Whether the change is meaningful.
6. What explains the change.
7. Whether the change is exceptional, emerging, persistent, or reversing.
8. What the change implies financially.
9. Which options or investigations deserve consideration.
10. The evidence supporting the conclusion.
11. The limitations and uncertainty of the conclusion.

Not every narrative requires all eleven elements. Determine the appropriate structure for each decision.

The result should feel like a coherent financial briefing, not a checklist rendered into the UI.

---

## 6. Product design principles

Freeze the following principles throughout the planning program.

### Decision relevance over metric quantity

No metric should receive prominent screen space simply because it exists.

No chart should exist simply because data can be plotted.

No table should exist simply because rows are available.

Every decision-facing analytical element must perform at least one meaningful function:

- Establish financial position.
- Measure progress.
- Explain a change.
- Provide necessary context.
- Evaluate a target.
- Identify a material risk.
- Identify a legitimate opportunity.
- Quantify a consequence.
- Compare alternatives.
- Establish confidence.
- Provide supporting evidence.

If an element does none of these, remove it from the decision-facing experience or retain it only in an appropriate exploratory or diagnostic surface.

### Financial truth over narrative convenience

Never produce a compelling narrative at the expense of financial accuracy.

Do not invent causality from correlation.

Do not claim that a metric explains a change unless the underlying data and methodology support that conclusion.

Do not conceal unexplained residuals.

Do not manufacture precision when observations are incomplete.

### Personal relevance over generic product completeness

Design the product for my personal financial operating model.

Do not introduce functionality simply because commercial personal-finance products have it.

Do not design for hypothetical future users.

Do not create extensive configuration machinery when a small, understandable policy is sufficient.

### Deterministic reasoning before AI

The initial decision engine must be deterministic, reproducible, inspectable, and testable.

Do not introduce LLM-based financial interpretation, AI-generated recommendations, machine-learning categorization, or autonomous decision-making as a prerequisite.

Use deterministic financial facts, comparisons, attribution, thresholds, scenarios, and structured interpretation.

### Progressive disclosure

The application should reveal complexity when I need it.

A healthy financial position should not produce dozens of attention cards.

A specialist diagnostic metric should not compete with a primary financial outcome.

Underlying evidence must remain accessible without dominating the main experience.

### Decision support, not autonomous financial advice

The application should present facts, context, consequences, uncertainty, and reasonable options.

It should not autonomously instruct me to buy or sell securities, make tax decisions, or undertake major life changes.

I remain the decision-maker.

---

## 7. Required repository archaeology

Before authoring the implementation plan, perform a comprehensive investigation of the current Analytics Studio repository.

Do not rely solely on README descriptions, folder names, class names, or previous architectural summaries.

Read actual implementations and trace how they interact.

### 7.1 Repository and runtime architecture

Investigate:

- Package structure.
- Application entry points.
- Runtime and server lifecycle.
- Desktop/tray integration.
- Profile management.
- Application context.
- Session management.
- Navigation and route registration.
- Page lifecycle.
- Filter state.
- Period selection.
- Query caching.
- State persistence.
- Error handling.
- Configuration.
- Existing dependency boundaries.
- Packaging and release processes.
- Coding standards and agent instructions.

Identify actual modules, classes, functions, call paths, and dependencies.

### 7.2 Core integration

Trace how Analytics Studio consumes:

- DuckDB warehouse data.
- Gold analytical tables.
- Silver detail and evidence tables.
- Control Plane SQLite.
- Settings and financial rules.
- Pipeline lock state.
- Run provenance.
- Forensic JSONL.
- Market-data freshness.
- Compatibility metadata.

Inspect how the application enforces read-only behavior.

Determine whether selecting a historical operational run actually changes the analytical data snapshot or only changes operational inspection context.

Do not conflate these concepts.

If the latest Core repository is available, inspect the actual producers of the relevant analytical facts.

If it is unavailable, explicitly identify which financial contracts can be verified from Studio and which require Core inspection.

Do not invent Core table semantics.

### 7.3 Financial analytics

Investigate every existing analytical domain:

- Household income.
- Household expenditure.
- Cashflow.
- Budgets.
- Savings.
- Liquidity.
- Assets and liabilities.
- Net worth.
- Wealth attribution.
- Investments.
- Portfolio allocation.
- Investment performance.
- Benchmark comparison.
- Foreign-exchange effects.
- Concentration.
- Investment lots.
- Realized and unrealized gains.
- Tax exposure.
- Tax events.
- Tax harvesting.
- Financial independence.
- Emergency runway.
- Financial projections.
- Monte Carlo simulation.
- Scenario analysis.
- Operational data trust.

Trace financial facts from their actual source columns through analytical services, semantic registries, DTOs, page renderers, charts, tables, and report consumers.

Identify where Studio performs its own calculations and whether those calculations are legitimate presentation-level derivations or duplicate Core financial methodology.

### 7.4 Semantic layer

Inspect the complete semantic registry.

Do not assume the previously identified 96 foundational metrics represent the entire metric universe.

Inventory:

- Foundational metrics.
- Guided Analytics enrichment metrics.
- Page-specific derived metrics.
- Report-specific metrics.
- Analytical DTO fields.
- Hard-coded KPI calculations.
- Chart-specific aggregations.
- Dataset definitions.
- Aggregation rules.
- Allowed dimensions.
- Units.
- Currency semantics.
- Metric origin.
- Additivity.
- Period semantics.

Identify duplicate or overlapping metrics and distinguish genuine aliases from superficially similar metrics with different meanings.

### 7.5 Existing user experience

Inspect every current:

- Workspace.
- Tab.
- Section.
- KPI.
- Chart.
- Table.
- Filter.
- Drill-down.
- Dialog.
- Evidence view.
- Export.
- Report.
- Navigation path.

Determine what question each element currently answers.

Determine whether it contributes to a coherent decision narrative or merely displays available data.

Do not treat the existing workspace structure as a mandatory target structure.

### 7.6 Testing infrastructure

Inspect the actual:

- Unit tests.
- Financial-domain tests.
- Semantic tests.
- Integration tests.
- DuckDB and SQLite fixtures.
- Read-only enforcement tests.
- Architecture-boundary tests.
- Page-rendering tests.
- Report-rendering tests.
- Export tests.
- Cache tests.
- Historical-run tests.
- Profile and compatibility tests.
- Quality-gate commands.
- CI configuration.

Determine which tests protect financial truth and must survive the refactor.

Determine which tests protect obsolete presentation behavior and should eventually be replaced by stronger decision-oriented tests.

Where possible, execute the existing quality gates and record actual results.

Do not claim that tests passed if they were not executed.

---

## 8. Develop the actual decision architecture

Do not simply organize the current metrics into new pages.

Derive the product architecture from the recurring financial decisions I need to make.

The following decision domains are a strong starting point, not a substitute for fresh analysis.

### 8.1 Spending sustainability

Help me answer:

- Is my lifestyle financially sustainable?
- Is my spending increasing structurally?
- Is a spending increase caused by recurring necessities or exceptional purchases?
- Which categories explain the change?
- Is income keeping pace with spending?
- Am I saving enough relative to my goals?
- Is my current spending behavior improving or weakening my future financial position?
- Where would a spending adjustment have the greatest impact?

Distinguish income, cash income, expenditure, core expenditure, discretionary expenditure, savings, investment deployment, internal transfers, and cash movement according to the actual financial definitions in Core.

Do not combine them into misleading totals.

### 8.2 Financial safety and resilience

Help me answer:

- How financially resilient am I?
- What would happen if my income stopped?
- How much of my wealth is genuinely accessible?
- How long could I sustain essential spending?
- Is my emergency reserve adequate?
- Are liabilities weakening my financial flexibility?
- How dependent am I on active employment income?
- Is my resilience improving or deteriorating?

Do not assume that every liquidity or runway metric measures the same concept.

Determine the exact numerator, denominator, exclusions, valuation basis, and time horizon of each.

### 8.3 Wealth progress

Help me answer:

- Am I becoming wealthier?
- How much has my financial position changed?
- What explains that change?
- How much wealth growth comes from my own financial behavior?
- How much comes from investment markets?
- How much comes from foreign exchange?
- Is my wealth growing in real purchasing-power terms?
- Is my wealth becoming more or less liquid?
- Am I accumulating assets while also increasing liabilities?

Net worth is an outcome. Attribution is the explanation.

A rising net worth must not automatically be interpreted as improving savings behavior.

### 8.4 Investment quality

Help me answer:

- Is my investment strategy delivering its intended results?
- Is performance appropriate relative to a meaningful benchmark?
- Is my allocation aligned with my configured targets?
- Is concentration becoming excessive?
- What explains changes in portfolio value?
- How much of performance is attributable to asset movement versus currency movement?
- Are contributions or withdrawals distorting apparent performance?
- Are there legitimate allocation, tax, or portfolio decisions worth reviewing?

Preserve the distinction between:

- Portfolio value change.
- Contributions and withdrawals.
- Investment return.
- XIRR.
- Benchmark return.
- Active return.
- Realized gains.
- Unrealized gains.
- Currency effects.
- Risk and concentration.

Do not present market-value change as investment return.

Do not present P&L attribution as XIRR attribution unless the methodology actually supports it.

### 8.5 Tax position

Help me answer:

- What is my indicative tax position?
- What explains changes in that position?
- Which income heads or realized events contribute materially?
- What is already realized versus merely potential?
- Are there legitimate harvesting or timing opportunities worth investigating?
- Which investment lots are approaching relevant holding-period milestones?
- How uncertain is the estimate?
- What supporting evidence should I inspect before acting?

Tax estimates must remain explicitly identified as estimates.

Do not infer tax savings directly from unrealized losses without validating the relevant tax methodology, eligibility, offsets, assumptions, and available evidence.

### 8.6 Financial independence and life planning

Help me answer:

- Am I progressing toward financial independence?
- What is my current funding position?
- How large is the gap?
- Is my expected trajectory improving or deteriorating?
- What changes in savings, spending, wealth, or assumptions explain that movement?
- What could happen if I change my financial behavior?
- How sensitive are my projections to uncertain assumptions?

Investigate whether the existing scenario and simulation machinery can support meaningful questions such as:

- Increasing monthly spending.
- Increasing monthly investments.
- Experiencing a temporary income reduction.
- Taking a career break.
- Making a major purchase.
- Changing long-term savings behavior.
- Changing retirement assumptions.

Do not promise these capabilities unless the underlying models can represent them correctly.

Treat simulation results as conditional projections, not predictions or guarantees.

### 8.7 Data trust

Help me answer:

- Are the numbers sufficiently current?
- Did the pipeline complete successfully?
- Are the relevant financial facts reconciled?
- Is market data stale?
- Is historical coverage sufficient?
- Are any sources missing?
- Which conclusions are reliable?
- Which conclusions should be qualified or withheld?

Data trust must be integrated into the financial decision experience, not confined to an isolated Operations page.

A stale or incomplete source should affect the conclusions that depend on it.

---

## 9. Create a complete metric-to-decision constitution

For every existing metric and relevant analytical field, determine its actual meaning and disposition.

Do not stop at the foundational semantic registry.

Include page-specific and report-specific analytical measures.

For every decision-facing metric, resolve:

| Concern | Required specification |
|---|---|
| Identity | Actual metric ID or implementation symbol |
| Financial meaning | Precise definition |
| Source | Actual table, column, service, DTO, or calculation |
| Ownership | Core fact or Studio derivation |
| Grain | Transaction, daily, monthly, FY, holding, lot, etc. |
| Unit | Currency, percentage, percentage points, months, count, etc. |
| Aggregation | Flow, stock, ratio, non-additive, or other |
| Decision | Financial question it supports |
| Role | Outcome, driver, context, guardrail, target, evidence, or diagnostic |
| Comparator | Preferred comparison and valid alternatives |
| Materiality | Whether and how a change becomes meaningful |
| Persistence | Whether historical persistence matters |
| Interpretation | What can legitimately be concluded |
| Limitations | What cannot legitimately be concluded |
| Evidence | Exact supporting drill-down |
| Visibility | Home, domain narrative, conditional attention, detail, Explorer |
| Disposition | Keep, redesign, merge, demote, replace, or remove |

A metric may serve multiple decision domains and roles.

Do not force artificial one-to-one relationships.

Identify missing high-value financial questions, but do not automatically respond by inventing new metrics.

First determine whether existing financial facts can answer the question.

If a new Core calculation is genuinely required, specify the exact gap, methodology, contract, and consumer.

---

## 10. Resolve the financial methodology before implementation

The implementation plan must not delegate fundamental decision policies to the implementation agent.

For every relevant decision narrative, specify the actual analytical methodology.

### 10.1 Comparison semantics

Determine and specify:

- Current-period boundaries.
- Baseline-period boundaries.
- Prior-period comparison.
- Same-period-last-year comparison.
- Trailing-window comparison.
- Financial-year comparison.
- Target comparison.
- Benchmark comparison.
- Partial-period handling.
- Incomplete-month handling.
- Minimum historical observations.
- Missing-period handling.
- Currency consistency.
- Stock observation selection.
- Flow aggregation.
- Ratio recomputation.
- Non-additive metric treatment.
- Zero-baseline behavior.
- Negative-baseline behavior.
- Unavailable comparison semantics.

Do not blindly average percentages or sum stock values.

A savings rate for a selected period is not necessarily the latest monthly savings rate.

Inspect and preserve existing metric semantics, introducing separately identified measures when the new decision requires a different definition.

### 10.2 Materiality

Define explicit materiality policies for the relevant metric families.

Determine when changes should be:

- Ignored.
- Presented as context.
- Monitored.
- Brought to attention.
- Treated as significant risks or opportunities.

Consider:

- Absolute magnitude.
- Relative magnitude.
- Percentage-point change.
- Target deviation.
- Financial consequence.
- Persistence.
- Data confidence.
- User-specific thresholds.

Do not apply one universal percentage threshold to every metric.

Do not invent arbitrary thresholds and describe them as established financial standards.

Distinguish:

- Existing configured targets.
- Financially derived thresholds.
- Proposed personal-product defaults.
- Decisions requiring my confirmation.

Where personal policy genuinely requires my preference, consolidate those questions into a small, justified decision checkpoint before finalizing the plan.

Once resolved, encode the chosen policy explicitly in the final README and relevant phase.

Do not leave implementation-time threshold choices.

### 10.3 Persistence

Define how the system distinguishes:

- An isolated observation.
- An emerging trend.
- A persistent deviation.
- A reversal.
- A normal state.
- Insufficient history.

Specify exact observation windows, minimum history, breach conditions, gap behavior, recovery rules, and interactions with partial periods.

Do not label an exceptional purchase as a one-off with certainty unless the evidence supports that classification.

### 10.4 Driver attribution

Specify the exact attribution methodology for each supported outcome.

Examples include:

```text
Expense change
    → Category contributions

Income change
    → Income-source contributions

Net-worth change
    → Savings, market movement, FX, other

Portfolio-value change
    → Contributions, withdrawals, valuation effects

Tax-exposure change
    → Relevant income heads, realized events, credits

FI trajectory change
    → Supported changes in inputs and assumptions
```

For each attribution:

- Define the reconciliation identity.
- Specify the common comparison basis.
- Handle new and disappeared entities.
- Handle positive and negative contributions.
- Define residual behavior.
- Define numerical tolerance.
- Define contribution ranking.
- Avoid misleading percentages when the total change is zero or near zero.
- Preserve unexplained differences.
- Identify when attribution is unavailable.

Do not create fabricated decompositions of nonlinear outcomes.

Where counterfactual attribution is necessary, define the exact methodology and verify that it is supported.

### 10.5 Data confidence and epistemic status

Distinguish:

- Observed facts.
- Derived facts.
- Estimates.
- Model outputs.
- Scenario results.
- Unknown or unavailable information.

Specify how confidence changes based on:

- Data freshness.
- Historical completeness.
- Reconciliation.
- Missing sources.
- Compatibility.
- Model assumptions.
- Market-data coverage.
- Relevant operational failures.

Define when a narrative remains available with qualifications and when its conclusion must be withheld.

### 10.6 Decision options

For every actionable narrative, specify which options may be presented and under what conditions.

Possible options include:

- No immediate action.
- Monitor.
- Investigate.
- Review a configured target.
- Compare a scenario.
- Inspect supporting evidence.

Do not produce unsupported financial recommendations.

Ensure the options follow logically from the evidence and consequences.

---

## 11. Design the decision and narrative implementation architecture

The previous conceptual direction suggested an additional decision layer above the existing analytical and semantic services and below page/report composition.

Investigate whether this is the correct seam in the actual repository.

Do not blindly create a new package because previous discussions proposed one.

The likely target dependency shape is:

```text
PFETL Core
    ↓
Read-only Studio data access
    ↓
Existing analytical facts and semantic contracts
    ↓
Decision evaluation and narrative composition
    ↓
Interactive workspaces and reports
```

Resolve the actual architecture based on source evidence.

Specify:

- Package ownership.
- Dependency direction.
- Public interfaces.
- Data models.
- Immutability requirements.
- Identity.
- Evaluation context.
- Comparison contracts.
- Materiality policies.
- Persistence policies.
- Driver contracts.
- Confidence contracts.
- Evidence references.
- Decision outcomes.
- Decision options.
- Narrative composition.
- Cross-domain synthesis.
- Attention ranking.
- Cache behavior.
- Query reuse.
- Error and unavailable states.

Separate structured financial interpretation from presentation wording.

A test should be able to verify the actual decision outcome without depending on an exact sentence.

For example:

```text
Expense deviation is material.
Core spending is stable.
The primary observed driver is Travel.
The change is isolated in available history.
Savings are lower by a reconciled amount.
No persistent core-spending concern is established.
```

The UI can express this naturally, but it must not independently invent the interpretation.

Do not build a generic rule engine, DSL, event framework, or extensive abstraction hierarchy unless actual implementation requirements justify it.

Prefer the simplest typed architecture that supports the required decision narratives.

---

## 12. Design the target product experience

Rethink the entire workspace and navigation architecture.

Do not simply rename existing pages.

A previous candidate structure was:

```text
Home

Finances
    Spending & Cashflow
    Wealth
    Investments
    Tax
    Plan

Analyze
    Explore

Tools
    Reports
    Data & System
```

Treat this as a starting hypothesis.

Determine the final information architecture based on the decision taxonomy, actual analytical capabilities, and coherent user journeys.

### 12.1 Home / Financial Briefing

The default experience should help me understand my financial situation quickly.

It should communicate:

- My current financial position.
- The most important recent changes.
- The reasons behind those changes.
- Material risks or opportunities.
- Decisions worth considering.
- Relevant progress toward long-term goals.
- Confidence in the underlying data.

Do not force every financial domain onto Home with equal prominence.

Healthy or unchanged conditions can remain quiet.

Material conditions should receive appropriate emphasis.

Define the exact:

- Default period.
- Headline outcomes.
- Domain summary behavior.
- Attention eligibility.
- Attention ranking.
- Deduplication.
- Suppression.
- Maximum visible attention items.
- Drill-down routes.
- Empty state.
- Insufficient-history state.
- Stale-data state.
- Pipeline-running state.
- Error state.

Avoid a composite financial-health score unless a genuinely meaningful and explainable methodology justifies it.

### 12.2 Domain workspaces

Each domain workspace must tell a coherent financial story.

For each workspace, specify:

1. The recurring decisions it supports.
2. The primary question.
3. The secondary questions.
4. The default analytical period.
5. The narrative sequence.
6. The exact promoted metrics.
7. The supporting context.
8. The comparisons.
9. The driver analysis.
10. The relevant charts and tables.
11. The available decision options.
12. The drill-down interactions.
13. The evidence routes.
14. The data-confidence behavior.
15. The existing surfaces retained, replaced, moved, or removed.

Do not design all workspaces using the same generic layout.

The investment workspace should naturally differ from the spending workspace because the financial questions and evidence differ.

### 12.3 Charts and tables

Every retained chart must have a clearly specified analytical purpose.

Determine:

- The question it answers.
- The correct visualization.
- The underlying dataset.
- The aggregation.
- The period.
- The comparison.
- The axes and units.
- The ordering.
- The treatment of missing data.
- The annotations.
- The interaction.
- The drill-down behavior.

Every retained table must have a clear investigation or decision purpose.

Avoid dumping large collections of columns into primary workspaces.

For driver tables, consider whether the useful columns are:

- Current value.
- Baseline value.
- Absolute change.
- Relative change.
- Contribution to outcome change.
- Relevant status.
- Evidence link.

Choose the appropriate columns for each actual financial question.

### 12.4 Explorer

Preserve Explorer as the power-user analytical environment.

Investigate how it can provide supporting evidence and ad hoc analysis without forcing occasional metrics into permanent dashboards.

Preserve useful:

- Data catalog functionality.
- Guided Analytics.
- Saved Views.
- Read-only SQL.
- Analytical exports.

Determine exact integration between decision narratives and Explorer.

Do not simplify away valuable investigative capabilities.

### 12.5 Data & System

Retain the operational and forensic capabilities that are useful for diagnosing Core and Studio.

However, make normal financial usage distinct from system administration.

Provide concise data-trust information in the financial experience and detailed operational investigation in the appropriate specialist surface.

Do not delete diagnostic capabilities merely because they are demoted from primary navigation.

---

## 13. Completely rethink Reports

The current report catalogue previously contained approximately 15 built-in report families, alongside custom reports and multiple export formats.

Verify the actual current catalogue and report implementation.

Do not preserve reports merely because they exist.

For every report, determine:

- Its intended financial question.
- Its audience, primarily me.
- Its likely usage frequency.
- Whether it supports a decision.
- Whether it duplicates an interactive workspace.
- Whether it should be retained, merged, redesigned, demoted, or removed.
- What happens to existing saved configurations.
- What happens to historical report references.

Potential future report families include:

- Monthly Financial Review.
- Annual Financial Review.
- Investment Review.
- Tax Position Review.
- Financial Independence and Planning Review.
- Custom Report.

These are hypotheses, not a mandatory final list.

Derive the final catalogue from genuine personal decision value.

A Monthly Financial Review should tell a coherent story about the month rather than export unrelated charts.

An Annual Financial Review should explain structural changes in my financial life across the year.

Specialist reports should support specialist decisions.

Interactive workspaces and reports must consume the same authoritative financial interpretation.

Do not create a second independent decision engine inside Reports.

Preserve the existing report rendering and export infrastructure where it remains useful.

Specify the exact:

- Report contracts.
- Block models.
- Report composition.
- Historical context.
- Export-format support.
- Saved-report migration.
- Legacy report compatibility.
- Evidence references.
- Data-confidence representation.
- Failure behavior.

Do not rewrite PDF, PPTX, spreadsheet, or image export machinery without a demonstrated need.

---

## 14. Preserve the strengths of the existing codebase

The initiative is a substantial product refactor and selective rewrite, not a mandatory ground-up technical rewrite.

Investigate and preserve proven capabilities wherever possible:

- Read-only data access.
- Core financial truth ownership.
- Existing Gold and Silver contracts.
- Semantic metric definitions.
- Dataset definitions.
- Aggregation semantics.
- Period semantics.
- Domain analytical services.
- Profile and compatibility handling.
- Query caching.
- Existing operational diagnostics.
- Explorer.
- Saved Views.
- Read-only SQL.
- Evidence access.
- Report rendering.
- Export adapters.
- Financial regression tests.
- Architecture tests.
- Integration tests.

For every existing subsystem, explicitly determine whether it should be:

- KEEP.
- EXTEND.
- REFACTOR.
- REPLACE.
- MOVE.
- REMOVE.

Explain the reason.

Avoid speculative architecture work.

Do not introduce new abstractions merely to make the repository look more sophisticated.

The final system should be easier to use, understand, and maintain than the current one.

---

## 15. Core and Studio ownership

PFETL Core remains the authority for financial computation.

Analytics Studio remains a read-only consumer and analytical presentation/decision-support application.

Studio may legitimately perform:

- Presentation-level aggregation consistent with semantic contracts.
- Comparisons.
- Ranking.
- Materiality evaluation.
- Supported driver decomposition.
- Narrative interpretation.
- Evidence routing.
- Decision-option composition.

Studio must not silently duplicate or replace Core's:

- Tax methodology.
- FIFO accounting.
- Investment return methodology.
- Financial reconciliation.
- Market valuation.
- Canonical cashflow semantics.
- Financial simulation methodology.

If a required decision cannot be supported correctly using existing Core facts:

1. Identify the exact missing financial fact.
2. Explain why existing facts are insufficient.
3. Determine whether the question is genuinely worth supporting.
4. Specify the smallest necessary Core change.
5. Define its financial methodology.
6. Define the output contract.
7. Define the corresponding tests.
8. Incorporate the dependency explicitly into the implementation program.

Do not use approximate Studio calculations to bypass missing financial authority.

Do not expand this into a general Core refactor.

---

## 16. Planning methodology

Do not immediately generate the entire implementation plan from the conceptual requirements.

That approach has already failed repeatedly.

Previous planning attempts produced dozens of phase documents with:

- Nearly identical headings.
- Repeated governance paragraphs.
- Generic implementation sequences.
- Broad references to source files.
- Invented or insufficiently specified contracts.
- Vague tests.
- Unresolved product decisions.
- Artificially uniform phase lengths.
- Superficial codebase grounding.

These are unacceptable.

Use the following planning workflow.

### Stage A: Fresh archaeology

Read the actual source code, tests, and relevant documentation.

Reconstruct the current architecture and financial semantics.

Trace important metrics from Core facts through Studio consumers.

Establish the current implementation authority.

### Stage B: Product and decision audit

Inventory the current analytical experience.

Identify what each metric, chart, table, workspace, and report contributes to personal decision-making.

Identify redundancy, weak narrative structure, unsupported conclusions, and missing high-value questions.

### Stage C: Resolve the target product

Derive:

- Decision taxonomy.
- Metric constitution.
- Narrative methodology.
- Decision policies.
- Target workspace architecture.
- Target report catalogue.
- Evidence interactions.
- Data-confidence behavior.
- Scenario capabilities.

Resolve meaningful product and financial-methodology decisions before implementation planning.

### Stage D: Resolve technical architecture

Map the target product onto the actual existing repository.

Determine:

- What survives.
- What changes.
- What is added.
- What is replaced.
- What is removed.
- Exact dependency boundaries.
- Data contracts.
- Migration requirements.
- Testing requirements.
- Release boundaries.

### Stage E: Derive the implementation roadmap

Only now determine the number of milestones and phases.

Do not inherit the previous 29-phase count as a mandatory target.

Do not optimize for an arbitrary phase count.

Do not create another unnecessarily enormous program.

Derive phases from actual engineering dependencies and coherent implementation outcomes.

Each phase should have a bounded responsibility and leave the repository in a valid, testable state.

### Stage F: Author the plan

Create the master README and individually authored phase authorities.

Author in manageable batches.

Inspect the actual source relevant to each phase immediately before authoring it.

Do not use a loop, document generator, or shared generic template to produce the substantive phase content.

Automation is acceptable for mechanical tasks such as link validation, inventories, checksums, and packaging.

It is not acceptable as a substitute for phase-specific technical reasoning.

### Stage G: Independent planning QA

After each batch, verify:

- Source grounding.
- Financial correctness.
- Implementation completeness.
- Dependency order.
- Inherited state.
- Contract consistency.
- Test specificity.
- Absence of unresolved decisions.
- Absence of unnecessary duplication.
- Appropriate phase scope.

Reject and rewrite inadequate phases before proceeding.

### Stage H: Final program certification

After all phases are authored, perform a complete end-to-end audit of the program as one implementation sequence.

Only then declare the plan implementation-ready.

---

## 17. Required deliverable structure

The final implementation planning deliverable must contain exactly this structure:

```text
.plan/
├── README.md
└── phases/
    ├── 001-descriptive-phase-name.md
    ├── 002-descriptive-phase-name.md
    ├── ...
    └── NNN-descriptive-phase-name.md
```

Do not create:

- B0 documents.
- Separate architecture specifications.
- Separate product requirement documents.
- Separate metric constitutions.
- Separate implementation guides.
- Separate decision-policy documents.
- Separate migration guides.
- Separate test strategy documents.

All necessary program-wide authority belongs in `.plan/README.md`.

All phase-specific implementation authority belongs in the relevant phase file.

Supporting investigations may be performed during planning, but the final implementation program must not depend on separate planning artifacts.

---

## 18. Master README requirements

The README must be a substantial, cohesive technical and product authority.

Do not treat it as a phase index.

Write it from the ground up, based on the actual codebase and the resolved target product.

Its length must be determined by the information required, not an arbitrary line target.

It must establish:

### Product authority

- Why this refactor exists.
- The current product problem.
- Personal usage requirements.
- The target decision-first experience.
- Product boundaries.
- Explicit non-goals.
- Final acceptance criteria.

### Current implementation authority

- Actual repository architecture.
- Current subsystem ownership.
- Actual important modules and symbols.
- Current analytical flow.
- Core integration.
- Semantic contracts.
- Current workspace architecture.
- Current report architecture.
- Existing test infrastructure.
- Important implementation constraints and known limitations.

### Target technical authority

- Target architecture.
- Dependency direction.
- Protected contracts.
- Decision and narrative architecture.
- Metric roles.
- Metric-to-decision constitution.
- Financial methodology.
- Comparison policies.
- Materiality policies.
- Persistence policies.
- Driver attribution.
- Data confidence.
- Decision-option semantics.
- Evidence routing.
- Attention ranking.
- Cache and state behavior.
- Error and unavailable-state behavior.

### Target product authority

- Final information architecture.
- Workspace responsibilities.
- Narrative sequences.
- Home composition.
- Chart and table philosophy.
- Report catalogue.
- Explorer integration.
- Data and system integration.
- Existing feature disposition.

### Implementation governance

- Refactor strategy.
- Incremental cutover strategy.
- Compatibility and migration.
- Legacy demolition rules.
- Core-change protocol.
- Coding standards.
- Testing and regression requirements.
- Performance requirements.
- Release gates.
- Phase implementation protocol.
- Contradiction-resolution protocol.

### Program ledger

Include:

- Milestones.
- Release targets.
- Every phase.
- Phase checkboxes.
- Working relative links.
- Phase dependencies.
- Expected phase outcomes.
- Appropriate effort estimates.
- Meaningful release boundaries.

Use Mermaid diagrams where they clarify actual architecture, data flow, state transitions, dependencies, or migration.

Do not add diagrams merely for decoration.

The README should allow an implementation agent to understand the complete transformation without reading every future phase.

---

## 19. Individual phase-document requirements

Every phase document must be independently authored.

It must reflect the actual engineering problem it solves.

Do not force every phase into an identical document structure.

A comparison-engine phase should naturally differ from a navigation phase, a report migration phase, or a financial certification phase.

Use the following as a coverage rubric, not a mandatory heading template.

### 19.1 Inherited implementation state

Explain precisely what exists when this phase begins.

Include:

- Relevant baseline implementation.
- Actual current source modules and symbols.
- Relevant behavior inherited from preceding phases.
- Contracts that already exist.
- Features that must remain functional.
- Dependencies that must already be satisfied.

Do not describe every phase as if it starts from the original repository version.

### 19.2 Engineering problem

Explain the specific problem being solved.

Describe why the existing implementation is insufficient for this phase's outcome.

Do not use generic statements about improving maintainability, quality, or decision-making.

### 19.3 Exact implementation design

Specify the actual solution.

As applicable, include:

- New modules and their ownership.
- Existing modules being modified.
- Actual classes and functions.
- Proposed new classes and functions.
- Public signatures.
- Data model fields and types.
- Enum values.
- Validation.
- Invariants.
- Algorithms.
- Formulas.
- State machines.
- Query shapes.
- Data flow.
- Call flow.
- Error semantics.
- Missing-data behavior.
- Cache identity.
- Lifecycle behavior.
- Concurrency.
- Migration behavior.
- UI interactions.
- Evidence routes.

Clearly distinguish existing symbols verified in the repository from proposed symbols introduced by this or preceding phases.

Do not present invented symbols as existing implementation.

Use short code examples, pseudocode, equations, and diagrams where they resolve ambiguity.

Do not write generic pseudocode that merely restates the phase title.

### 19.4 Detailed implementation sequence

Specify an ordered, executable sequence of changes.

Explain:

- Which implementation area changes first.
- Why that order is necessary.
- Which contracts are established.
- Which consumers are adapted.
- Which old behaviors remain live.
- How intermediate states remain valid.
- When cutover occurs.
- When superseded code can be removed.

The implementation steps must be specific enough that an agent does not have to independently design the solution.

### 19.5 Source-change map

Identify the actual implementation blast radius.

For relevant source files, specify:

- KEEP.
- ADD.
- EXTEND.
- REFACTOR.
- REPLACE.
- MOVE.
- REMOVE.

Explain the concrete change expected in each.

Do not simply list every file in a package.

### 19.6 Financial and product correctness

Where applicable, specify:

- Financial definitions.
- Units.
- Aggregation.
- Period semantics.
- Comparison methodology.
- Attribution identities.
- Thresholds.
- Persistence rules.
- Confidence.
- Decision interpretation.
- User-visible consequences.

All meaningful policy choices must already be resolved.

Do not tell the implementation agent to choose suitable thresholds, comparisons, metrics, or financial interpretations.

### 19.7 Failure and edge cases

Describe realistic failure modes specific to the phase.

Examples include:

- Missing history.
- Partial periods.
- Zero denominators.
- Negative baselines.
- Stale data.
- Unavailable sources.
- Invalid targets.
- Unsupported dimensions.
- Reconciliation failures.
- Cache invalidation.
- Historical context mismatch.
- Missing evidence.
- Incompatible saved state.
- Export limitations.

Specify expected behavior rather than merely listing the possibility.

### 19.8 Concrete verification

Identify actual existing tests that must remain green.

Specify tests to add, extend, replace, or remove.

For important financial and decision logic, include concrete fixture inputs and expected outputs.

Do not write only:

```text
Add unit tests.
Test edge cases.
Ensure correctness.
```

Instead, define test cases such as:

```text
Current complete-month expense: 60,000
Baseline expense: 50,000

Travel contribution: +9,000
Other category contribution: +1,000

Core expense: unchanged

Expected:
- Absolute expense change: +10,000
- Relative expense change: +20%
- Driver total: +10,000
- Attribution residual: 0
- No unsupported claim of persistent core-spending deterioration
- Evidence route resolves to the correct category and period
```

Use actual policy thresholds and fixture conventions established by the plan.

For UI phases, specify realistic interaction scenarios and expected rendered behavior.

For report phases, specify consistency between interactive narratives and exported reports.

For migration phases, specify existing-state fixtures and expected post-migration state.

### 19.9 Completion gate and handoff

Define what must be true before the phase is complete.

Include:

- Required quality gates.
- Required financial invariants.
- Required regression behavior.
- Required user-facing behavior.
- Required migration outcomes.
- Remaining intentionally deferred work.
- Exact repository state inherited by the next phase.

Do not mark a phase complete merely because files were created.

---

## 20. Examples of the required technical depth

These examples illustrate the expected reasoning depth. They are not instructions to blindly create phases with these exact names.

### Example A: Comparison methodology

An authoritative comparison phase must resolve:

- How existing period selection works.
- Which actual services produce the relevant observations.
- How current and baseline periods are constructed.
- How complete and partial periods differ.
- How flow, stock, ratio, and non-additive metrics are evaluated.
- How missing observations are represented.
- How currency and units are validated.
- How zero and negative baselines behave.
- How ratios are recomputed.
- How comparison results are cached.
- How existing consumers migrate.
- Exact test fixtures and expected values.

It must not simply instruct the agent to implement a comparison engine.

### Example B: Materiality and persistence

An authoritative phase must specify:

- Exact supported policy families.
- Policy inputs.
- Threshold values and their justification.
- Absolute versus relative threshold composition.
- Target breach rules.
- Directionality.
- Confidence requirements.
- Historical observation windows.
- State transitions.
- Missing-period behavior.
- Recovery behavior.
- Deterministic evaluation order.
- Expected outcomes for boundary fixtures.

It must not instruct the agent to select appropriate materiality thresholds.

### Example C: Wealth narrative

An authoritative phase must trace the actual wealth facts and attribution implementation.

It must establish:

- The net-worth definition.
- Opening and closing observations.
- The change identity.
- Savings contribution.
- Market contribution.
- FX contribution.
- Other or unexplained residuals.
- Whether existing components overlap.
- How attribution is reconciled.
- How positive wealth growth with negative savings is interpreted.
- How stale valuations affect confidence.
- The narrative composition.
- The exact drill-down path.
- The tests proving the interpretation.

It must not simply instruct the agent to add a wealth decision model.

### Example D: Workspace rewrite

An authoritative workspace phase must specify:

- Actual current page renderer.
- Current navigation and filter ownership.
- Current analytical service calls.
- Existing UI components.
- Target narrative hierarchy.
- Exact sections.
- Required data.
- Interaction behavior.
- Lazy-loading behavior.
- State transitions.
- Evidence navigation.
- Loading, empty, stale, and error states.
- Old components being retained.
- Old components being removed.
- Regression tests.
- Cutover conditions.

It must not simply instruct the agent to redesign the page around narratives.

### Example E: Report migration

An authoritative report phase must specify:

- Actual existing report IDs.
- Report definitions.
- Block models.
- Composition services.
- Saved configuration formats.
- Historical-run semantics.
- Export adapters.
- New report catalogue.
- Exact migration disposition for every old report.
- Compatibility behavior.
- New block rendering and export support.
- Narrative consistency.
- Migration fixtures.
- Export regression tests.

It must not simply instruct the agent to replace existing reports with decision-oriented reports.

---

## 21. Testing philosophy for the target system

Preserve the existing financial and architectural quality gates.

Introduce decision-oriented testing at the correct architectural level.

Test structured interpretation, not merely rendered text.

The final program must include realistic scenarios such as:

### Spending

- Exceptional discretionary expenditure.
- Persistent core-spending increase.
- Income reduction.
- Savings-rate deterioration.
- Incomplete current month.
- Missing historical observations.

### Financial safety

- Improving liquidity.
- Rising essential expenditure.
- Falling runway.
- Emergency reserve below a confirmed target.
- Inaccessible assets incorrectly appearing liquid.
- Missing or stale balance information.

### Wealth

- Wealth growth primarily from savings.
- Wealth growth primarily from markets.
- Positive wealth change with negative savings.
- Material FX effects.
- Attribution residual.
- Increasing liabilities.

### Investments

- Benchmark outperformance.
- Benchmark underperformance.
- Contributions increasing portfolio value without positive investment performance.
- Material allocation drift.
- Concentration changes.
- Stale market valuations.
- Unsupported return attribution.

### Tax

- Increased indicative liability following realized gains.
- Available unrealized losses without an established tax-saving amount.
- Holding-period milestones.
- Missing or uncertain tax information.
- Tax estimates clearly distinguished from realized facts.

### Planning

- Increasing FI coverage.
- Deteriorating FI coverage.
- Changed spending assumptions.
- Changed savings assumptions.
- Scenario comparison.
- Simulation uncertainty.
- Insufficient inputs.

### Trust

- Successful current pipeline run.
- Failed pipeline run.
- Stale market data.
- Missing source.
- Reconciliation failure.
- Historical operational inspection not changing financial snapshot.
- Cache isolation between profiles and analytical contexts.

### Cross-product consistency

- Home and domain workspaces agree.
- Domain workspaces and reports agree.
- Evidence routes preserve the correct analytical context.
- The same financial fact is not interpreted inconsistently by separate consumers.
- Unsupported conclusions are withheld.
- Core files remain unchanged by Studio.

Define exact expected structured outcomes.

Do not rely solely on page-render smoke tests.

---

## 22. Incremental implementation and release strategy

The final refactor may significantly change the product experience, but implementation should not require an unsafe big-bang rewrite.

Determine an incremental sequence that:

- Establishes baseline regression protection.
- Introduces the required decision contracts.
- Proves analytical primitives.
- Builds decision narratives.
- Replaces user-facing surfaces at safe boundaries.
- Preserves existing useful behavior until its replacement is ready.
- Migrates saved state and report configurations.
- Removes superseded code deliberately.
- Avoids permanent duplicate implementations.
- Maintains a usable application at meaningful release boundaries.

Do not retain legacy code indefinitely merely because it once existed.

Conversely, do not remove a legacy surface before its required functionality and evidence routes are safely replaced.

Every milestone must have a meaningful product or engineering outcome.

Versioning must follow the repository's actual release conventions and the agreed program progression.

---

## 23. Performance, maintainability, and usability

The target system should not become unnecessarily slow or complicated because it now performs narrative reasoning.

Investigate the current query and cache architecture.

Specify:

- Query reuse.
- Avoidance of duplicate expensive analytical queries.
- Appropriate lazy loading.
- Cache keys.
- Invalidation.
- Profile isolation.
- Period isolation.
- Analytical-run identity.
- Historical inspection identity.
- Policy changes.
- Data freshness.
- Memory usage.
- Large transaction and investment-lot handling.

The Home briefing must not eagerly execute every expensive forensic query in the application.

Evidence should be loaded when requested.

Maintain the repository's established coding standards, typing discipline, dependency boundaries, and test practices.

Prefer cohesive, focused modules.

Avoid giant page files containing financial methodology.

Avoid creating numerous tiny abstractions that make ordinary changes unnecessarily difficult.

---

## 24. Final acceptance criteria for the implemented product

The completed Analytics Studio must allow me to open the application and quickly understand:

- How I am doing financially.
- What materially changed.
- Why it changed.
- Whether the change is temporary or structural.
- Whether my spending is sustainable.
- Whether my financial safety is improving.
- Whether my wealth is growing for the right reasons.
- Whether my investments are performing their intended role.
- Whether a tax-related decision deserves investigation.
- Whether I am progressing toward financial independence.
- What reasonable options are available.
- Whether I can trust the underlying data.

I must be able to drill from important conclusions to the supporting financial evidence.

The application should help me consider real financial and life decisions without overwhelming me with unrelated statistics.

Reports should communicate coherent financial narratives and support periodic reviews.

Explorer should remain available for deeper investigation.

Operational diagnostics should remain available when required.

The final product should be substantially more useful than the current Analytics Studio, not merely visually redesigned.

The final implementation gate must include my personal acceptance of the product experience.

---

## 25. Final acceptance criteria for the planning package

Before declaring the plan complete, independently verify that:

1. Every phase is grounded in actual repository implementation.
2. Every referenced existing source path and symbol has been verified.
3. Proposed symbols are clearly identified as proposed.
4. Every phase inherits a coherent state from its predecessors.
5. All dependencies are available before they are consumed.
6. Financial definitions remain consistent across phases.
7. Decision policies are explicitly resolved.
8. Metric roles and visibility are resolved.
9. Workspace behavior is resolved.
10. Report migration is resolved.
11. Core changes are justified and bounded.
12. Existing valuable functionality is preserved or deliberately replaced.
13. Tests specify concrete expected behavior.
14. Failure semantics are explicit.
15. Cutover and removal conditions are explicit.
16. All README links resolve.
17. Phase numbering and release progression are coherent.
18. No phase depends on an unshipped planning document.
19. No substantive product or financial-methodology decision is delegated to implementation.
20. The entire program culminates in a functioning financial decision-support system.

Perform an additional independent authoring-quality review.

Reject any phase if:

- Its content could apply to another phase merely by changing a few nouns.
- Most of its content is shared boilerplate.
- It lists source symbols without explaining their relevant behavior.
- It proposes contracts without defining their semantics.
- It contains vague implementation steps.
- It contains generic tests.
- It delegates important choices to the implementation agent.
- It ignores the inherited implementation state.
- It is detailed in appearance but not executable in substance.

Do not use line count, file count, or duplicate-paragraph statistics as substitutes for implementation completeness.

Those are secondary checks only.

The decisive test is:

> Could a capable implementation agent execute this phase correctly using the current codebase, the master README, and this phase document alone, without having to design the product or financial methodology independently?

If the answer is no, rewrite the phase.

---

## 26. How to begin

Start with comprehensive repository archaeology.

Do not immediately create dozens of phase documents.

First establish:

- What the current application actually does.
- How financial facts flow through it.
- Which existing capabilities are valuable.
- Why the current experience fails to support decisions coherently.
- Which decision narratives the product should support.
- Which financial methodology is already available.
- Which genuine gaps exist.
- Which architecture is appropriate for the transformation.

Present your findings and any genuinely unresolved personal product decisions before freezing the implementation architecture.

Once the important decisions are resolved, derive the roadmap and author the plan in carefully verified batches.

Maintain the README as the accumulating program authority.

After all phases are authored, perform a final consolidation and end-to-end certification pass.

Do not ask me to repeatedly confirm routine engineering decisions that can be resolved from the codebase.

Ask for clarification only when a genuinely personal preference or consequential product decision cannot responsibly be inferred.

Do not begin production implementation until the complete plan has been reviewed and accepted.

---

## 27. The ultimate objective

This initiative is not about maximizing the number of financial metrics.

It is not about building the most abstract software architecture.

It is not about creating another massive planning program.

It is not about making a dashboard look more modern while retaining the same underlying interpretation burden.

It is about transforming PFETL Analytics Studio into a deeply useful personal financial decision-support system.

The final product should turn the sophisticated financial facts already produced by PFETL into:

```text
Understanding
    ↓
Context
    ↓
Financial implications
    ↓
Reasoned alternatives
    ↓
Better personal decisions
```

The final implementation authority must consist solely of:

```text
Actual current codebase
        +
.plan/README.md
        +
Active phase document
        =
Complete implementation authority
```

Achieve that standard through actual repository archaeology, financial-domain reasoning, meticulous technical design, individually authored phase authorities, and rigorous end-to-end planning verification.

Do not claim the plan is authoritative until it genuinely meets that standard.

Begin with the archaeology.
