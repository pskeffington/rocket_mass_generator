# Equation inventory — Pass L01

Working normalized equations for research. These are not verbatim source transcriptions. Source-equation locators and independent bibliographic checks are pending. SI units; absolute temperature in kelvin. Elementary charge e > 0. Electron charge -e. No magnetic field; scalar isotropic transport unless otherwise specified.

## E01 — Electronic occupation (TE01, TE02)

f(E) = [1 + exp((E-mu)/(k_B T))]^-1

E and mu: energy and chemical potential (J); k_B: Boltzmann constant (J/K). The derivative -df/dE weights states near the chemical potential; it is nonnegative and integrates to unity across the real energy axis.

## E02 — Band velocity and scattering (TE02)

v_n(k) = (1/hbar) grad_k E_n(k)

Xi(E) = (1/V) sum_{n,k} tau_{n,k} v_x(n,k)^2 delta(E-E_n(k))

V: normalization volume (m^3); tau: relaxation time (s); v_x: directional group velocity (m/s). Sum includes spin multiplicity exactly once. Xi is defined without electric charge. Relaxation-time approximation; band and scattering inputs are material dependent.

## E03 — Electronic transport moments (TE01, TE02)

L_j = integral Xi(E) (E-mu)^j (-df/dE) dE
sigma = e^2 L_0
S = -L_1/(e T L_0)
kappa_e = [L_2 - L_1^2/L_0]/T

sigma: S/m; S: V/K; kappa_e: W/(m K), evaluated at zero electrical current. Requires L_0 > 0. Nonnegative Xi implies L_0 L_2 >= L_1^2 by Cauchy-Schwarz. Particle-hole symmetric Xi gives L_1=0 and S=0. A temperature gradient changes carrier occupation and produces an electrochemical potential gradient under open circuit; it does not create electrons.

## E04 — Phonon heat transport (TE03)

kappa_l = (1/3) integral C_omega v_g(omega)^2 tau_ph(omega) d omega

Isotropic kinetic approximation; C_omega is volumetric spectral heat capacity (J/(m^3 K) per angular frequency), v_g is group velocity and tau_ph is phonon relaxation time. Not claimed as the exact Callaway formula. Boundary, defect and phonon-phonon scattering require calibration. Heat is carried by both charge carriers and lattice excitations.

## E05 — Coupled constitutive relations (TE06, TE04)

J = sigma (E_field - S grad T)
q = Pi J - kappa grad T
Pi = S T
tau_Thomson = T dS/dT

J: A/m^2; E_field: effective electrochemical field V/m; q: W/m^2; Pi: V; kappa: W/(m K) at zero current. Kelvin relations assume reciprocal linear transport. Spatially varying S requires Thomson heat in the continuum energy equation. Fourier conduction alone cannot model the loaded module.

## E06 — Figure of merit (TE04)

ZT = S^2 sigma T/(kappa_e + kappa_l)
PF = S^2 sigma

Dimensionless ZT; power factor PF in W/(m K^2). Increasing electrical conductivity alone need not improve ZT. Bipolar heat conduction must be included when relevant.

## E07 — Constant-property module energy balance (TE05, TE07, TE11)

I = alpha (T_h-T_c)/(R_i+R_L)
Q_h = K(T_h-T_c)+alpha T_h I-I^2 R_i/2
Q_c = K(T_h-T_c)+alpha T_c I+I^2 R_i/2
P = I^2 R_L = Q_h-Q_c
eta = P/Q_h

alpha: effective module Seebeck coefficient (V/K); R_i,R_L: ohm; K: W/K; Q_h,Q_c,P: W. Temperatures in K. Constant properties, symmetric Joule heat split, no Thomson term. At fixed face temperatures R_L=R_i maximizes gross power; finite thermal contacts change the optimum.

## E08 — Thermal efficiency bound (TE04, TE05)

eta_C = 1 - T_c/T_h
eta_max = eta_C (sqrt(1+Z T_bar)-1)/(sqrt(1+Z T_bar)+T_c/T_h)

Ideal constant-property generator, with T_bar=(T_h+T_c)/2; not a general formula for arbitrary temperature-dependent properties. Efficiency optimum differs from maximum power optimum.

## E09 — Copper collector and thermal interfaces

R_cond = L/(k A)
R_contact = 1/(h_contact A)
Q_h = (T_source-T_h)/R_source

L in m, k in W/(m K), A in m^2, h_contact in W/(m^2 K), R in K/W. R_source includes finite barrel response, spreading and interfaces; copper conductivity alone cannot determine it. Preserve unmodified barrel.

## E10 — Passive coolant and radiator (TE08, TE09, TE10)

Q_water = m_dot c_p (T_supply-T_return)
Delta_p_buoy = g integral (rho_return(z)-rho_supply(z)) dz
Delta_p_loss = Delta_p_buoy at steady circulation
Q_rad = C_rad (T_water_mean-T_room)^n for T_water_mean > T_room

m_dot in kg/s; c_p in J/(kg K); pressure Pa. C_rad and n are radiator-specific empirical parameters; use measured or rated data. No pressure/boiling safety inference from steady equations.

## E11 — Whole-system objective

P_net = eta_converter P - P_pump - P_fan - P_controls
E_net = integral P_net dt

Optimize net energy subject to independently verified temperature, combustion, structural, hydraulic and safety constraints. Count useful radiator heat once in household heat balances.

## Validation status

Algebraic identity E07: subtracting Q_c from Q_h gives alpha DeltaT I-I^2 R_i=I^2 R_L. E03 positivity and E08 Carnot bound follow under stated assumptions. These are analytic checks only. No code execution, material calibration, physical testing or source-page verification is asserted in this record.

## Next pass

Extract exact source equations for TE01 and TE02 first; select a candidate thermoelectric material only after obtaining temperature-dependent S, sigma, kappa and module specifications. Add numerical integration and limiting-case tests before coupling to the residential model.
