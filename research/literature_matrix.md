# Literature matrix — Pass L04

Scope: electron-to-system energy conversion. DOI strings below are bibliographic candidates, not certified source-level crosswalks. Verification is tracked per source and version in the pass crosswalks below. Unlisted sources retain L01 candidate status. Historical sources are foundational provenance.

| ID | Mechanism | Source | DOI / locator | Type | Equation extraction target |
|---|---|---|---|---|---|
| TE01 | Electronic transport distribution and optimal thermoelectric transport | Mahan & Sofo (1996), The best thermoelectric | 10.1073/pnas.93.15.7436 | Primary theoretical paper | Transport integrals, energy distribution, optimization of figure of merit |
| TE02 | Semiclassical electronic band transport | Madsen, Carrete & Verstraete (2018), BoltzTraP2, a program for interpolating band structures and calculating semi-classical transport coefficients | 10.1016/j.cpc.2018.05.010 | Computational methods | Band velocities, relaxation time, transport moments |
| TE03 | Phonon heat transport | Callaway (1959), Model for Lattice Thermal Conductivity at Low Temperatures | 10.1103/PhysRev.113.1046 | Primary theoretical paper | Phonon scattering and lattice conductivity; low-temperature scope |
| TE04 | Thermoelectric material figure of merit | Snyder & Toberer (2008), Complex thermoelectric materials | 10.1038/nmat2090 | Review | Seebeck coefficient, conductivity, lattice/electronic thermal conductivity, ZT |
| TE05 | Thermoelectric compatibility | Snyder & Ursell (2003), Thermoelectric Efficiency and Compatibility | 10.1103/PhysRevLett.91.148301 | Primary theory | Relative current density and compatibility factor |
| TE06 | Reciprocal transport | Onsager (1931), Reciprocal Relations in Irreversible Processes. I. | 10.1103/PhysRev.37.405 | Primary theory | Linear irreversible thermodynamics and reciprocal coefficients |
| TE07 | Wood-stove generation benchmark | Ru et al. (2022), Materials 15(7), 2382 | 10.3390/ma15072382 | Experimental research | Compare measured module count, heat flux, temperatures and net electrical output; do not extrapolate to external barrel |
| TE08 | Passive thermosiphon cooling | Deasy et al. (2017), Simulation-driven design of a passive liquid cooling system for a thermoelectric generator | 10.1016/j.apenergy.2017.07.127 | Experimental and computational research | Natural circulation, parasitic load and coolant heat removal |
| TE09 | Natural convection | Churchill & Chu (1975), Correlating equations for laminar and turbulent free convection from a vertical plate | 10.1016/0017-9310(75)90243-4 | Primary correlation | Rayleigh, Prandtl and Nusselt numbers; vertical plate not a radiator bank |
| TE10 | Radiator emission | Caleffi, 2. Estimating Heat Emitter Output | https://www.caleffi.com/en-us/blog/2-estimating-heat-emitter-output | Engineering technical reference | Empirical output versus mean water-air temperature; verify original coefficient and units |
| TE11 | Thermoelectric generator impedance matching | Apertet et al. (2012), Optimal working conditions for thermoelectric generators with realistic thermal coupling | 10.1209/0295-5075/97/28001 | Primary theory | Finite hot/cold thermal contacts; optimize loaded rather than open-circuit gradient |
| TE12 | Bounded transport distribution | Maassen (2021), Limits of thermoelectric performance with a bounded transport distribution | 10.1103/PhysRevB.104.184301 | Primary theory | Bounded optimization of ZT and power factor; author preprint crosswalk L02 |
| TE13 | Semiconductor band gap and scattering | Sofo & Mahan (1994), Optimum band gap of a thermoelectric material | 10.1103/PhysRevB.49.4565 | Primary theory | Scattering-dependent optimum gap; abstract only |
| TE14 | Anisotropic carrier scattering | Ganose et al. (2021), Efficient calculation of carrier scattering rates from first principles | 10.1038/s41467-021-22440-5 | Primary computational research | Golden rule and four scattering mechanisms; HTML anchors L03 |
| TE15 | Acoustic deformation potential | Bardeen & Shockley (1950), Deformation Potentials and Mobilities in Non-Polar Crystals | 10.1103/PhysRev.80.72 | Primary theory | Historical mobility model; abstract only |
| TE16 | Electron–phonon interaction | Giustino (2017), Electron-phonon interactions from first principles | 10.1103/RevModPhys.89.015003 | Review | First-principles framework; linked erratum TE17 |
| TE17 | Correction to TE16 | Giustino (2019), Erratum: Electron-phonon interactions from first principles | 10.1103/RevModPhys.91.019901 | Erratum | Correction contents pending |
| TE18 | Limits of Matthiessen rule | Dugdale & Basinski (1967), Mathiessen's Rule and Anisotropic Relaxation Times | 10.1103/PhysRev.157.552 | Experimental research | Nonadditive bulk resistivity; abstract only |

