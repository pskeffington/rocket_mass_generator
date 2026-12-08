# Optimization research pipeline

**Authority:** ROADMAP.md controls pass status; this document specifies the integration, data contracts, decision gates and execution order for the existing L/ML passes. Do not create a competing pass sequence. Baseline main commit 65711a3a5737afe6094b8ae72b51a7d75c24517331a3344aef462160ba9c2dad. Status: planned integration; no new simulation or training performed in this planning pass.

## Objective

Find nondominated configurations of the removable rocket mass heater / thermoelectric generator / passive hydronic heat recovery system under matched fuel, weather, occupancy, hot-water demand and conventional backup assumptions. Maximize delivered DC electricity and useful space and domestic-water heating displacement, minimize overheating, auxiliary power and incremental lifecycle cost. Establish which improvements are physically plausible, which are simulation-only and which survive independent measurement. Keep the steel barrel unmodified. No operational controller, construction specification, procurement or residential deployment is authorized.

## Pipeline and sequencing

```mermaid
flowchart TD
  A[Source evidence and accepted L06-R through L09 baselines] --> B[L10: unified transient physics]
  D[L10-BB and L10-DHW] --> B
  B --> C[ML02: grouped synthetic data]
  B --> E[L11: continuous seasonal reference]
  C --> F[ML03: surrogate validation]
  E --> G[L12: sensitivity and uncertainty]
  F --> H[ML04: candidate Pareto search]
  G --> H
  H --> I[Full-physics verification and economic ranking]
  A --> J[L13-L14: component data and safe calibration plans]
  J --> K[L15 and ML05: held-out physical validation]
  I --> K
  K --> L[L16: reproducible research release and independent go/no-go]
```

L10 and ML02 are a shared critical-path implementation, not duplicate simulators. ML01 remains a preliminary steady synthetic benchmark (2048 rows, 512 held-out, no field-calibrated accuracy). L13/L14 source retrieval and test planning may proceed independently, but experiments require prior qualified review. No physical testing is authorized here. ML03 may use the L10/ML02 acceptance output while L11 proceeds. ML04 cannot promote a candidate until L11/L12 and ML03 gates pass. L16 requires ML04/ML05 as well as the existing L12/L15 gates.

## Model boundary and comparison matrix

| ID | Architecture | Comparison |
|---|---|---|
| A00 | Conventional heating only | Matched building and hot-water load; no wood/TEG |
| A01 | Rocket mass heater only | Equal wood energy; no TEG recovery |
| A02 | TEG + cast-iron radiator | Existing reference |
| A03 | TEG + hydronic fin-tube baseboard | Alternative emitter, low-flow uncertainty |
| A04 | TEG + cast iron + isolated DHW preheat | On-demand and buffered variants |
| A05 | TEG + baseboard + isolated DHW preheat | On-demand and buffered variants |

Oil, electric resistance and heat-pump space/DHW backup are separate economic and energy counterfactuals for each architecture, not independent synthetic hardware labels. Include heat pump COP as a weather/load-dependent input when justified; constant COP is a scenario only. Radiant floor, fan coils, direct air or additional generator technologies are deferred pending source-backed characterization and explicit scope expansion. No direct potable-water connection to stove coolant. Do not infer real combustion schedules from hypothetical imposed heat-input profiles.

## Pass execution register

