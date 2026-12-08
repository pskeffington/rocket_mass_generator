# Research and Development Roadmap

## Objective and scope

Develop a reproducible, literature-backed transient optimization model of an external barrel-top thermoelectric generator on a basement rocket mass heater, coupled to upstairs cast-iron radiators through passive natural circulation. Optimize daily and seasonal delivered net DC energy, actual conventional space-heating displacement, thermal comfort and incremental lifecycle cost at equal fuel input. Domestic water heating and additional water storage are optional extensions, not core requirements. Preserve the unmodified steel barrel. No construction or residential deployment authorization is implied.

Canonical branch: main. Prior L06 optimizer commit a436ad7330ab1799d291ce8be793545fb53dbb536b4e6409b2ace031fb6a049b. L06 results archive commit f50fe7652bb0240725ba40463a1a59f7da6f70a59220cdb0c38f7afcedea6918.

## Integrated optimization pipeline

[Optimization research pipeline](research/optimization_pipeline.md) defines the shared physics/data contract, matched architecture controls, objective vector, ML validation and full-solver candidate verification. This ROADMAP remains the sole pass-status authority.

## Milestone register

| Milestone | Outcome | Accountable role | Dependencies | Status |
|---|---|---|---|---|
| M01 / L01–L04 | Source-linked physical equations | Research lead | Primary literature | REVIEW |
| M02 / L05–L06 | Reproducible steady and daily transient baselines | Numerical modeling lead | M01 working equations | ACCEPTED (numerical baseline only) |
| M03 / L07–L10 | Equal-fuel transient optimization and heat distribution | Thermal modeling lead | L06-R acceptance | IN PROGRESS |
| M04 / L11–L12 | Weather-resolved robust seasonal optimization | Modeling lead | M03 | NOT STARTED |
| M05 / L13–L15 | Material, collector and radiator calibration with independent validation | Experimental research lead | Model interface freeze; safe test authorization | NOT STARTED |
| M06 / L16 | Research release and independent engineering decision | Project owner | M04, M05, safety review | NOT STARTED |

Roles are responsibilities, not claims of assigned personnel or independent agent execution. Project owner approves scope and release; independent technical reviewers assess numerical evidence and qualified professionals assess solid-fuel, hydronic, electrical, structural and code safety. No invented dates or budgets.

## Baseline and active pass

L06 grid: 36 cases, 36 archived screening passes; 0 C outdoor, 97.69036 kWh/day wood input, 120 s step. At assumed source resistance 0.06 K/W and four radiators, eight modules maximize archived DC energy (0.05542644 kWh/day), twenty maximize incremental heating displacement (2.10329611 kWh/day) and seasonal savings ($58.96846 above heater-only). These are sampled optima, not global or measured performance. Archive imported via parsed text, removing the parser-added index; L06-R independently reran local source copies matched to GitHub by normalized text fingerprint, reproduced the original local CSV byte-for-byte and matched the GitHub archive numerically. Fresh clone/environment and CI checks remain pending. L06-R numerical reproduction is ACCEPTED; all 36 L06 configurations, 12 L05 optima and nine earlier transient scenarios reproduced. See [validation record](research/validation/L06-R.md). L07 is ACCEPTED for restricted numerical research: 15 equal-fuel cases (14 within research screens), documented in [L07](research/validation/L07.md). L08 is ACCEPTED for restricted numerical research: 36 storage cases, all within existing numerical screens; [L08 validation](research/validation/L08.md). L09 is ACCEPTED for restricted numerical research: 36 electrical loading/converter cases, all within numerical screens; [L09 validation](research/validation/L09.md). User-directed L10-DHW extension completed numerical screening of 30 cases; [DHW validation](research/validation/L10-DHW.md). L10-BB preliminary steady emitter review documented in [L10-BB](research/validation/L10-BB.md). L10 unified transient comparison is ACCEPTED for restricted numerical research (57 cases, no rejected cases); [validation](research/validation/L10.md). Flow-sensitive cold-plate coupling and finite-flow DHW are implemented; physical low-flow calibration remains open. ML02 pilot dataset generation is ACCEPTED (126 cases); [validation](research/validation/ML02.md). ML02-S expanded dataset and stress holdouts are ACCEPTED for initial benchmarking; [validation](research/validation/ML02-S.md). ML03 is READY for initial tank-free comparison. Earlier results and code are preserved.

