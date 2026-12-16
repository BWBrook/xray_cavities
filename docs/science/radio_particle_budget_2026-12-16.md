# Radio particle content and the low-energy cut-off

16 December 2026. Literature assessment and analytic sensitivities, not new
PRAiSE luminosities or a recalibration of the paper's radio tracks.

**Reference setup.** Four C/G, HI/LO runs; nominal bipolar kinetic powers
`2e45/2e43 erg/s`. The production grid is stretched Cartesian,
`960 x 960 x 1014`, over `400 x 400 x 500 kpc`, with 0.05-kpc central cells.
Hydrodynamic timesteps are adaptive; they were not remeasured here. Radio
histories have 0.01-Myr sampling. The comparison retains 19 case-ages at
10-Myr intervals; G-HI/50 is excluded for boundary interaction. Radio uses
`s=2.2`, `eta=0.03`, `gmin=500`, `gmax=100000`, `z=0.05`, and both lossless
and full-loss branches at 0.15/0.5/1.4/4.5/15 GHz. Lobe geometry still uses
whole cells with `tr1 > 0.001`, not tracer-weighted volumes.

## Supervisor clarification

Observers should estimate **atmospheric pressure outside the cavity**, not
use the simulated lobe's internal pressure as an observable. When a weak
shock or cold front is missed, particularly in projection, an estimate from
undisturbed gas slightly ahead of the compressed layer is reasonable. Keep
the existing initial-atmosphere pressure substitution as a motivated proxy,
but distinguish pressure at a centroid from a measurement just upstream of
a front. Do not present the numerical substitution as a universal observer
error. Stas accepts the tracer comparison and the power-radio ratio plots.

## What the pressure literature establishes