| Existing pass | Accountable role | Work and proposed deliverable | Acceptance evidence | State |
|---|---|---|---|---|
| L10 | Thermal modeling lead | models/optimize_l10.py; unified state/parameter interface, separate emitter thermal capacitance and flow-sensitive heat-transfer model; matched A01–A05; optional isolated DHW with finite-side capacity, signed room exchange and hydraulic penalty | Prior cast-iron reference regression or explicit quantified discrepancy; energy, Carnot, zero-flow, zero-draw, reverse-transfer limitations, finite-state and step-refinement tests; report rejected roots and model-domain failures | READY |
| ML02 | Data/modeling lead | models/ml/generate_dataset.py; scenario manifest and schema, grouped design sampling, independent weather/demand groups, output hashes and rejected-case register; no duplicate physics implementation | All rows uniquely keyed and traceable to solver revision/config; same counterfactual inputs; no test leakage, failed runs retained, uncertainty ranges labeled; deterministic rerun sample | READY after L10 physics gate |
| L11 | Building-energy modeling lead | models/optimize_l11.py; continuous seasonal integration with source-linked hourly weather, inlet water and demand scenarios, conventional backup energy | No daily reset; time continuity and DST/missing-data audit; annual/seasonal balance and matched controls; compare constant-weather baseline and convergence | NOT STARTED |
| ML03 | ML lead | models/ml/train.py and evaluate.py; Ridge/ExtraTrees baselines, boosted/polynomial candidates and physically constrained or residual surrogate; frozen grouped splits and per-target evaluation | Predeclared decision tolerances; held-out architecture/scenario stress checks, bound/closure checks, OOD abstention, inference timing; no test-set tuning | NOT STARTED |
| L12 | Optimization lead | models/optimize_l12.py; sensitivity, convergence, scenario ranges and robust optimization | Independent sensitivity checks; report scenario regret, ranking stability, failures; no probability claim without calibrated distributions | NOT STARTED |
| ML04 | Optimization lead | models/ml/search.py; constrained multiobjective candidate generation and solver verification; cost and Pareto ledger | All reported candidate outcomes recomputed by full solver on common scenarios; reject violations, disclose ranking changes, compare direct-physics baseline and ML runtime | NOT STARTED |
| L13/L14 | Experimental research lead | research/calibration/collector.md and radiator.md; actual module curves, emitter ratings, finite-flow exchanger data, low-flow losses, thermal capacity, instrumentation and approved bench-test plan | Traceable primary/datasheet records, uncertainty, independent protocol review; no improvised pressure vessel or live stove integration | NOT STARTED; source work can parallelize |
| L15/ML05 | Independent validation lead | research/validation/L15.md and ML05.md; measured calibration and held-out validation | Distinct calibration/validation datasets, uncertainty-aware residuals, identifiability, domain limits, comparison against frozen synthetic model | BLOCKED for physical work pending approved protocol and measured data |
| L16 | Project owner | research/validation/L16.md; reproducible release, research-only findings and separate installation decision | Clean checkout and dependency install, regression suite/CI, artifact hashes, independent review; professional combustion, plumbing, electrical and structural approval separately required for deployment | NOT STARTED |

Responsibilities are proposed role assignments, not evidence of actual staffing or delegated agents.

## Shared simulation and ML data contract

Each row represents a design/scenario/control evaluation, not an independent observed household. Record:
- Identity: schema_version, run_id, design_id, scenario_id, group_id, architecture_id, counterfactual_id, solver_revision, seed, input_hash, output_hash, status, rejection_reason. Preserve prior archives without rewriting.
- Design: module count, temperature-dependent property version or constant-property flag, collector resistance, cold-side approach and thermal resistance model, emitter type and rated area/active length, hydraulic loss coefficients and source, effective storage capacitance/conductance, interzone conductance, DHW enable/draw/exchanger parameters, converter and auxiliary losses.
- Scenario: timestep, timestamp/timezone/weather source, room targets, envelope, imposed fuel-energy profile and efficiency, incoming water temperature, water draw, backup type, tariff scenario; measured/assumed flag and unit for each parameter.
- Output: fuel_kWh, recovered_heat_kWh, net_dc_kWh (signed), space_emitter_kWh (signed), useful_space_displaced_kWh, useful_dhw_displaced_kWh, backup_space_kWh, backup_dhw_kWh, auxiliary_kWh, envelope_loss_kWh, delta_storage_kWh, comfort_degree_hours, peak/mean temperatures and flow, residuals, screen status, cost components.
- Data partitions: use design and scenario family identifiers; retain all architecture/control siblings together. Crossed design/weather data require disjoint held-out design families and held-out scenario families, plus joint stress holdout; do not split adjacent timesteps as independent examples. Store split manifest before fitting; ML01 holdout already inspected, so do not reuse it as a new untouched final test. Fit preprocessing only on training, tune on validation, evaluate frozen test once. Record model version, feature schema and dataset hash. Keep generated bulk data outside Git if large; commit generator, manifests, compact metrics and reproducible selected evidence.

## Objective formulation and constraints

