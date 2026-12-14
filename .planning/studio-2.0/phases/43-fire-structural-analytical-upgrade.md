# Phase 43 - FIRE Structural & Analytical Upgrade

Status: **Implementation specification**
Estimated implementation effort: **L | 2.5-4 focused engineering days (FED)**
Batch: **5 - Specialist workbenches**
Depends on: **Phase 42**
Primary code ownership: **analytics/fire + visualization/domains/fire + presentation/pages/fire**
Change type: **structural migration + deterministic FIRE analytical redesign**
Must preserve: **trajectory, targets, coverage, runway, savings, velocity and provenance capability**

## 1. Objective

Migrate FIRE into the Studio 2.0 architecture and redesign its deterministic planning layer.

This phase owns:

- package decomposition
- typed FIRE contracts
- target/corpus state
- FI coverage and gap
- income/spend/savings context
- runway
- savings-rate adequacy
- wealth velocity/acceleration
- deterministic trajectory and milestone views

Phase 44 owns Monte Carlo uncertainty, scenario sensitivity and simulation-provenance deepening.

## 2. Current-state baseline

FIRE 1.2.4 uses gold.wealth_fire_analytics and simulation provenance to expose:

- Target FI Today
- Lean FI
- Coast FI
- Future nominal FI target
- current implied wealth
- FI gap
- projected FI date
- current FI coverage
- estimated months/years to FI
- Monte Carlo probability of success
- p10/p50/p90 horizons
- runway
- savings rate actual vs required
- wealth velocity
- wealth acceleration
- real NW CAGR
- income/spend/savings trailing averages
- terminal wealth
- simulation provenance/rules

Current chart builders include:

- milestones gauge
- corpus targets
- gap/coverage
- Monte Carlo band
- probability trend
- future terminal wealth
- horizon years
- runway comparison
- savings rate
- spend vs savings
- velocity/acceleration
- income vs spend
- acceleration/CAGR
- scenario projection

All useful questions are retained.

## 3. Current structural issues

Current files:

- analytics/fire.py
- analytics/fire_models.py
- analytics/fire_queries.py
- pages/fire.py
- ui/charts_fire.py

Known debt:

- FireMonthlyPoint is broad but useful and should be split only where it improves ownership.
- SimulationHistorySnapshot stores rules_assumptions as dict[str, Any].
- page/fire.py parses rules payloads and formats them locally.
- chart builders use legacy raw Plotly dictionary contracts.
- deterministic FIRE state and simulation uncertainty are mixed in one page architecture.
- current page local helpers contain formatting and rule extraction logic that belongs in typed presentation/application contracts.

## 4. Target package structure

~~~text
analytics/fire/
├── __init__.py
├── models.py
├── service.py
├── trajectory/
│   ├── models.py
│   ├── queries.py
│   └── service.py
├── simulation/
│   ├── models.py
│   ├── queries.py
│   └── service.py
└── provenance/
    ├── models.py
    └── service.py

visualization/domains/fire/
├── trajectory.py
├── runway.py
├── simulation.py
└── sensitivity.py

presentation/pages/fire/
├── __init__.py
├── page.py
├── trajectory.py
├── runway.py
├── simulation.py
└── provenance.py
~~~

## 5. Authoritative FIRE workspace structure

Tabs:

1. FI Trajectory & Targets
2. Runway, Savings & Velocity
3. Simulation & Scenarios
4. Provenance & Assumptions

Phase 43 completes tabs 1, 2 and the structural shell for 4.

Phase 44 completes tab 3 and deepens tab 4.

## 6. Core authority boundary

Core owns:

- target corpus methodology
- Lean/Coast/Target definitions
- FI gap
- simulation outcomes
- p10/p50/p90 horizons
- probability of success
- withdrawal assumptions
- real-return assumptions
- savings-rate requirement
- wealth velocity/acceleration if Core produces them

Studio owns:

- presentation
- comparisons
- transparent trend/ranking/context views
- scenario display
- provenance inspection

Studio does not rerun the FIRE model.

## 7. Typed model redesign

Keep a typed monthly FIRE point, but separate concerns where useful.