## Executable pass queue

| Pass | Work and deliverable (paths proposed) | Entry dependency | Acceptance gate | Status |
|---|---|---|---|---|
| L06-R | Inspect current code; pin dependencies; run original L05/L06 and transient control; compare archived CSV, add regression tests, configuration manifest and execution log under models/tests/ and research/validation/L06-R.md | Existing main code and archived data | All 36 unique configuration keys; same fuel and weather per comparison; reproduce archived key metrics within 0.2% relative (absolute 1e-6 kWh for near-zero); check energy residual <1e-5 W, drift <0.02 K, Carnot and 60 s refinement <2%; explain differences before accepting | ACCEPTED |
| L07 | Parameterize hypothetical heat-input schedules with equal integrated daily fuel; compare single and split thermal-input profiles and duration in models/optimize_l07.py | L06-R | Fuel integral equal within 0.1%; combustion efficiency held fixed and uncertainty disclosed; no physical firing prescriptions; compare peak/mean zone temperature, DC, displaced heat and incremental cost with heater-only and L06 | ACCEPTED |
| L08 | Sweep effective masonry heat capacity and heat-release conductance independently; characterize charge/discharge response in models/optimize_l08.py | L07 | Energy closure, cycle convergence, step refinement; isolate each parameter effect; no mass/geometry or structural rating inferred from effective capacitance | ACCEPTED |
| L09 | Compare fixed loads versus ideal variable-load tracking and converter-loss scenarios in models/optimize_l09.py | L07; E13/E07 | Electrical and thermal coupling retained; integrate delivered DC minus parasitics; report ideal tracking as bound, quantify gain over best fixed load; check zero-gradient and open-circuit limits | ACCEPTED |
| L10-DHW | Compare isolated domestic water preheat and effective buffer against matched radiator-only controls; models/optimize_dhw.py | L09; user extension | Equal fuel and draw; energy closure, temperature/demand bounds, 60 s refinement, signed incremental savings vs matched baseline | ACCEPTED (numerical screening only) |
| L10-BB | Compare baseboard and cast-iron emitter correlations and steady performance; models/review_baseboard.py | L09; user extension | Source identity and equation normalization; steady root and energy checks; low-flow hydraulic and transient comparison pending | REVIEW |
| L10 | Compare abstract interzone heat transfer and radiator capacities, including heater-only control, in models/optimize_l10.py | L08, L09 | Equal daily fuel; separately report radiator transfer, actual backup displacement and overheating degree-hours; no double counting; distinguish geometry from effective conductance | ACCEPTED (numerical only) |
| L10-PUMP | Compare optional pump assistance with passive control, battery SOC and grid fallback; [energy screening](research/validation/L10-PUMP.md) | L10; pump curve evidence | Coupled pressure/thermal balance, cyclic battery accounting, net electrical/thermal comparison and outage-domain limitations; independent safety gate | REVIEW (coupled numerical screening accepted; curve/outage gates pending) |
| L10-CORE | Tank-free CHP Pareto comparison; [validation](research/validation/L10-CORE.md) | L10, L10-PUMP | Matched controls, net DC, actual space displacement, comfort and refinement; no physical validation inferred | ACCEPTED (numerical screening only) |
| L10-CORE-R | Passive collector resistance, module loading and emitter sensitivity; [validation](research/validation/L10-CORE-R.md) | L10-CORE | Matched control, energy/roots/Carnot, prior regressions and selected refinement | ACCEPTED (numerical screening only) |
| L11 | Ingest documented hourly weather and fuel/electric price scenarios; run continuous seasonal simulation and Pareto comparison in models/optimize_l11.py | L10 | Source/timezone/missing-data manifest; preserve thermal state across days; compare held-out conditions and constant-weather baseline; report actual backup energy and annual DC separately | NOT STARTED |
| L12 | Global sensitivity and robust Pareto screening of uncertain source resistance, module coefficients, radiator capacity, envelope and costs in models/optimize_l12.py | L11 | Document ranges/provenance, reproducible sampling seed, convergence and rank sensitivity; avoid probabilistic claims from uncalibrated ranges; report scenario regret and nondominated designs within comparable cost assumptions | NOT STARTED |
| L13 | Collector and module parameter evidence: copper spreading/contact resistance, datasheet temperature-dependent properties, uncertainty and source crosswalk in research/calibration/collector.md | L06-R; can proceed independently of M03 | Measured or authoritative material data with units, operating limits, geometry and provenance; independently reviewed electrically heated bench-test protocol before experiments; no source-resistance target asserted achievable without evidence | NOT STARTED |
| L14 | Characterize passive radiator heat rejection and hydraulic resistance using documented ratings and a professionally approved non-combustion test plan in research/calibration/radiator.md | L13 or approved independent component plan | Separate measured and assumed coefficients, uncertainty, forward/reverse conduction behavior and flow limits; no hazardous heated-loop experimentation without approved safeguards | NOT STARTED |
| L15 | Calibrate on component data and validate against separate held-out observations in research/validation/L15.md | L13, L14 | Predeclare errors relative to measurement uncertainty; check heat balance, residual bias, parameter identifiability and domain bounds; report failed predictions without tuning to held-out data | NOT STARTED |
| L16 | Integrate model documentation, evidence manifest, reproducible release and independent go/no-go review in research/validation/L16.md | L12, L15, ML04, ML05 | Reproduce tagged revision on clean environment; independent technical review; separately obtain professional safety/code disposition before physical stove integration; release research only if deployment gate unresolved | NOT STARTED |

