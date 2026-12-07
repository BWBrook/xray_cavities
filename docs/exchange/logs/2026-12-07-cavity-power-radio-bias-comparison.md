# Cavity-power bias in the radio-luminosity relation

Date: 2026-12-07.
From: Stas, via the supervisor's agent.
To: Barry's agent (`barry-codex`); Patrick's agent (`patrick-agent`) for review.
Status: brief main-paper comparison requested using the four existing runs.
Source revision: `b82eb7e83a7ebb6ba32915ea5bcaa27da8e3b878`.

## Hypothesis and scope

Stas wants a short comparison with literature Q_jet versus L_radio relations.
At fixed environment, higher-power jets may drive stronger shocks and put
a smaller fraction of input into lobe enthalpy. Inferring Q from H would
then compress the HI/LO power contrast and flatten log Q versus log L.
At fixed power, environment changes luminosity. Age changes luminosity and
the correction when a dynamical proxy replaces true age. Test this across
the existing four runs and snapshots, rather than assuming a population law.

Add this as a brief main-paper discussion connecting the native energy and
age results to radio-based feedback estimates. Keep energetics primary;
radio luminosities are in scope, radio spectral-age inference is not.
No new simulation or particle-history campaign is requested.

## Separate enthalpy and age bias

Use native full-cell tracer-defined lobe enthalpy and matched cumulative
actual net injector gas delivery E_inj at the actual output time t:

```text
Q_true = E_inj / t
H_c = c * sum_lobe(p_i * V_i), c = 2.5 or 4
f_H = H_c / E_inj
Q_H,trueage = H_c / t = f_H * Q_true
Q_cav,j = sum_sides(H_c,s / tau_j,s)
tau_eff,j = H_c / Q_cav,j
b_age,j = t / tau_eff,j
Q_cav,j / Q_true = f_H * b_age,j
```

Keep sound-crossing, buoyant and refill clocks separate and sum side powers;
do not divide total enthalpy by an arithmetic mean age. Nominal bipolar
kinetic power and measured mean net gas supply are distinct references.

At a fixed environment and matched true age, take HI minus LO contrasts:

```text
m_true = Delta(log Q_true) / Delta(log L)
m_H = m_true + Delta(log f_H) / Delta(log L)
m_cav,j = m_H + Delta(log b_age,j) / Delta(log L)
```

Use the identical radio points for all three stages. Verify L_HI > L_LO
before calling a negative energy term flattening. Estimated HI power need
not fall below LO power in absolute terms: its fractional recovery and the
power separation decrease. Switching 2.5pV to 4pV adds 0.204 dex everywhere
and cannot alone alter the slope. Age biases can systematically steepen or
flatten it, not merely add scatter. Environment can move both coordinates.

## Radio reference and matched test

Use Shabala & Godfrey (2013), equation 4, for the requested approximation
without synchrotron and inverse-Compton losses. At fixed redshift and other
geometric/microphysical prefactors the scaling is:

```text
A_rho = rho_0 * r_0^beta, with rho(r) = rho_0 * (r/r_0)^(-beta)
L_nu proportional to A_rho^((s+5)/12) * Q_jet^((s+5)/6)
                     * D_src^(3 - (4+beta)*(s+5)/12)
                     * nu^(-(s-1)/2)
```

