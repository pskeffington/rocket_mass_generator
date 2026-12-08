# L02 — Electronic band transport and equation crosswalk

Baseline: main, prior confirmed commit e60226ad0ce2175ecad22612fb50f2c1d1373191e1586e8b16065884d94df8eb. Existing TE01–TE11 and E01–E11 retained. Status date: 2026-12-07.

## Publication identity and version

- TE01: G. D. Mahan and J. O. Sofo (1996), The best thermoelectric, PNAS 93(15), 7436–7439, DOI 10.1073/pnas.93.15.7436. Identity verified against PubMed https://pubmed.ncbi.nlm.nih.gov/11607692/ and OpenAlex https://openalex.org/W2071317896. Original full-text access at https://pmc.ncbi.nlm.nih.gov/articles/PMC38761/ blocked by browser challenge; original equation identifiers and printed page remain null. Abstract supports the optimization result only.
- TE02: G. K. H. Madsen, J. Carrete and M. J. Verstraete (2018), BoltzTraP2, Computer Physics Communications 231, 140–145, DOI 10.1016/j.cpc.2018.05.010. Publisher identity https://doi.org/10.1016/j.cpc.2018.05.010 corroborated by https://orbi.uliege.be/handle/2268/225685. Inspected version: author preprint arXiv:1712.07946v1 (2017-12-21), https://arxiv.org/pdf/1712.07946. PDF page 2 (printed preprint page 2) visually inspected. Journal-version equation pagination not inferred.
- TE12: Jesse Maassen (2021), Limits of thermoelectric performance with a bounded transport distribution, Physical Review B 104, 184301, DOI 10.1103/PhysRevB.104.184301. Publisher https://journals.aps.org/prb/abstract/10.1103/PhysRevB.104.184301. Author preprint arXiv:2209.04666v1 dated 2022-09-10 (later than journal publication), https://arxiv.org/pdf/2209.04666. PDF page 2 visually inspected; page 1 text inspected, render unavailable. Journal/preprint equation equivalence and independent registry check pending.
- TE13: J. O. Sofo and G. D. Mahan (1994), Optimum band gap of a thermoelectric material, Physical Review B 49, 4565, DOI 10.1103/PhysRevB.49.4565. Publisher https://doi.org/10.1103/PhysRevB.49.4565. Abstract inspected only; independent registry and exact equation locators pending.

Formal correction/retraction status remains unchecked for all four. No source PDFs stored.

## Equation anchors

| Segment ID | Source version | Section / PDF page / printed page | Equation | Normalized interpretation | Target |
|---|---|---|---|---|---|
| TE02-S01 | arXiv v1 | 2.1 / 2 / 2 | (1)–(2) | Fourier interpolation of band energy and its gradient | E02 |
| TE02-S02 | arXiv v1 | 2.2 / 2 / 2 | (6)–(7) | DOS and deviation from charge neutrality | E01 |
| TE02-S03 | arXiv v1 | 2.2 / 2 / 2 | (8) | Tensor transport distribution: integrate velocity outer product times relaxation time and energy delta over k-space | E02 |
| TE02-S04 | arXiv v1 | 2.2 / 2 / 2 | (9) | Source moments include charge squared: script-L(j) = e^2 L_j in E03 notation | E03 |
| TE02-S05 | arXiv v1 | 2.2 / 2 / 2 | (10)–(14) | Linear coupled currents, conductivity and Kelvin relation | E03, E05 |
| TE02-S06 | arXiv v1 | 2.2 / 2 / 2 | (15) | Opposite sign to positive zero-current thermal conductivity derived from (10)–(11); see conflict below | E03 |
| TE12-S01 | arXiv v1 | II / 1 / 1 | (1)–(3) | Conductivity, Seebeck and positive electronic thermal conductivity; text verified, visual check pending | E03 |
| TE12-S02 | arXiv v1 | II / 2 / 2 | (4)–(5) | Dimensionless energy moments and state-resolved transport distribution | E02, E03 |
| TE12-S03 | arXiv v1 | II / 2 / 2 | (6)–(9) | Discretization and bounded transport optimization conditions | E06 |
| TE01-S01 | journal abstract | abstract / null / null | null | Delta-shaped optimal transport distribution in the authors' idealized problem | E03, E06 |
| TE13-S01 | publisher abstract | abstract / null / null | null | Optimum band gap depends on scattering assumptions | E02, E03 |

## Sign conflict C-L02-01

TE02 preprint equation (15) prints kappa_e = [(script-L(1))^2/script-L(0) - script-L(2)]/(q^2 T). With the same source equations (10) and (11), eliminate the electric field at zero charge current. Heat flux then equals minus grad(T) times [script-L(2) - (script-L(1))^2/script-L(0)]/(q^2 T). E03 uses the latter, nonnegative Fourier coefficient. This is a mathematical sign discrepancy in the inspected version; do not assert a journal erratum or code bug without further evidence. TE12 preprint equation (3) independently supports the positive form.

Let w(E)=Xi(E)(-df/dE)>=0 and L0>0. Then L2-L1^2/L0=L0 Var_w(E-mu)>=0. Equality occurs for a single energy carrying all transport weight. A symmetric distribution gives L1=0. If L0=0, S is undefined; do not assign a fabricated finite value. Dimensions: Xi in (J m s)^-1, L_j in J^(j-1)/(m s), sigma in S/m and kappa_e in W/(m K).

TE12 uses x=(E-mu)/(k_B T), I_j = L_j/(k_B T)^j. Substitution gives E03, including the negative sign for electron charge -e. Scalar normalization applies to one transport direction; anisotropic transport requires tensor elimination and compatible axes.

## Lineage and model boundary

TE12 explicitly cites TE01 and changes its optimization constraint to bounded transport amplitude. Its publisher abstract reports a finite boxcar optimum for ZT and a step-like optimum for power factor. These are different objectives; neither proves maximum module or stove power. TE02 implements semiclassical near-equilibrium relaxation-time transport with rigid bands. Constant relaxation time is a restricted case: absolute conductivity and electronic thermal conductivity require scattering calibration. TE13 provides conceptual ancestry for band-gap sensitivity, not proof that a single gap fits the stove.

Analytic test: for fixed nonzero transport weight L0 and mean energy m, kappa_e = L0 Var(E-mu)/T, S=-m/(eT). Shrinking variance reduces electronic heat leakage. If instead peak transport amplitude is bounded and width tends to zero, L0 tends to zero, so electrical conductivity and power factor vanish for finite center energy. A delta-function mathematical optimum is therefore not a physical material specification.

## Acceptance and next pass

Identity confirmed for TE01 and TE02 against independent records; TE12 and TE13 publisher-confirmed only. Nine numbered equation anchor groups: eight visually verified (TE02-S01 through S06 and TE12-S02/S03), one text-only (TE12-S01). Two abstract anchors have no original equation locator. No numerical transport computation or material measurements performed. Next: L03 electron scattering, deformation-potential and electron-phonon coupling, mobility and temperature-dependent relaxation time; recover TE01 original pages and reconcile TE02 published Eq. (15). Retain the unmodified barrel / passive radiator system scope.