## Machine-learning research workstream

| Pass | Deliverable | Dependency | Gate | Status |
|---|---|---|---|---|
| ML01 | models/heating_ml.py; four-variant steady synthetic benchmark and [validation record](research/validation/ML01.md) | L10-BB, L10-DHW | Grouped holdout, solver balance and Carnot checks, target-specific errors; no field claim | REVIEW (benchmark executed) |
| ML02 | Flow-sensitive transient simulation dataset with weather, storage, water draw and matched controls | Accepted L10 physics gate / ML01 | Baseline regression or documented model discrepancy; energy closure, convergence and provenance | ACCEPTED (pilot only) |
| ML02-S | Expand grouped design/scenario coverage, vary UA and buffer independently, refine selected cases, freeze joint and single-axis holdouts | ML02 pilot | Adequate independent validation groups; complete provenance/units, no leakage, matched controls, rejection ledger, 60 s refinement; freeze ML03 test | ACCEPTED (synthetic dataset only) |
| ML03 | Compare constrained, polynomial and boosted surrogates | ML02-S | Separate group train/validation/test; predeclared target-specific accuracy, physical consistency, out-of-domain checks and speed benchmark | READY (initial benchmark only) |
| ML04 | Seasonal multiobjective optimization and verified Pareto candidates; conventional heating counterfactuals | ML03, L11–L12 | Full-physics recheck of selected candidates, ranking/regret and uncertainty | NOT STARTED |
| ML05 | Independent physical calibration and held-out measurements | ML04, L13–L15 | Calibrated uncertainty and independent engineering review; no deployment absent safety approval | NOT STARTED |

ML01 remains a preliminary surrogate benchmark. L10 numerical gate and ML02 pilot are accepted; ML02-S is next. Do not bypass unresolved physical calibration. Do not use synthetic labels to claim field accuracy or safe operation.

