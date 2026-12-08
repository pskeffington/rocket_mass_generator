# L03 — Electron scattering and relaxation time

Baseline: L02 commit 29bfd9cc1605cbd73b63498c89805e606a17a61fa276c39649918b820f2ab70c; 13 existing references. Preserve E01–E11 and conflict C-L02-01.

## Source identity and anchors

| ID | Bibliography and source | Verification | Anchor |
|---|---|---|---|
| TE14 | Ganose, A. M., Park, J., Faghaninia, A., Woods-Robinson, R., Persson, K. A., & Jain, A. (2021). Efficient calculation of carrier scattering rates from first principles. Nature Communications 12, 2222. https://doi.org/10.1038/s41467-021-22440-5 | Version of record dated 2021-04-13; publisher HTML and PubMed PMID 33850113; Lawrence Berkeley National Laboratory and UC Berkeley affiliations | Results: Computationally efficient matrix elements |
| TE15 | Bardeen, J., & Shockley, W. (1950). Deformation Potentials and Mobilities in Non-Polar Crystals. Physical Review 80, 72. https://doi.org/10.1103/PhysRev.80.72 | APS abstract; Bell Telephone Laboratories; independent registry pending | Abstract only |
| TE16 | Giustino, F. (2017). Electron-phonon interactions from first principles. Reviews of Modern Physics 89, 015003. https://doi.org/10.1103/RevModPhys.89.015003 | APS and Oxford institutional record; review; University of Oxford | Abstract only; linked erratum TE17 |
| TE17 | Giustino, F. (2019). Erratum: Electron-phonon interactions from first principles. Reviews of Modern Physics 91, 019901. https://doi.org/10.1103/RevModPhys.91.019901 | Linked by APS and Oxford; correction notice, not independent research | Correction contents pending |
| TE18 | Dugdale, J. S., & Basinski, Z. S. (1967). Mathiessen's Rule and Anisotropic Relaxation Times [publisher spelling]. Physical Review 157, 552. https://doi.org/10.1103/PhysRev.157.552 | APS abstract; National Research Council, Ottawa; independent registry pending | Abstract only |

Source URLs: https://www.nature.com/articles/s41467-021-22440-5 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC8044096/ ; https://pubmed.ncbi.nlm.nih.gov/33850113/ ; https://ora.ox.ac.uk/objects/uuid%3Ae13a9bf6-0fc0-4c49-b3a1-d27bc0a104cd ; https://hackingmaterials.lbl.gov/amset/scattering/ (implementation documentation, not a separate peer-reviewed paper).

TE14 publisher PDF unavailable in this pass. HTML and PMC text anchor equation numbers; printed and PDF pages null, visual verification pending. TE15–TE18 exact equation locators null. Formal correction/retraction checks pending except known TE16 erratum. No PDFs committed.

| Segment | TE14 source equation | Interpretation | Target |
|---|---|---|---|
| TE14-S01 | (1) | Elastic golden-rule transition rate | E02, E12 |
| TE14-S02 | (2) | Strain-dependent Khan–Allen coupling | E12 |
| TE14-S03 | (3) | Christoffel eigenproblem for acoustic modes | E12 |
| TE14-S04 | (4) | Acoustic deformation potential matrix element | E12 |
| TE14-S05 | (5) | Piezoelectric scattering matrix element | E12 |
| TE14-S06 | (6) | Polar optical phonon interaction | E12 |
| TE14-S07 | (7) | Screened ionized-impurity interaction | E12 |

All seven groups are text anchors; not visually verified PDF equations. Eq. (4)/(6) locators follow the published sequence; retain provisional until complete rendered inspection. TE14 explicitly discusses Bardeen–Shockley (TE15) as historical deformation-potential theory; it extends rather than exactly adopts the isotropic model. TE16 is conceptual ancestry/review; no direct implementation claim. TE18 provides empirical counterevidence to indiscriminate Matthiessen-rule application, not measurements on Bi2Te3.

## Normalized working derivation (E12)

