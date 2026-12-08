# L04 — System optimization research

Baseline: canonical L03 matrix (18 records), last confirmed commit 7f1b08f897149257380cb0b75cbe17fbd592daae54436d56a5c5f20c0527e0f3. Scope redirected by user to system optimization. Phonon transport research deferred, not removed. Retain external removable collector, unmodified barrel, basement heater, upstairs cast-iron radiator, passive cooling baseline. Research only; no installation approval.

## Sources and version-specific anchors

- TE11: Y. Apertet, H. Ouerdane, O. Glavatskaya, C. Goupil, P. Lecoeur, Optimal working conditions for thermoelectric generators with realistic thermal coupling, EPL 97 (2012) 28001, DOI 10.1209/0295-5075/97/28001. Publisher identity and arXiv author version corroborated; independent bibliographic registry pending. Affiliations: Universite Paris-Sud/CNRS, CNRT Materiaux, Renault, CRISMAT (as listed in publisher record). Published 2012-01-04. Inspected arXiv:1108.6164v3 dated 2011-12-17, https://arxiv.org/pdf/1108.6164, PDF pages 3–5, printed p-3–p-5. Journal equation equivalence pending. Publisher links 2013 comment EPL 101 68007; authors' reply arXiv:1304.1051 (DOI 10.1209/0295-5075/101/68008 reported by repository/search records). Debate not yet reconciled. Not an erratum claim.
- TE08: M.J. Deasy, N. Baudin, S.M. O'Shaughnessy, A.J. Robinson, Simulation-driven design of a passive liquid cooling system for a thermoelectric generator, Applied Energy 205 (2017) 499–510, DOI 10.1016/j.apenergy.2017.07.127. Publisher and RePEc handle RePEc:eee:appene:v:205:y:2017:i:c:p:499-510 corroborate identity; 2017-11-01 issue. Abstract/highlights only. Single-phase passive thermosiphon, open reservoir heat sink, fin geometry study and single-module experimental validation. Not a cast-iron building loop. PDF page/equation null.
- TE07: X. Ru, G. Li, Y. Zheng, W. Guo, Y. Tang, Experimental Investigation on High Capacity Stove-Powered Thermoelectric Generator Incorporated with a Novel Heat Collector, Materials 15 (2022) 2382, DOI 10.3390/ma15072382. Publisher and PMC9000151 verified, 2022-03-23, Zhejiang University of Science and Technology. HTML section 3.2 and Fig. 5 text reference: 137 W gross, 119 W after pump draw, 113 W load power maxima; do not assert maxima occur simultaneously. Abstract reports 3.12% TE efficiency at 140 K differential. Four W-shaped copper combustion walls, 40 modules. Integrated collector violates current no-barrel-modification constraint; transferable lesson is heat spreading, not the geometry or claimed power. PDF pages/figure visual pending.
- TE10: Caleffi, 2. Estimating Heat Emitter Output, https://www.caleffi.com/en-us/blog/2-estimating-heat-emitter-output, engineering technical reference, section Estimating Heat Output of Cast Iron Radiators, Formula 2-2 (HTML; no page). Formula verified; not a peer-reviewed study. Exact revision date not established.
- TE19: M.J. Deasy, S.M. O'Shaughnessy, L. Archer, A.J. Robinson, Electricity generation from a biomass cookstove with MPPT power management and passive liquid cooling, Energy for Sustainable Development (2018) 162–172, DOI 10.1016/j.esd.2018.01.004. Publisher and institutional proof/preprint landing result corroborate title/authors; independent registry pending. Trinity College Dublin and United Purpose per proof. Publisher highlights report 5.8 W maximum from a single sub-8 W rated module; measurement boundary, exact equations and pages pending. Do not treat as 5.8 W continuous battery-delivered output.
- TE20: B. Pfeiffelmann, A.C. Benim, F. Joos, Water-Cooled Thermoelectric Generators for Improved Net Output Power: A Review, Energies 14 (2021) 8329, DOI 10.3390/en14248329, 2021-12-10, Dusseldorf University of Applied Sciences and Helmut Schmidt University. Publisher abstract inspected; independent registry and full-text anchors pending. Review favors optimized active water cooling in the surveyed systems; this does not settle the low-power gravity-loop comparison.

Correction/retraction registry checks pending. No source PDFs stored. L02 sign conflict C-L02-01 and TE17 erratum contents remain open.

## Equation/claim crosswalk