Recommended contracts:

- FireTargetState
- FireCashflowState
- FireTrajectoryPoint
- FireRunwayState
- FireVelocityState
- SimulationOutcomeState
- SimulationRunRecord
- FireSummarySnapshot
- SimulationHistorySnapshot
- FireRulesContext

Do not create dozens of one-field DTOs.

## 8. Rules assumptions typing

Replace dict[str, Any] rules assumptions.

Use:

- JsonObject at the raw provenance boundary
- a typed FireRulesContext for known planning assumptions
- a bounded list of typed RuleDisplayItem for unknown/additional scalar values

The UI does not cast arbitrary nested dictionaries.

## 9. State handling

Preserve:

- ready
- no_run
- locked
- empty
- failed through shared presentation state

Simulation unavailable is a subsection state, not a reason to hide deterministic FIRE state if trajectory data exists.

## 10. KPI FIRE-01: Target FI Corpus Today

- Source: target_fi_today
- Format: currency
- LATEST
- Comparison: prior observation
- Tooltip includes Lean FI, Coast FI and future nominal target

## 11. KPI FIRE-02: Current FIRE-Base Wealth

- Source/transparent derivation: target_fi_today - fi_gap when this is the exact current 1.2.4 semantic
- Format: currency
- Label methodology clearly
- Prefer a direct Core field if one becomes available

## 12. KPI FIRE-03: FI Coverage

- Source: current_fi_coverage_pct
- Format: percent
- Target: 100%
- Null remains unavailable

## 13. KPI FIRE-04: FI Gap

- Source: fi_gap
- Currency
- Lower is closer to target

## 14. KPI FIRE-05: Projected FI Date

- Source: projected_fi_date_p50
- Format: month/year/date
- Label p50/base context

## 15. KPI FIRE-06: Years to FI

- Source: years_to_fi_p50
- Format: years
- Do not derive from months if Core already provides it

## 16. KPI FIRE-07: Savings Rate Actual

- Source: savings_rate_actual
- Percent

## 17. KPI FIRE-08: Savings Rate Required

- Source: savings_rate_required
- Percent

## 18. KPI FIRE-09: Savings-Rate Gap

Transparent display delta:

~~~text
Actual savings rate - Required savings rate
~~~

Only when both fields are available.

## 19. KPI FIRE-10: Base Runway

- Source: runway_months_base_p50
- Months

## 20. KPI FIRE-11: Linear Runway

- Source: runway_months_linear
- Months
- Distinct methodology label

## 21. KPI FIRE-12: Wealth Velocity

- Source: wealth_velocity
- Format based on Core semantic definition
- Do not relabel units without verifying source contract

## 22. KPI FIRE-13: Wealth Acceleration

- Source: wealth_acceleration
- Preserve sign

## 23. KPI FIRE-14: Real NW CAGR

- Source: real_nw_cagr_3y
- Percent
- Core authoritative real-growth methodology

## 24. Visual FIRE-V01: FI Milestone Progress

Replace the current radial gauge with a compact bullet/milestone progress visual unless the existing gauge proves more readable.

Show:

- current coverage
- Lean FI threshold
- Coast FI threshold
- Target FI 100%

This is a bounded target/progress question and therefore appropriate for bullet/gauge grammar.

## 25. Visual FIRE-V02: Corpus Targets vs Current Wealth

Trend lines:

- Target FI Today
- Coast FI Today
- Lean FI Today
- FIRE-base current wealth

Tooltip:

- exact corpus values
- FI gap
- coverage

## 26. Visual FIRE-V03: FI Gap & Coverage

Use paired panels rather than an overloaded dual-axis chart when readability improves:

Panel A:
- FI gap currency trend

Panel B:
- FI coverage percent trend

## 27. Visual FIRE-V04: Projected FI Horizon

Trend of:

- years/months to FI base p50
- linear estimate where directly comparable

Do not include p10/p90 uncertainty here; Phase 44 owns simulation horizon bands.

## 28. Visual FIRE-V05: Income vs Spend

Trend:

- total/cash income
- trailing spend