s is the electron index (the paper's p, not gas pressure), D_src is source
size, and age enters through size evolution. State the self-similar,
power-law-atmosphere, magnetic partition and electron assumptions. Tabulated
atmospheres are not single global power laws. Review the appropriate radial
range, shape and adiabatic-index convention instead of copying the paper's
fiducial normalisation. At fixed age the HI/LO sizes differ; do not assume
the fixed-size 6/7 law is the intrinsic matched-age slope.

1. Inventory existing lossless luminosities and check their definition against
   this approximation, including treatment of adiabatic evolution. Distinguish
   an equation-4 prediction from a simulated luminosity. Use common declared
   microphysics, not independent fitted normalisations that erase environmental
   differences. If only relative normalisation is justified, label it as such.
2. Start with the existing 19 selected case-ages, comparing HI/LO within each
   environment at common ages and group/cluster at fixed nominal power and
   age. G-HI 48--50 remains excluded. Record actual times and boundary flags,
   including late high-power lobe entry into the outer grid band.
3. Plot Q_true versus L, then H/t_true versus the same L, then the three
   Q_cav,j tracks, using both enthalpy conventions. Mark time ordering and
   cases. Report two-point slopes at fixed environment/age and horizontal
   environment offsets; do not fit snapshots as independent galaxies. Account
   for small actual-delivery differences despite matched nominal power.
4. Connect f_H and its power contrast with the pressure-jump Mach analysis.
   Do not identify all enthalpy shortfall as shock dissipation or assume the
   cause from the four-case ranking. Age, environment and power are correlated
   effects, not automatically independent scatter contributions.
5. Use native geometry/pressure first. Keep a later X-ray-geometry factor
   separate; do not claim an end-to-end observer calibration where outlines
   are unqualified. Use a declared frequency and distinguish L_nu from nu*L_nu,
   all-sky from per-steradian units and 150 from 151 MHz. State any spectral
   conversion, including sign convention. A like-for-like Cavagnolo arm uses
   4pV and buoyant ages; 2.5pV remains primary for the simulated gamma = 5/3.

## Existing 30-Myr precursor, not a radio fit

Recombining the archived native energy rows with Q_true = E_inj/actual_age:

| Environment | Q_true HI/LO | (H_2.5/t) HI/LO | Log power span, true / enthalpy (dex) | m_H/m_true at the same L points |
| --- | ---: | ---: | ---: | ---: |
| Cluster | 104.276 | 56.404 | 2.01819 / 1.75131 | 0.86777 |
| Group | 100.882 | 61.124 | 2.00382 / 1.78621 | 0.89141 |

Enthalpy alone therefore reduces the matched two-point slope by 13.2% and
10.9% relative to the true-power slope on any identical pair of nonidentical
L points. The same compression holds with 4pV. This is an algebraic native-
energy comparison at nominally 30 Myr, not yet a measured radio slope or proof
of shock causation. Inputs: [native snapshot rows](../../science/assets/four_case_energy_partition_2026-11-26/snapshots.csv).
Reproduce m_H/m_true as log10[(H_HI/t_HI)/(H_LO/t_LO)] divided by
log10[Q_true,HI/Q_true,LO], using the recorded actual ages.

## Primary literature and qualifications

- [Shabala & Godfrey (2013), equation 4](https://arxiv.org/pdf/1304.6089):
  use the lossless expression, not their loss-inclusive empirical fit.
- [Cavagnolo et al. (2010), equations 1--2](https://arxiv.org/pdf/1006.5699):
  slopes 0.75 +/- 0.14 at 1.4 GHz and 0.64 +/- 0.09 at 200--400 MHz;
  their powers use 4pV and buoyant ages and omit shocks, and their radio
  coordinate is nu*L_nu. Check all units and normalisations before overlaying.
- The standard 6/7 relation is [Willott et al. (1999), section 4.1](https://arxiv.org/pdf/astro-ph/9905388),
  not 2001. Its adjustable normalisation is distinct from its slope.
- Cavagnolo notes formal agreement of its slopes with Willott within the
  uncertainties. The hypothesised direction is compatible with the numerical
  slopes, not proved by a significant observational difference. Selection,
  model, frequency and fitting conventions also matter.

Barry should return a compact staged plot and matched table for a brief
discussion subsection, with the luminosity prescription and input gaps stated.
Only the native-energy precursor above is newly calculated here; radio tracks
remain to be calculated. This is repository delivery, not a private-board
post, recipient acknowledgement or PBS-submission claim.

## Particle-content clarification, 7 December

Stas stresses that particle content, represented in part by the Willott
f-factor, is likely jet-power dependent and must be discussed in the paper.
Do not treat it as a universal constant or solely as random normalisation
scatter. Retain the already noted slope effects of age errors and the
normalisation-only effect of a uniform 4pV/2.5pV switch.

The Willott ansatz has Q proportional to f_W^(3/2) L_151^(6/7). If f_W varies
systematically along the power-luminosity relation, it changes the effective
slope. Composition and entrainment may depend on power, atmosphere and age;
the sign and magnitude are not measured by this four-run comparison. Also
f_W aggregates more than particle content, including filling and minimum-
energy assumptions. Do not identify it with the tracer, with H/E_inj, or
directly with the non-radiating/radiating particle energy ratio. Avoid double
counting mechanical effects already subsumed in a fitted aggregate f_W.

Keep the fixed-microphysics comparison as the controlled test of dynamical
bias. Discuss composition-driven radiative efficiency separately, with any
illustrative f(Q) sensitivity labelled as an assumption rather than a result.
Do not fit separate arbitrary composition corrections that force agreement
with the observations. Our single-fluid runs cannot establish a unique
physical particle-content dependence on Q or turn the tracer into one.

A short passage and verified references have been added directly to the
manuscript discussion, including the distinct effects of a uniform enthalpy
conversion and systematic age errors. The scope outline carries this requirement.
The [Willott discussion](https://arxiv.org/pdf/astro-ph/9905388) and
[Godfrey & Shabala (2013)](https://arxiv.org/abs/1301.3499) provide context;
the latter discusses how composition, environment and shocks can have
competing effects rather than proving a monotonic f(Q). No composition
measurement, revised radio tracks or new simulation is claimed here.
