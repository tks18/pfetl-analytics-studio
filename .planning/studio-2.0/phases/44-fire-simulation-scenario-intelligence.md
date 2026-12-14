# Phase 44 - FIRE Simulation & Scenario Intelligence

Status: **Implementation specification**
Estimated implementation effort: **L | 3-4.5 focused engineering days (FED)**
Batch: **5 - Specialist workbenches**
Depends on: **Phase 43**
Primary analytical question: **How uncertain is the FI path, how sensitive is it to scenarios, and can the simulation be reproduced/audited?**
Primary sources: **gold.wealth_fire_analytics + meta.m_Latest_Simulation / cp_simulation_runs + run-pinned FinancialRules**

## 1. Objective

Complete FIRE with simulation uncertainty, scenario comparison, sensitivity and reproducibility.

This phase is the first confirmed consumer of the Phase-14 uncertainty primitive extension.

It must use authoritative p10/p50/p90 and simulation outputs. Studio does not invent confidence intervals from a central estimate.

## 2. Section order

~~~text
1. Simulation KPIs
2. FI Horizon Uncertainty
3. Probability of Success
4. Runway Uncertainty
5. Terminal Wealth Context
6. Scenario Comparison
7. Sensitivity Analysis
8. Simulation Provenance
9. Run-Pinned Assumptions
~~~

## 3. KPI FIRESIM-01: Probability of Success

- Source: probability_of_success_pct
- Percent
- LATEST
- Comparison: prior simulation/observation when comparable
- No arbitrary pass/fail threshold unless rules define one

## 4. KPI FIRESIM-02: Base FI Horizon

- Source: months_to_fi_base_p50 or years_to_fi_p50
- Show one canonical unit with companion other unit in tooltip

## 5. KPI FIRESIM-03: Aggressive Horizon

- Source: months_to_fi_aggressive_p10
- Label p10/aggressive explicitly

## 6. KPI FIRESIM-04: Conservative Horizon

- Source: months_to_fi_conservative_p90
- Label p90/conservative explicitly

## 7. KPI FIRESIM-05: Horizon Spread

Transparent display derivation:

~~~text
p90 months - p10 months
~~~

Only when both exist.

This is uncertainty width, not a risk score.

## 8. KPI FIRESIM-06: Base Runway

- runway_months_base_p50

## 9. KPI FIRESIM-07: Stressed Runway

- runway_months_stressed_p10

## 10. KPI FIRESIM-08: Terminal Wealth p50

- terminal_wealth_nominal_p50
- Currency
- Clearly nominal, not today's purchasing power

## 11. KPI FIRESIM-09: Withdrawal Rate If Retired Now

- withdrawal_rate_if_retired_now
- Percent
- Context only

## 12. KPI FIRESIM-10: Simulation Iterations

- Source: SimulationRunRecord.iterations
- Integer
- Provenance metric

## 13. KPI FIRESIM-11: Simulation Horizon

- Source: SimulationRunRecord.horizon
- Units from model contract
- Provenance metric

## 14. Visual FIRESIM-V01: FI Horizon Fan / Range Band

This is the canonical uncertainty visual.

Input series:

- p10 aggressive horizon
- p50 base horizon
- p90 conservative horizon

Preferred encoding:

- p50 central line
- p10-p90 shaded band

If the three fields are monthly observations of horizon rather than direct wealth percentile paths, title accordingly:

Projected Months to FI: p10-p90 Range

Do not imply a statistical confidence interval beyond Core's percentile semantics.

## 15. Uncertainty primitive contract

Phase 44 adds the reusable primitive required by Phase 14:

- central series
- lower percentile
- upper percentile
- percentile labels
- null gaps
- TooltipSpec
- semantic uncertainty-band role

The primitive accepts supplied bounds only.

No synthetic band generation.

## 16. Visual FIRESIM-V02: Probability of Success Trend

Line:

- probability_of_success_pct over time

Tooltip:

- probability
- FI coverage
- base horizon
- simulation ID/as-of when available

No green/red pass threshold without configured policy.

## 17. Visual FIRESIM-V03: Runway Range

Use:

- p10 stressed runway
- p50 base runway
- linear runway

Preferred:

- range/band for p10-p50 where semantics support
- linear estimate as separate reference line

Do not label p10-p50 as full uncertainty if no p90 runway exists.

## 18. Visual FIRESIM-V04: Future Terminal Wealth

Trend/bar:

- terminal wealth p50
- future nominal FI target

Purpose:

Does the median nominal terminal outcome remain above/below the future nominal target?

Do not compare nominal terminal wealth to today's real target without labeling.

## 19. Visual FIRESIM-V05: Horizon Scenario Comparison

Compare:

- aggressive p10
- base p50
- conservative p90
- linear estimate

Use grouped bars/bullets by current as-of date.

This is a point-in-time scenario comparison, not a time series.

## 20. Visual FIRESIM-V06: Scenario Projection