Use existing trailing 6M/12M fields explicitly.

Do not recreate rolling windows from raw transactions.

## 29. Visual FIRE-V06: Spend vs Savings

Trend or grouped bars:

- trailing average spend
- trailing average savings

Clearly identify 6M/12M basis.

## 30. Visual FIRE-V07: Actual vs Required Savings Rate

Two-line or bullet trend:

- savings_rate_actual
- savings_rate_required

Reference:

- equality between actual and required

Tooltip includes savings-rate gap.

## 31. Visual FIRE-V08: Runway Comparison

Grouped trend:

- linear runway
- base p50 runway

Phase 44 adds stressed p10 uncertainty.

## 32. Visual FIRE-V09: Wealth Velocity & Acceleration

Use small multiples because units may differ.

Panel A:
- wealth velocity

Panel B:
- wealth acceleration

Do not force both onto one y-axis.

## 33. Visual FIRE-V10: Acceleration vs Real CAGR

Scatter/trend relationship only if the two metrics have meaningful comparable observation dates.

Otherwise use paired trend panels.

## 34. Diagnostics

Transparent factual signals are limited to:

- actual savings below required
- FI gap increasing
- coverage declining
- projected FI date moving later
- negative wealth acceleration
- real NW CAGR declining

Use comparison/ranking language.

No deterministic financial advice.

## 35. Provenance summary

Show:

- simulation ID
- PFETL run
- simulation status
- created timestamp
- iterations
- horizon
- model version
- input/result fingerprints
- settings/rules snapshot IDs

Deep assumptions move to Phase 44.

## 36. Information preservation

Current deterministic mappings:

- milestones gauge -> FIRE-V01
- corpus targets -> V02
- gap/coverage -> V03
- horizon years -> V04
- income vs spend -> V05
- spend vs savings -> V06
- savings-rate chart -> V07
- runway comparison -> V08
- velocity/accel -> V09
- acceleration/CAGR -> V10

Monte Carlo, probability, terminal wealth and scenario projection are preserved for Phase 44.

## 37. Interaction

- target/coverage -> Overview FIRE context
- savings-rate -> Household Cashflow/Budget
- income/spend -> Household
- wealth growth -> Wealth
- simulation ID -> Provenance tab

Use typed navigation contracts.

## 38. Responsive layout

Wide:

- KPI hierarchy
- V01/V02 paired or V02 hero
- V03/V04 paired
- V05/V06 paired
- V07/V08 paired
- V09/V10 paired

Narrow:

- all visuals stack
- milestone/bullet remains compact
- multi-line charts grow taller
- no target/runway/assumption state removed

## 39. Performance

One FireSummarySnapshot supports deterministic tabs.

Do not query gold.wealth_fire_analytics independently per visual.

Simulation provenance loads separately and may be lazy.

## 40. Tests

Cover:

- target/coverage/gap relationship
- null coverage
- projected date missing
- actual/required savings
- negative acceleration
- runway variants
- historical point selection
- simulation unavailable
- typed rules boundary
- no-run/locked/empty

## 41. Acceptance criteria

- [ ] FIRE package migrated
- [ ] rules Any payload isolated/typed
- [ ] four-tab target architecture established
- [ ] deterministic KPI set implemented
- [ ] milestone progress implemented
- [ ] corpus target trend implemented
- [ ] gap/coverage implemented
- [ ] horizon view implemented
- [ ] income/spend/savings views implemented
- [ ] savings-rate adequacy implemented
- [ ] runway comparison implemented
- [ ] velocity/acceleration implemented
- [ ] deterministic current analytics preserved
- [ ] simulation-specific analytics preserved for Phase 44
- [ ] query budget passes
- [ ] visual regression passes
- [ ] full quality gate passes

## 42. Completion evidence

Provide:

- before/after FIRE tree
- model/source matrix
- rules typing map
- deterministic KPI/visual map
- old/new preservation matrix
- screenshots
- query-count report

## 43. Non-goals

Do not rerun or alter the FIRE model.

Phase 43 explains deterministic Core planning outputs. Phase 44 explains uncertainty and scenarios.