| Anchor | Source locator | Normalized interpretation | Target |
|---|---|---|---|
| TE11-S01 | arXiv v3, p-3/PDF3, Eq.4 | Loaded conductance K=K0+alpha^2*Tmean/(Ri+RL) | E07, E09 |
| TE11-S02 | arXiv v3, p-3/PDF3, Eqs.7–8 | Hot and cold heat rates with symmetric Joule split | E07 |
| TE11-S03 | arXiv v3, p-3/PDF3, Eqs.10–12 | Approximate temperature divider and effective Thevenin resistance | E09 |
| TE11-S04 | arXiv v3, p-4/PDF4, Eqs.13–15 | Maximum-power electrical load and power | E11 |
| TE11-S05 | arXiv v3, p-4/PDF4, Eqs.16–20 | Joint thermal/electrical matching | E11 |
| TE11-S06 | arXiv v3, p-5/PDF5, Eq.23, Fig.3 | Approximate efficiency optimum distinct from power optimum | E08 |
| TE10-S01 | HTML Formula 2-2 | Empirical cast iron emission coefficient, exponent and EDR area | E10 |
| TE07-S01 | HTML section 3.2, Fig.5 textual reference | Gross, pump-adjusted and load power distinguished | E11 |
| TE08-S01 | publisher abstract/highlights | Passive single-phase thermosiphon feasibility, single TEG | E10 |
| TE19-S01 | publisher highlights | Integrated MPPT and passive cooling feasibility | E11 |
| TE20-S01 | publisher abstract | Active cooling may increase net power; comparison required | E11 |

Six visually inspected preprint anchor groups, one HTML numbered formula, four HTML claim anchors (including TE07 section). No journal page equivalence inferred. All connections to our implementation are proposed applications or derived relationships, not evidence that source authors studied rocket mass heaters.

## E13 — First-order joint optimization (derived adaptation)

Let z=alpha^2*Tmean/(Ri*K0), m=RL/Ri, Kext=1/(Rhot+Rcold). For N identical modules in thermal parallel and electrically equivalent matching, K0_array=N*K0_module; z is invariant with N at fixed mean T and identical modules. Loaded K_array=K0_array*(1+z/(1+m)). With negligible extracted power relative to heat flow, DeltaT_module approximately DeltaT_reservoir*Kext/(Kext+K_array). Apertet Eq.14 gives m_opt=1+z/(1+Kext/K0_array). Simultaneous Eq.18–19 gives N_cont=Kext/(K0_module*sqrt(1+z)), m=sqrt(1+z). This is a screening seed, not a discrete/global optimum. Array wiring must be reflected in equivalent Ri and RL. Exact hot/cold balances E07 must be solved separately because Qh-Qc=P, unlike the heat-divider approximation. Hold physical geometry, parasitics, temperature ratings and finite barrel response in the full optimization.

Limiting checks: z->0 yields zero thermoelectric power; m->1 in ideal contacts for fixed array; Kext=0 yields no power; N->infinity at fixed finite Kext collapses module gradient and gross power tends to zero if modules identical. Units: Kext W/K, Rhot K/W, m and z dimensionless. Nonlinear radiator and circulation mean Kext is an operating-point equivalent, not a constant hardware property.

## E14 — Radiator sizing and marginal returns

Caleffi Formula 2-2: Q_Btu/h=0.3748*A_ft2*(Tw_F-Troom_F)^1.3. SI conversion C=0.3748*0.293071*10.7639*1.8^1.3 approximately 2.54 W/(m2 K^1.3). A is total section rating surface, not frontal area. For positive heat rejection Q, Tw-Ta=(Q/(C*A))^(1/1.3). At fixed Q, increasing A by factor 2 reduces the water-air approach by 2^(-1/1.3)=0.587. At Q=500 W and A=6.5 m2, approach about 13.8 K; doubling A to 13 m2 gives about 8.1 K. These conditional values ignore flow-dependent plate approach, piping losses and radiator rating uncertainty. No hydrostatic/boiling/failure safety conclusion.

## E15 — Optimization research design

Compare heater-only control, removable collector/TEG/passive radiator baseline, improved collector, increased radiator area, independently matched modules, and assisted cooling only if safe and positive incremental net energy. Optimize annual delivered DC energy and useful displaced heat as separate objectives; cost and basement overheating are additional objectives/constraints. At fixed state, active cooling must satisfy eta_converter*(P_gross_active-P_gross_passive)>P_aux_active-P_aux_passive. Integrate over the transient cycle for actual comparison. Do not double count radiator heat or converter heat. Do not treat more heat extraction as automatically beneficial for combustion.

Priority 1: measure unloaded and loaded barrel thermal response, heat flux and contact/spreading resistance. Compare short broad copper block vs plate with distributed modules; no barrel modifications. Priority 2: measure salvage cast-iron section ratings, pressure drop and passive heat rejection on a separately engineered non-combustion test rig. Priority 3: obtain temperature-dependent module curves and load sweeps; compare E13 screening against exact E07. Priority 4: compare equal fuel input building energy balance with heater-only control and measure useful upstairs heat. Priority 5: independently assess combustion and hydronic hazards before any physical stove integration. Failure modes include loss of flow, boiling, expansion, leakage, overheating and CO. Do not translate the model into construction specifications without independent professional review.

Acceptance: equation provenance and analytic limits documented; source identity checked as stated. Numerical solver, experimental calibration, CFD, combustion safety and installation approval not performed. Previous conversational simulations not yet imported or independently reproduced. Next L05-system: import prior model, implement E13 as initial guess, verify discrete exact solver against analytical limiting cases, build a constrained Pareto sweep and uncertainty ledger. Carry forward C-L02-01 and phonon research.