## Execution rules

For each pass: inspect baseline and relevant source evidence; make one scoped change, retain prior code/results; execute targeted tests and inspect outputs; write a pass report with commands, inputs, version, output hashes, tolerances, exceptions and commit; update status here only after gates pass. Use one active pass by default. On failure, log defect and retain prior accepted evidence; do not weaken tests or overwrite archived output. New output goes to models/results/ with explicit pass identifier. Keep simulation and physical validation separate. Numerical screens (1000 W thermal input and 80 C supply from L05/L06) are modeling bounds, not safety criteria. CI and independent reviews not yet demonstrated.

## Risk and decision register

| ID | Risk / decision | Owner role | Mitigation / gate | State |
|---|---|---|---|---|
| R01 | Fixed efficiency and burn partition do not model combustion dynamics | Thermal modeling lead | L07 models only hypothetical heat input; do not infer safe firing schedules | Open |
| R02 | Collector 0.06 K/W and module properties unmeasured | Experimental research lead | L13 provenance and calibration | Open |
| R03 | One-way heat transport neglects reverse conduction; ideal backup and fixed envelope coefficients | Modeling lead | L10–L15 sensitivity and calibration | Open |
| R04 | Passive coolant failure, boiling, expansion, leakage, CO, structural loads and code constraints | Qualified independent safety reviewer (unassigned) | Safety review required before physical integration; no improvised pressurized circuit | Blocking physical deployment |
| R05 | Cost proxy omits collector, labor, safety hardware and maintenance | Project owner | L11–L12 scenario estimates and incremental cost accounting | Open |
| R06 | L02 sign discrepancy and TE17 erratum; incomplete source verification | Literature reviewer | Maintain crosswalk and resolve before affected claims | Open |
| R07 | Numerical results reproduced in isolated local directory; clean clone/environment and CI pending | Numerical modeling lead | L06-R accepted for numerical baseline; fresh environment and CI remain release checks | Mitigated |
| R08 | Combustion-side ash fouling and maintenance downtime omitted; see [RMH01](research/crosswalk/RMH01_maintenance_field_report.md) | Modeling and experimental leads | L12 sensitivity and lifecycle costs; L13–L15 inspection access, independently sourced parameters and qualified review; no anecdotal training labels | Open |
| R09 | Practitioner design and hydronic leads do not establish efficiency, emissions or hydraulic performance; [RMH02](research/crosswalk/RMH02_design_taxonomy.md) | Literature and experimental leads | L13/L14 investigate primary Walker hydronic documentation and measured evidence; L12 justified sensitivity only | Open |
| R10 | Auxiliary pump may consume available DC and inhibit passive circulation; backup is not a safety guarantee | Thermal and electrical modeling leads | L10-PUMP coupled screening completed; actual curve, hydraulic sensitivity, outage feedback and independent failure/safety review; preserve passive heat rejection | Open |
| D01 | Prioritize transient energy rather than peak wattage | Project owner direction | Preserve electrical, heating, comfort and cost objectives separately | Recorded |
| D02 | Retain L04 system optimization priority; microscopic phonon research deferred, not deleted | Research lead | Carry forward source review and material uncertainty | Recorded |

## Handoff

Next pass means execute ML03: preregister decision thresholds and compare tank-free surrogates using the frozen ML02-S partition; report joint and single-axis stress tests separately. No promotion without error, physical-consistency, OOD and speed gates. Optional DHW remains exploratory. L11 seasonal work remains distinct. Follow the integrated pipeline; do not duplicate implementations. L09 is accepted for restricted numerical research. L08 is accepted for restricted numerical research. L07 is accepted for restricted numerical research. L06-R numerical baseline gate is accepted; physical validation and independent review remain outstanding. No hardware procurement, construction, live firing or deployment is authorized by this roadmap. Physical release remains blocked pending independent professional approval.