[Croston et al. (2008)](https://arxiv.org/abs/0802.4297) find pressure
deficits ranging from approximate balance to a factor of about 70 in their
FR-I sample, with a morphological dependence. [Croston & Hardcastle
(2014)](https://arxiv.org/abs/1312.5183) favour entrained, heated material
for the missing pressure in 3C 31 and Hydra A; particle number or jet mass
fraction alone does not specify this component's pressure.

[Croston, Ineson & Hardcastle (2018), Table 2 and section
2.2](https://doi.org/10.1093/mnras/sty274) give the following population
constraints at the lobe midpoint:

| Population and field assumption | Median radiating-plus-field pressure / external pressure |
| --- | ---: |
| FR-I, equipartition with no unseen particles | <0.13 |
| FR-I, field of 0.4 times the no-proton equipartition field | <0.34 |
| FR-II, inverse-Compton-constrained field, no unseen particles | >1.4 |

The first two imply external-to-inferred pressure ratios exceeding about
7.7 and 2.9, respectively. Their characteristic inferred energy ratios
`kappa = U_nonradiating/U_e` are about 9 and 3.4. These are not radio dimming
factors. The FR-II results do not require an energetically dominant unseen
component; this is not proof that every FR-II has exactly zero baryons.

**Field-consistent baseline, confirmed by Stas:** our adopted FR-II-derived
sub-equipartition field assumption corresponds to Croston's second scenario,
so use **kappa about 3.4 (roughly 3)** as the FR-I literature reference.
The value about 9 belongs to the different equipartition assumption; it is
not an equally applicable upper baseline for our chosen field model. The
approximately eightfold equipartition pressure deficit is also distinct
from kappa. This is a population-informed composition prior, not a
measurement of the simulated lobes. Gamma_min remains 500.

**A power-only law is not established.** The 27 FR-I pressure sources in
Croston's Table 1 have no name matches to the 37 FR-IIs in [Ineson et al.
(2017), Table 1](https://arxiv.org/abs/1701.05612). That paper does not supply
the missing independent FR-I powers. The source lists and zero-match check
are retained in [audit.json](assets/radio_particle_budget_2026-12-16/audit.json).
FR classes overlap in power and depend on environment. It would therefore
be misleading to fit a universal kappa-versus-power law from these tables,
or to obtain FR-I powers from radio luminosity and then claim an independent
test of the radio correction.

## Proposed correction experiments

Use a **morphology- and environment-dependent sensitivity**, not a fitted
empirical correction. Let `chi = P_nonradiating/P_e`, with `P_e` the pressure
of the radiating leptons. At fixed total pressure and fixed magnetic field,
allocating pressure to this extra component gives

\[
L_{\nu,\mathrm{new}}/L_{\nu,\mathrm{pair}}=1/(1+\chi).
\]

This is a controlled pressure-budget prescription, not an identification
of the observed pressure deficit with a luminosity factor. With unchanged
field and electron histories it changes their normalization, not their
radiative loss rates. Keep the previously measured delivery, enthalpy and
ages unchanged when illustrating this radio-axis effect.

| Case | Working energy-ratio prior kappa under the adopted field assumption | Interpretation |
| --- | --- | --- |
| G-HI | 0 | Stas' FR-II-like, pair-plasma reference; no missing-pressure correction |
| G-LO | 0 to about 3.4 | Uncertain entrainment; retain the uncorrected possibility |
| C-LO | About 3.4 | Main FR-I-like composition reference; retain kappa=0 as the explicit control |
| C-HI | 0 to about 3.4, conditional | Do not classify solely from power; review morphology/entrainment |

Convert the **energy** prior kappa to pressure before calculating a radio
factor, retaining an explicit equation of state and field prescription.
The original analytic grid in audit.json contains `chi=3.4` and `9`, which
give fixed-field luminosity factors 0.23 and 0.10. Those are pressure-ratio
illustrations, not an adopted kappa=3.4-to-9 range for the chosen field.
The kappa=9 literature case is retained above only to explain the different
equipartition assumption. No correction has been applied to the archived
radio luminosities. A continuous dependence on power would require separate
environment/morphology endpoints; its slope is not constrained by these
data, so the four-case prior table is preferable to a fitted universal law.

There are three important qualifications:

- Croston's kappa is an **energy** ratio, while chi is a **pressure** ratio.
  They coincide for two relativistic particle components. For thermal
  material with adiabatic index 5/3 and relativistic leptons with 4/3,
  `chi=2*kappa`. If kappa=3.4 or 9 describes that thermal material, the
  fixed-field factors would instead be 0.128 and 0.0526. Do not silently
  transfer energy ratios between different equations of state.
- PRAiSE's existing pressure-derived field assumes negligible thermal
  particle energy. If instead its `eta = u_B/u_e` is kept fixed while
  removing non-radiating pressure, then
  `f_e=(1+eta)/(1+eta+chi)`, `B_new/B_old=sqrt(f_e)` and unaged emissivity
  scales as `f_e**((s+5)/4)`. At s=2.2 the exponent is 1.8; the factors for
  chi=3.4/9 are 0.0724/0.0166. This changes synchrotron losses too, so those
  numbers **cannot rescale the archived full-loss spectra self-consistently**.
- The [pinned-source audit](gemini_review_assessment_2026-11-21.md#22-november-2026--how-praise2-uses-the-jet-tracer)
  already finds a current tracer multiplier in both emissivity branches.
  Its pressure-derived field is not multiplied by tracer. Establish what
  radiating energy this existing weighting represents before applying any
  extra entrainment factor. A tracer mass fraction is not a lepton energy
  or pressure fraction. In particular, do not multiply luminosity by tracer
  a second time or change the agreed binary lobe geometry.

## Separately: what gamma_min was actually used?

**Supervisor decision, 16 December:** retain gamma_min=500 for all four
cases. Stas expects similar acceleration cut-offs where terminal shocks
dominate acceleration, including the FR-I-like cases. This is the adopted
common injection-spectrum assumption, not a measurement of every FR-I
hotspot. No lower-cutoff rerun is requested. The sensitivity below remains
an explanation only, separate from the non-radiating pressure question.

**500, not 10.** The production [driver constants](../../scripts/science/g_lo_snapshot_radio.py#L53-L56)
set `GMIN=500.0`, `GMAX=1e5`, and `S=2.2`. The [PRAiSE
call](../../scripts/science/g_lo_snapshot_radio.py#L245-L258) passes those
explicitly for loss codes 0 and 4. All four completed radio receipts pin the
same corrected PRAiSE2 commit `73210e15` and source SHA-256 beginning
`eeee3675`. The driver was last changed at `9448dde`, not in this review.
The receipts do not themselves repeat gmin; the checked-in driver supplies
that part of the provenance.

This also agrees with the [original PRAiSE paper, section
3.3](https://arxiv.org/html/2202.04420v1#S3.SS3), which chooses 500 using
FR-II hotspot evidence. Its equations 4-6 assume negligible thermal
particle energy and link field strength to pressure. By contrast,
[Ineson (2017), sections 4.3 and 5.7.3](https://arxiv.org/abs/1701.05612)
uses gamma_min=10 and electron index 2.4 for its pressure estimates.
These different low-energy assumptions must be reconciled before treating
the literature kappa values as a numerical calibration of our radio model.

At fixed electron kinetic energy, field and injection index, put

\[
n(\gamma)=K\gamma^{-s},\qquad
I(g)=\int_g^{10^5}(\gamma-1)\gamma^{-s}\,d\gamma.
\]

Then `K` is proportional to `1/I`, so in the emitting power-law regime
`L_new/L_500 = I(500)/I(gamma_min,new)`:

| gamma_min | Luminosity relative to the current 500 choice |
| ---: | ---: |
| 10 | 0.362 |
| 100 | 0.634 |
| 500 | 1 |
| 1000 | 1.247 |

Lowering the cut-off admits more low-energy particles at the **same total
electron energy**, leaving fewer electrons at radio-emitting energies.
Thus 500 to 10 would make the radio about **2.8 times fainter**, not brighter,
under these assumptions. Replacing gamma-1 by gamma changes 0.362 to 0.355.
These are analytic normalization checks, not PRAiSE reruns. They apply away
from the low-energy emission cut-off with unchanged field/loss histories.
They are not predictions at fixed electron number, nor a new spectral-age
analysis. A field change requires recalculating the particle loss histories.

## Clarification: thermal energy to pressure

For internal energy density u (excluding rest-mass energy), an ideal
component obeys `p=(Gamma-1)*u`. Thus non-relativistic monatomic thermal gas
has `p_th=2*u_th/3`, while ultra-relativistic radiating leptons have
`p_e=u_e/3`. If `kappa=u_th/u_e`, their pressure ratio is

\[
\chi=\frac{p_{\rm th}}{p_e}
=\frac{(5/3-1)u_{\rm th}}{(4/3-1)u_e}=2\kappa.
\]

The same internal energy therefore supplies twice as much pressure in the
non-relativistic thermal component as in the relativistic leptons. At fixed
total pressure and magnetic field, the simple normalization comparison is
`L_new/L_pair=1/(1+2*kappa)` for this particular thermal interpretation:

| Assumed thermal/electron energy ratio kappa | Thermal/electron pressure ratio chi | Fixed-field luminosity factor |
| ---: | ---: | ---: |
| 3.4 | 6.8 | 0.1282 |
| 9 | 18 | 0.05263 |

These are conditional conversions, not revised measurements of Croston's
sample. If the input is already a **pressure** ratio, do not double it. If
the unseen particles are relativistic, their pressure/energy coefficient is
the same as the leptons' and chi=kappa instead. A partially relativistic
thermal mixture needs an appropriate equation of state rather than an exact
factor of two. Croston & Hardcastle's [entrained-gas model](https://arxiv.org/abs/1312.5183)
has a predominantly sub-relativistic thermal component. The component-wise
bookkeeping here does not change the single-fluid equation of state of the
existing hydrodynamic runs.

In particular, the factor-of-two example holds an input energy ratio fixed.
If kappa was itself inferred by imposing observed pressure balance, changing
the assumed non-radiating equation of state requires re-inferring kappa
from that same pressure deficit, not doubling the measured missing pressure.
The quoted Croston value should be carried with its model assumptions;
the paper's section 2.2 does not explicitly specify a non-relativistic
thermal equation of state for that population estimate.

## Handover and verification

Barry should retain the published radio tracks as the pair-plasma reference
and show any proposed composition/cut-off variants as labelled sensitivities.
First review the existing tracer normalization and the non-radiating
equation of state with Patrick. Following Stas' decision, retain
gamma_min=500 and isolate the composition experiment; the lower-cutoff
sensitivity is not a requested rerun. This note does not submit a job, authorize new hydrodynamic
runs, or reopen spectral-age fitting.

The pinned GitLab raw source returned HTTP 403 in this session. The cut-offs
are verified from the production caller and four source-identity receipts;
the internal emissivity implementation was not independently re-read here.
The gamma and pressure factors above are explicitly analytic, so they do
not masquerade as an execution of that inaccessible module.

Reproduce the compact [numerical audit](assets/radio_particle_budget_2026-12-16/audit.json):

```sh
python3 scripts/science/audit_radio_particle_budget.py
python3 -m unittest discover -s tests -p test_radio_particle_budget.py -v
```

Nine focused tests pass, including independent numerical integration of the
electron-energy normalization, both field conventions, all four provenance
receipts, and the source-list cross-match. No canonical radio, energy, clock
or manuscript result has been overwritten.