Preserve current scenario projection builder question.

Scenario inputs must come from existing/run-pinned model assumptions or a presentation-only sensitivity sandbox.

If the sandbox changes assumptions without running Core:

- label results as sensitivity approximation only if a mathematically valid deterministic formula exists
- otherwise the sandbox changes display assumptions but does not claim recalculated simulation outputs

Preferred implementation is comparison of already-produced Core scenario outputs when available.

## 21. Sensitivity architecture

Separate:

1. Core-produced simulation scenarios
2. Studio presentation sensitivity

Studio must not pretend a slider has rerun Monte Carlo when it has not.

Every sensitivity result states its computation source.

## 22. Visual FIRESIM-V07: Savings-Rate Sensitivity

Only implement if a defensible relationship exists from Core outputs or an explicitly documented deterministic projection.

Otherwise show actual vs required savings-rate context from Phase 43 and do not fabricate scenario outputs.

## 23. Visual FIRESIM-V08: Return / Assumption Sensitivity

Same rule as V07.

No arbitrary model recreation.

If Core provides multiple scenario runs, compare them directly.

## 24. Simulation provenance table

Columns:

- simulation ID
- PFETL run ID
- created at
- root seed
- iterations
- horizon
- input as-of date
- model implementation version
- model fingerprint
- input fingerprint
- result fingerprint
- contract registry fingerprint
- settings snapshot ID
- rules snapshot ID
- status
- source

## 25. Reproducibility state

Create a compact typed status based only on factual presence/matching metadata:

- provenance complete
- provenance incomplete
- simulation unavailable

Do not claim bit-for-bit reproducibility unless Core explicitly guarantees it.

## 26. Run-pinned assumptions panel

Use typed FireRulesContext / RuleDisplayItem.

Group known assumptions:

- return
- inflation
- withdrawal
- savings
- horizon
- simulation/model parameters

Unknown scalar rules may be shown in Additional Assumptions.

Nested arbitrary payloads are not dumped raw.

## 27. Fingerprint comparison

If multiple simulation runs are compared, show which fingerprints changed:

- model
- input
- result
- contract registry
- settings
- rules

This helps answer why outputs changed.

## 28. Scenario comparison interaction

Selecting a simulation run updates:

- provenance context
- assumptions panel
- comparison metadata

It must not silently overwrite the main current FIRE snapshot unless the app explicitly supports historical simulation-run selection.

## 29. Information preservation

Current mappings:

- Monte Carlo band -> FIRESIM-V01
- probability trend -> V02
- runway comparison -> V03 / Phase 43 V08
- future terminal -> V04
- horizon years -> V05 / Phase 43 V04
- scenario projection -> V06
- provenance/rules -> enriched typed sections

## 30. Responsive layout

Wide:

- simulation KPI strip
- V01 hero width
- V02/V03 paired
- V04/V05 paired
- scenario/sensitivity panels
- provenance/assumptions tables full width

Narrow:

- all charts stack
- fan/range charts get taller
- tables scroll horizontally
- fingerprints wrap but remain selectable/copyable
- no uncertainty percentile disappears

## 31. Performance

- FIRE monthly history loaded once
- simulation metadata loaded once per active run
- assumption payload parsed once into typed display items
- no full simulation rerun
- no per-chart queries

## 32. Tests

Cover:

- p10/p50/p90 ordering
- missing p10 or p90
- fan-band gaps
- probability null
- stressed/base runway
- nominal terminal vs nominal target
- simulation provenance complete/incomplete
- changed fingerprints
- nested rules payload
- no fake recomputation through sensitivity controls

## 33. FIRE workspace completion gate

At Phase 44:

- deterministic FIRE complete
- simulation uncertainty complete
- provenance/assumptions complete
- every FIRE 1.2.4 analytical question preserved or explicitly superseded
- report compatibility retained for Phase 47

## 34. Acceptance criteria

- [ ] simulation KPI set implemented
- [ ] p10/p50/p90 uncertainty visual implemented
- [ ] Phase-14 uncertainty primitive added with real consumer
- [ ] probability trend implemented
- [ ] runway range implemented
- [ ] terminal wealth context implemented
- [ ] scenario comparison implemented
- [ ] sensitivity controls never masquerade as rerun simulation
- [ ] simulation provenance table implemented
- [ ] run-pinned assumptions typed and displayed
- [ ] fingerprint comparison implemented
- [ ] current simulation analytics preserved
- [ ] query budget passes
- [ ] visual regression covers uncertainty bands
- [ ] full quality gate passes

## 35. Completion evidence

Provide:

- percentile/source matrix
- uncertainty primitive contract
- scenario computation-source matrix
- provenance completeness fixtures
- fingerprint comparison example
- old/new visual map
- wide/narrow screenshots
- query-count report

## 36. Non-goals

Do not implement a second Monte Carlo engine inside Studio.

Studio visualizes and interrogates Core simulation outputs.
