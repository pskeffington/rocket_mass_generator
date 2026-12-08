# ML02-S — Expanded core thermal/electrical dataset

Status: ACCEPTED for synthetic data generation and initial ML03 benchmarking only. Base revision 308449d699d2d8c0b0cc372a63094da46dcb43bea72891cce8842811fc11c478. No measured training data, trained model, seasonal prediction or installation authorization.

## Sampling and separation

New fixed seed 20261208; independent 12 design and 12 scenario Latin-hypercube families. Design ranges: 8–20 modules (rounded), source R 0.03–0.16 K/W (unverified low-R sensitivity), load ratio 0.8–1.6, emitter scale 0.6–1.5, loss multiplier 0.8–2.2, masonry capacity 0.5–1.0 kWh/K, masonry conductance 37.5–75 W/K, emitter capacitance multiplier 0.8–1.2. Scenario ranges: constant outdoor -10 to 5 C, inlet 5–15 C, 0.5–1.5 US gpm during fixed draw intervals, interzone 100–200 W/K, film fraction 0.2–0.8, alternating split/reference synthetic energy input. Fixed fuel and efficiency inherited from L10. These are assumed ranges, not calibrated distributions. Emitter capacitance is proportional to scale times independent factor with nominal 0.09/0.03 kWh/K cast iron/baseboard; pressure loss varies independently, not a geometry-calibrated relation.

66 matched design/scenario pairs, each with heater-only, passive cast iron and passive baseboard (198 core rows: 66 controls + 132 CHP). Five preselected pairs add 12 optional cases each: two emitter types, finite-flow UA 100/400 W/K crossed with extra buffer 0/0.2 kWh/K; reservoir alternatives only with positive buffer and both UA levels. 60 optional rows, 36 training/12 validation/12 joint test, with five independent pairs total; insufficient for definitive DHW surrogate selection. Pump-assistance excluded from this core dataset. Matched heater-only control retains equal fuel, weather and draw; useful heating displacement is control backup minus CHP backup, not radiator output. No A00 conventional-only or hourly weather simulation in this pass.

| Partition | Design families | Scenario families | Pairs | Rows |
|---|---|---|---:|---:|
| Train | 0–5 | 0–5 | 36 | 144 |
| Validation | 6–8 | 6–8 | 9 | 39 |
| Joint test | 9–11 | 9–11 | 9 | 39 |
| Design-only stress | 9–11 | 0–1 | 6 | 18 |
| Scenario-only stress | 0–1 | 9–11 | 6 | 18 |

No repeated pair across partitions; joint train/validation/test disjoint on both axes. Single-axis stress tests deliberately share the other training axis and share held-out families with joint test; report separately, not as independent pooled tests. Core CHP-only counts 72 train, 18 validation, 18 joint, 12 design, 12 scenario. Controls are matched labels, not independent CHP examples. Optional pairs (0,0),(1,1),(2,2),(6,6),(9,9). Split manifest generated before simulation and retained unchanged. Do not use held-out performance for hyperparameter selection; only train/validation for development and freeze criteria before inspecting test predictions. Group-level sample size still modest; do not claim definitive model selection or calibrated uncertainty.

## Executed gates

258/258 accepted under numerical screens, no failed or outside-screen cases; 66 matched controls, unique row identities, input-domain assertions, pair/axis split checks, matched fuel/draw, inherited root, Carnot, conservation and convergence checks. Exact rerun of one training case for DC, radiator, backup and DHW. Maximum thermal energy residual 3.6970959627069533e-10 W, cycle drift 1.8977457543201126e-5 K. Five selected 120-to-60 s comparisons (four prespecified training cases including finite/reservoir DHW and the earlier L10-CORE-R balanced candidate) passed 2% criterion. Maximum relative errors DC 0.337028%, radiator 0.070436%, DHW 0.264524%, backup 0.0047425%; training checks use floors 1 Wh or 0.01 kWh for near-zero values. Balanced 16-module candidate reproduced previous 64.158565 Wh/day within 0.0001 Wh and passed refinement (0.337028% DC, 0.015406% radiator, 0.0001324% backup). Not all domain points refined. No physical validity inferred from numerical limits.

## Reproduction and provenance

Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0. Isolated local copies of L10 solver prefix, model and transient dependencies. No fresh clone or CI. Generator local SHA256 9ede54381b9c4431e4ff1fd9f50ab230361e6c3fdee95f2ebe70cb4b5dd81ed0; normalized FNV-1a d4331c4b matches fetched committed code, L10 prefix d55de16c matches fetched current code. Local model SHA256 651a088b641207b996777ac434256e113a33afc1875fc77ce7f1ae9699d29497, transient bd3faf65cc30b52fcd5bbd732405239b9390517e1bb92397a28b0cb5b769136f; inherited copies, not newly full-verified. First streaming launch failed, full synchronous attempt timed out without dataset, switched to atomic 18-row batches with original split unchanged. All 15 batches completed; first finalization failed JSON serialization of a NumPy Boolean, converted report fields to native Python types and reran finalization successfully without changing solver or sampled inputs. Batch cache input hashes/run IDs verified; use a fresh output/cache directory if changing solver revision or source to avoid stale cached results (cache does not independently validate code fingerprint).

From repo root:
```sh
for i in $(seq 0 14); do OPENBLAS_NUM_THREADS=1 python models/ml/generate_scaled.py --batch "$i" || exit 1; done
OPENBLAS_NUM_THREADS=1 python models/ml/generate_scaled.py --finalize
```
Run with assertions enabled. Generates ml02s_dataset.csv, ml02s_rejected.csv, ml02s_splits.json, ml02s_manifest.json alongside script. Dataset SHA256 ab95f41f9b48a2ff5ca330add3288a6602ff4c80bffe9a5d4b4260d569f9cc8e; split 4c061b3beb1cbbdeffcd671cbc5e328ba758e9c0ce21cb818d6603fcac26a720; local manifest/final log 21e39e1820faed272cca92828d0009305a6679683468873d8b00eb21e91ce982; rejection CSV 0fe1c25174da1d5a1bac6ba1ca2be1595e90ce862a2a5fe7880ba841569a7950. Generated large CSV and full split file not committed; generator and compact immutable split rule/hash in models/results/ml02s_manifest.json committed (not a byte copy of generated manifest; units in generator). Source commit 0dce47eab39e268f1a97ba74120485a8263a01a6fbdb9dadb4d5c52ddb0f3a3a; manifest commit feb78bd2110c9b19aaea8aca4beae7f3597fb75cd7aceb1da1acd187a8959190.

## Handoff

ML03 ready for initial tank-free model comparison, not promotion: use only core CHP rows, exclude identifiers, output-derived fields, matched control results as features unless separately computed at inference and documented; group metrics by family and separate holdouts. Prespecify thresholds from prior optimization pipeline and decision margins before test scoring; compare simple and nonlinear physics-aware surrogates, physical consistency, OOD abstention and speed. If errors exceed margins retain full solver and expand training/validation groups without recycling test into training. DHW exploratory only, keep structural labels separate. L11 continuous weather and economics, L13/L14 measured collector/emitter/hydraulic data and independent safety remain outstanding.