For elastic weak scattering between discrete normalized states i,j, the golden-rule kernel is W_ij=(2*pi/hbar)|g_ij|^2 delta(E_i-E_j). Here g has energy units, delta inverse-energy units, and W has rate units after final-state integration. Inelastic phonon scattering requires energy shifts of plus/minus hbar*omega and Bose occupation factors N and N+1, together with the appropriate electronic occupation factors in the collision operator. A spectral lifetime is not automatically a momentum transport lifetime.

For isotropic elastic scattering with equivalent speeds on an energy shell, 1/tau_tr(i)=sum_j W_ij(1-cos(theta_ij)), with theta the angle between velocities. Forward scattering contributes little to momentum relaxation. General anisotropic or inelastic scattering requires the linearized collision equation or a justified approximation; no universal angular factor.

Independent rates may be added state-by-state within an appropriate relaxation-time approximation: tau_eff^-1=sum_s tau_s^-1. This does not imply that measured bulk resistivities or mobilities necessarily obey Matthiessen's rule. TE18 reports departures in dilute alloys and strained metals.

Under a single isotropic parabolic band, constant mass m*, and an energy-independent transport lifetime, mobility mu_d=e*tau_tr/m* and sigma=n*e*mu_d. For energy-dependent lifetime, use E02–E03 integrals. Do not confuse chemical potential mu with mobility mu_d. In 3D, the parabolic DOS scales as sqrt(epsilon) and velocity squared as epsilon, where epsilon=E-E_c>0. Consequently Xi(E) scales as epsilon^(3/2)*tau(E).

Illustrative acoustic equipartition limit: isotropic elastic deformation potential with fixed elastic properties yields rate proportional to T*sqrt(epsilon), hence tau proportional to T^-1*epsilon^-1/2. This is an original simplified scaling derivation from golden-rule DOS and coupling proportional to T; not an exact transcription of anisotropic TE14. At fixed reduced chemical potential, nondegenerate carrier averaging gives mobility proportional to T^-3/2; fixed carrier concentration is a different constraint, and real materials may exhibit multiple scattering mechanisms.

## Sensitivity and analytic checks

If tau(E,T) is multiplied uniformly by c>0 at fixed band structure, T and chemical potential, all L_j scale by c. Then sigma and kappa_e scale by c, S is invariant, and PF scales by c. ZT increases with c if lattice thermal conductivity is fixed positive, but saturates at S^2*sigma*T/kappa_e when kappa_e>0. This does not imply proportional stove power: module thermal resistance and load change.

For an illustrative constant-property fixed-temperature module only: halving tau doubles leg electrical resistance if geometry and carrier concentration are fixed, so matched-load gross power halves if Seebeck voltage is unchanged. This ignores contact resistance and the coupled thermal response. It is not a material measurement.

TE14 published benchmark: 23 semiconductors; reported Spearman mobility correlation 0.93 vs 0.52 under constant relaxation time. These are authors' cross-material validation results, not an independent replication or a Bi2Te3-specific performance guarantee. AMSET documentation identifies inputs for acoustic, piezoelectric, polar optical and ionized impurity mechanisms. No AMSET or DFT run performed.

## Required material input schema

Composition and crystal phase; band energies and k-grid; carrier type and concentration; temperature grid; elastic tensor; deformation potential tensor; static and high-frequency dielectric tensors; relevant phonon energies; impurity concentration/charge and screening model; piezoelectric tensor when symmetry permits; scattering approximation; orientation and uncertainty; measured sigma, S, total thermal conductivity and Hall data for calibration. Keep Hall mobility distinct from drift mobility. Require units, specimen provenance, source locator, and measured versus computed tags. No coefficients populated without material evidence.

## Carry-forward and gates

C-L02-01 remains open; original TE01 full text not recovered. L03 establishes source-linked working scattering equations and analytic limiting checks only. TE14 PDF visual inspection, TE17 correction contents, independent registry checks for TE15/TE18, numerical transport and material calibration remain open. Next L04: phonon dispersion and lattice thermal conductivity, Callaway limitations, normal/Umklapp, boundary and defect scattering, modern phonon BTE. No change to barrel, cooling or household model assumptions.