Let x be research design variables, s matched scenario. Report vector F(x,s) = (net DC kWh, conventional space heat displaced kWh, useful DHW heat displaced kWh, negative overheating degree-hours, negative incremental lifecycle cost). Compute displaced useful heat from matched conventional backup demand, not gross radiator output. Distinguish comparison against A00 (total alternative-system economics) from A01 and A02/A03 (incremental TEG/DHW benefit). Never count radiator energy and displaced backup as two benefits. Net DC subtracts parasitics once, including signed standby; do not credit heat-pump electricity savings as if COP=1. If electric water/space backup consumption or onsite DC is counted in bill cost, avoid adding its monetary value again. Cost model: wood, oil, electricity, maintenance, capital, replacement and discount-rate scenarios; unknown installed costs remain unknown rather than fabricated. Compare energy and cost separately and report incremental NPV only when inputs supported.

Use energy conservation, component temperature domain, physical heat-flow sign and finite-state limits as solver constraints. Prior 1000 W extraction/80 C supply screens remain numerical bounds only. Failed solves are not feasible labels. Zero-flow/stagnation/boiling/failure conditions are outside normal solver validity and must not be certified by ML. Independent qualified safety assessment covers pressure, expansion, scalding, potable isolation, combustion/draft/CO, electrical and structural issues.

## Verification and model promotion rules

1. Physics: preserve earlier accepted outputs. For unchanged reference models use existing 0.2% relative / 1e-6 absolute regression tolerance; compare modified equations against explicit baseline differences rather than force equivalence. Existing daily energy residual <1e-5 W, cycle drift <0.02 K and selected 120-to-60 s refinement <2% are numerical checks, not measured accuracy. Continuous weather simulation uses integrated storage change instead of forced daily periodicity.
2. Dataset: no silent dropping of failed cases; manifest counts attempted/solved/accepted/rejected, provenance, units, partition overlap check, seeds, source version and hashes. Repeated scenarios are correlated; report group-based metrics and uncertainty rather than treating rows as independent experiments.
3. ML: before ML03 test freeze, derive tolerances from decision margins and solver uncertainty. Proposed initial research screening targets (subject to documented preregistration): daily DC error MAE <=2 Wh, useful space displacement <=0.25 kWh/day, DHW displacement <=0.15 kWh/day, peak supply <=1 C, flow <=0.03 L/min, overheating <=3 K h/day, with subgroup 95th percentile errors reported; these are provisional engineering objectives, not achieved performance or safety criteria. Compare against trivial and direct solver baselines, report MAE/RMSE/R2 and subgroup errors. If errors exceed decision margins, use full solver; report no surrogate promotion. Check predicted energy closure and bounds; preferably learn residuals/physical states and calculate dependent energy outputs via conservation. Do not clip away violations and claim validity. Test OOD flag and abstention, including architecture/draw/temperature extremes. Calibrated physical uncertainty requires real data.
4. Search: start with direct-physics coarse sampling and nondominated ranking. Use validated surrogates only for candidate proposal, not final feasibility. Compare ML-assisted search against same budget direct search; record wall time and solver calls, rank correlation, regret and Pareto stability; use full-physics recomputation of every reported Pareto candidate. Unresolved cost or calibration inputs limit claims to conditional scenarios.
5. Release: reproducible clean environment, regression suite, documented dependencies, immutable source/data/model hashes, report with tables and plots cross-checked against artifacts. Independent reviewers and professional safety gates remain separate; no physical readiness inferred from computational acceptance.

## Immediate handoff — L10 / ML02 integration

Active task L10, entry: L06-R through L09 records, L10-BB review, L10-DHW numerical results, ML01 source. Inspect solver equations and freeze baseline comparisons. Implement flow-sensitive transient emitter/collector coupling in one shared module; test zero gradient, no draw, finite coolant flow, energy conservation, reverse-transfer approximation and timestep convergence. Compare radiator-only and DHW-enabled architectures under common scenarios and A01 matched controls. Quantify differences from older cold-plate/mean-water assumptions and separately record model limitations. Deliver models/optimize_l10.py, models/results/l10_*.csv and research/validation/L10.md (proposed paths). Only then produce ML02 grouped dataset with scenario manifests. On failure retain previous models/results, report exact failing cases, and remediate before advancing. No new training or physics execution in this planning pass.

## Evidence and governance

ROADMAP.md remains sole status authority; update it after each pass. Each validation record must include commands, runtime/dependencies, source refs, assumptions, input/output hashes, observed gate results, rejected cases, unresolved uncertainties and next pass. No invented measured data, validation, staffing or dates. No external publication or hardware changes without authorization. The existing unresolved low-flow model discrepancy, collector/material calibration, reverse conduction, L02 sign conflict, TE17 erratum and independent safety review remain open.
