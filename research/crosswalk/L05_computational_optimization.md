# L05 — Computational system optimization

Baseline L04 commit 5ab5718197e62fd6fe95922b726fd007ac8ccb4ac28a910d29ad697484899f3e. Scope: external removable collector, unmodified barrel, passive gravity circuit, upstairs cast-iron radiators. No new literature claims; L04 provides equation provenance.

## Reproduce

From repository root, using Python, NumPy 2.3.5 and SciPy 1.17.0 (versions used in the local rerun):
```sh
python models/rocket_chp_model.py
python models/rocket_chp_transient.py
python models/optimize_l05.py
```
Prior steady and transient source files imported. Local executions completed before recording results; repository CI not run. Generated full Pareto table is reproducible, not tracked; committed summaries in models/results/.

## Model and limits

Sweep 3 effective source resistances (0.06, 0.14, 0.26 K/W), 1–4 radiator banks of 3.25 m2 each, 1–24 modules, 35 logarithmically spaced load ratios (0.3–4). Nominal unloaded source 200 C, room 20 C, height 3 m. Preserve original constant-property module and hydraulic equations. Illustrative domain screens: heat input <=1000 W and supply <=80 C; neither is a certified safety limit. Module ratings, pressure drop, heat source resistance, thermal spreading, piping losses and building behavior uncalibrated. Rejected roots are unresolved, not physically disproven. Cost proxy $15/module + $75/radiator is assumed, not market pricing; excludes collector, fittings, labor, safety hardware. Compare nondominated configurations only within a given source-resistance case; cost of improving collector unknown. Radiator heat is delivered thermal power, not necessarily useful displaced household heat. No numerical global-optimality claim.

## Executed results

10,080 attempted; 9,186 accepted; 7 unresolved/rejected root solutions; 887 outside research screens. 2,751 nondominated grid points across three separate collector scenarios. Accepted points satisfy heat balance within 1e-4 W and Carnot inequality. Nominal two-radiator case: 8 modules, load ratio 1.182, 9.352 W net DC, 490.03 W radiator, analytical matching seed 7.45 modules and 1.191 ratio evaluated at solved operating point. Refining 35 to 141 load points at nominal geometry improved output by 0.00128%, same count. Seed is a retrospective comparison, not used to drive the root solver.

Optimized two-radiator case: 14 modules, 16.795 W net, 874.83 W radiator. Four-radiator case: 15 modules, 18.666 W net and 952.08 W radiator, maximum of tested grid. The 0.06 K/W source resistance is an assumed improvement, not a demonstrated collector design.

Prior nine-scenario transient model reran successfully. Step refinement (120 to 60 s) relative differences: radiator energy 0.007463%, DC energy 0.144494%, backup heat 0.00017485%. Energy balance and periodic equilibrium assertions passed. L05 grid remains steady-state; the transient model has not been optimized over the Pareto candidates. It neglects reverse conduction and uses assumed thermal capacitances and heat loss. Do not multiply steady-state peak power into annual output without a duty-cycle model.

## Next pass

Calibrate finite source thermal resistance from loaded/unloaded temperatures and heat flux; compare independently supported collector geometry. Obtain temperature-dependent module curves and salvage radiator rating/pressure loss. Extend transient model across the Pareto subset and use actual useful displaced heat, annual DC energy, and incremental cost. Add uncertainty ranges with explicitly measured or assumed distributions. Independently assess combustion and hydronic safety before any stove-connected trial. L02 sign conflict and TE17 erratum remain open. No physical prototype or safety certification.