| TE19 | Biomass MPPT and passive liquid cooling | Deasy et al. (2018), Electricity generation from a biomass cookstove with MPPT power management and passive liquid cooling | 10.1016/j.esd.2018.01.004 | Experimental research | Single-module passive cooling and MPPT; publisher highlights |
| TE20 | Net-power cooling optimization | Pfeiffelmann, Benim & Joos (2021), Water-Cooled Thermoelectric Generators for Improved Net Output Power: A Review | 10.3390/en14248329 | Review | Active versus passive cooling tradeoffs; abstract |

| TE21 | Fin-tube baseboard emission and pressure loss | Slant/Fin Fine/Line 30, document 30-10-3 | https://www.literature.mestek.com/dms/SlantFin/30-10-3.pdf | Manufacturer technical data | PDF p.4 hot-water ratings, visually verified; low-flow extrapolation unvalidated |

## Practitioner field evidence (not scholarly validation)

| ID | Topic | Source | Evidence class | Research use |
|---|---|---|---|---|
| RMH01 | Ash fouling, maintenance access and fuel-use observations | Huang (2019), [Being a Chimney Sweep with a Rocket Mass Heater](https://theartisthomestead.com/being-a-chimney-sweep-with-a-rocket-mass-heater/) | Self-reported household experience | [Field crosswalk](crosswalk/RMH01_maintenance_field_report.md); qualitative hypotheses only |

| RMH02 | Heater taxonomy, thermal mass and hydronic research lead | Langstraat, [Rocket Mass Heaters: 10 Things You Need to Know](https://commonsensehome.com/rocket-mass-heaters/) | Secondary practitioner article and comments | [Design crosswalk](crosswalk/RMH02_design_taxonomy.md); qualitative leads only |

## Verification passes

- [L02 electronic transport](crosswalk/L02_electronic_transport.md): TE01/TE02 identity corroborated, TE12/TE13 publisher identity checked; nine numbered anchor groups (eight visually verified, one text-only), two abstract anchors, and sign conflict C-L02-01. Original TE01 equations remain inaccessible. Journal-version equation equivalence and correction/retraction checks pending.

- [L03 electron scattering](crosswalk/L03_electron_scattering.md): five records, including one erratum; seven HTML equation anchors (visual PDF checks pending); normalized relaxation-time derivation and material-input requirements. C-L02-01 remains open.

- [L04 system optimization](crosswalk/L04_system_optimization.md): two new records, three previously unresolved locators resolved (TE08/TE10/TE11), six visually inspected preprint equation groups, one HTML formula and four claim anchors. Derived E13–E15 screening and system optimization framework. Full numerical and safety validation pending; electron/phonon research deferred, not removed.

- [L10-BB emitter review](validation/L10-BB.md): TE10 Formula 2-1 and TE21 rating data; steady numerical comparison; flow-sensitive thermal coupling and transient/DHW validation pending.

## Next verification gate

Inspect primary full text, record original equation identifiers and printed/PDF pages, normalize sign conventions and SI units, and establish explicit lineage only when supported. Separate candidate sources from verified equation anchors. No copyrighted PDFs are committed.