## Progress log

| Date | Pass | Evidence | Status |
|---|---|---|---|
| 2026-12-07 | L05 | models/optimize_l05.py and research/crosswalk/L05_computational_optimization.md; prior reported numerical results | REVIEW |
| 2026-12-07 | L06 | models/optimize_l06.py; models/results/l06_transient.csv; 36 rows and extrema inspected, parser-added index removed | REVIEW |
| 2026-12-07 | Roadmap | Sequenced pass register; active gate L06-R; no new simulation execution | READY |
| 2026-12-07 | L06-R | research/validation/L06-R.md; 36 L06 + 12 L05 + 9 earlier transient rows reproduced; 3 regression tests passed; dependency versions pinned | ACCEPTED (numerical only) |
| 2026-12-07 | L07 | research/validation/L07.md; 15 equal-energy profiles/configurations, 14 within domain; reference cases reproduced exactly; refinement passed | ACCEPTED (numerical only) |
| 2026-12-07 | L08 | research/validation/L08.md; 36 cases, masonry balance and five refinement cases passed; L07 baseline regression passed | ACCEPTED (numerical only) |
| 2026-12-07 | L09 | research/validation/L09.md; 36 cases, 12 time-step refinements, three reference regressions and limiting cases passed | ACCEPTED (numerical only) |
| 2026-12-07 | L10-DHW | research/validation/L10-DHW.md; 30 cases and nine refinement comparisons passed; component and hydraulic validation pending | ACCEPTED (numerical screening only) |
| 2026-12-07 | L10-BB | research/validation/L10-BB.md; 14 steady cases, seven within research screens; hydraulic decoupling limitation identified | REVIEW |
| 2026-12-07 | ML01 | research/validation/ML01.md; 2048 synthetic cases; 1536 training/512 held-out rows; two trained benchmark families | REVIEW |
| 2026-12-07 | Optimization pipeline | research/optimization_pipeline.md; architecture controls, data contract, model promotion and full-solver verification gates defined; no new execution | READY (L10) |
| 2026-12-07 | L10 | research/validation/L10.md; 57 unique cases, 3 legacy regressions, 5 time-step refinements passed; finite-flow DHW discrepancy documented | ACCEPTED (numerical only) |
| 2026-12-07 | RMH01 | research/crosswalk/RMH01_maintenance_field_report.md; practitioner source reviewed, maintenance risk recorded; no new execution | REVIEW |
| 2026-12-07 | RMH02 | research/crosswalk/RMH02_design_taxonomy.md; source taxonomy, EPA emissions qualification and hydronic lead recorded; no new execution | REVIEW |
| 2026-12-07 | ML02 | research/validation/ML02.md; 126/126 cases, disjoint partitions, 14 matched controls, structural exchanger uncertainty and deterministic repeat | ACCEPTED (pilot only) |
| 2026-12-08 | L10-PUMP | research/validation/L10-PUMP.md; archived L09 daily and input-period energy budget; no new simulation | REVIEW |
| 2026-12-08 | L10-PUMP-S | research/validation/L10-PUMP.md; 24 thermal cases, 72 electrical cases, 8 passive regressions and 3 refinements passed; actual hydraulic and outage gates pending | ACCEPTED (numerical screening only) |
| 2026-12-08 | L10-CORE | research/validation/L10-CORE.md; 17 cases and three refinements passed; optional DHW excluded from core objectives | ACCEPTED (numerical screening only) |
| 2026-12-08 | L10-CORE-R | research/validation/L10-CORE-R.md; 19/19 solved, 4 reference regressions and 3 selected refinements passed; optimistic collector target unverified | ACCEPTED (numerical screening only) |
| 2026-12-08 | ML02-S | research/validation/ML02-S.md; 258/258 cases, 66 matched controls, frozen split hashes, 5 refinements passed, no model training | ACCEPTED (synthetic dataset only) |
