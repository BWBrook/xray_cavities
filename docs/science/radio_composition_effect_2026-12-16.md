# How composition changes the power-radio comparison

16 December 2026. An illustrative radio-axis sensitivity, not corrected
PRAiSE spectra or a new composition measurement.

**Setup.** Archived full-loss, rest-frame 1.4-GHz emission at the primary
side-on azimuth, 19 retained case-ages from four runs at 10-Myr intervals.
G-HI/50 remains excluded. Nominal bipolar kinetic powers are 2e43/2e45
erg/s; the comparison uses measured net injector delivery per true age.
The stretched grid is 960 x 960 x 1014 over 400 x 400 x 500 kpc, with
0.05-kpc central cells and adaptive hydrodynamic timesteps. Radio histories
are sampled every 0.01 Myr. Keep gamma_min=500, gamma_max=1e5, s=2.2,
eta=0.03, z=0.05, native pressure/geometry and the strict tracer >0.001
whole-cell lobe definition. No new primitive, particle-history or cluster
read was required.

## The simple physical effect

If radio luminosity falls by a factor f while the mechanical power stays
the same, a point on a Q-versus-L plot moves **left**, by log10(f). Its
power-to-radio ratio increases by 1/f. The actual energy injected, native
enthalpy and adopted dynamical clocks do not change in this experiment.
The observational Cavagnolo curve stays fixed: the observed sources
already contain whatever non-radiating material they have.

The field-consistent FR-I reference is kappa about 3.4, not the equipartition
value about 9. [Croston et al. (2018), section 2.2](https://doi.org/10.1093/mnras/sty274)
But kappa is an energy ratio, so it does not specify f without a pressure
partition, an equation of state and a magnetic-field choice. The figure
shows two **conditional fixed-field illustrations** for C-LO only:

| Pressure-budget interpretation | Radio factor f | Horizontal shift |
| --- | ---: | ---: |
| Non-radiating/electron pressure ratio chi=3.4 | 1/4.4 = 0.227 | -0.643 dex |
| Thermal/electron energy ratio kappa=3.4, non-relativistic thermal gas and relativistic leptons, hence chi=6.8 | 1/7.8 = 0.128 | -0.892 dex |

These are not two independently measured Croston corrections. If kappa is
inferred from pressure balance, its equation-of-state dependence must be
included in that inference; do not double an observed pressure deficit.
The first row also describes a common-adiabatic-index energy partition at
fixed magnetic field. G-HI stays the uncorrected pair reference. G-LO and
C-HI are left unchanged here because their composition has not been fixed.

![Fixed-field C-LO radio-axis sensitivity](assets/radio_composition_effect_2026-12-16/composition_power_radio.png)

Filled circles are the original retained epochs. Open squares and diamonds
show the two C-LO shifts at those same powers. Arrows identify the 30-Myr
shift. The right panel uses the literature enthalpy convention and native
buoyant clock; it is **not** an X-ray-recovered-volume or observed-pressure
measurement. No confidence region is drawn from the published scatter.

## Closer to Cavagnolo, but not a normalization solution

The [Cavagnolo 1.4-GHz fit, equation 1](https://arxiv.org/abs/1006.5699) is

\[
\log_{10}\!\left(Q_{\rm cav}/10^{42}\,\mathrm{erg\,s^{-1}}\right)
=0.75\log_{10}\!\left(\nu L_\nu/10^{40}\,\mathrm{erg\,s^{-1}}\right)+1.91.
\]

Thus the reference power evaluated at a dimmed simulated luminosity drops
by f^0.75. Equivalently, a track obeying the same slope would have its
normalization at fixed L raised by f^-0.75: a factor of **3.04** or **4.67**
for the two illustrations.

At **C-LO, 30 Myr**, the measured delivery is 2.228e43 erg/s and the native
4pV/buoyant-age estimate is 9.894e42 erg/s. They remain those same values:

| Radio scenario | Rest 1.4-GHz nu L_nu (erg/s) | Cavagnolo-predicted power (erg/s) | Cavagnolo / measured delivery | Cavagnolo / native 4pV/buoyant-age power |
| --- | ---: | ---: | ---: | ---: |
| Original pair reference | 1.182e41 | 5.180e44 | 23.3 | 52.4 |
| Fixed-field L/4.4 | 2.685e40 | 1.705e44 | 7.65 | 17.2 |
| Conditional thermal L/7.8 | 1.515e40 | 1.110e44 | 4.98 | 11.2 |

The shift helps substantially, but it does not make this source agree with
the mean relation. Compare the appropriate power convention: delivered
power is not Cavagnolo's cavity estimator. The published fit also has large
scatter, and its quoted 0.78 dex is an **orthogonal** scatter, not a vertical
error bar to place on these ratios.

## Slopes: uniform and selective corrections differ

Applying a constant f to every source changes only normalization, not
slope. Applying it only to the low-power member widens the high/low radio
separation while the power separation stays the same, so the paired slope
becomes flatter. With b=Delta log Q / Delta log L,

\[
b_{\rm new}=\frac{\Delta\log Q}{\Delta\log L-\log f}
\]

when only the low-power member is dimmed. The 30-Myr cluster pair gives:

| Radio scenario | Measured delivery-power slope | 2.5pV / true age slope | 4pV / native buoyant-age slope |
| --- | ---: | ---: | ---: |
| Original | 0.933 | 0.810 | 0.916 |
| C-LO L/4.4 | 0.719 | 0.624 | 0.706 |
| C-LO L/7.8 | 0.661 | 0.573 | 0.648 |

The last two buoyant slopes are numerically near Cavagnolo's 0.75, but one
matched pair is not a population fit or validation. Group slopes do not
change in this particular experiment because G-LO was not corrected.
Correcting G-LO preferentially would likewise flatten its high/low pair.
Composition that changes with source age could also bend evolutionary
tracks; a constant factor merely translates each corrected track.

**The enthalpy result survives.** H/D is unchanged. For the cluster pair,
the enthalpy/true-age slope remains 13.2% below the delivered-power slope in
all three illustrations, because both use the same new radio separation.
Composition and the enthalpy deficit are separate mechanisms, and the
clock can change the slope again. Do not attribute all observed flattening
to missed shock energy, or infer a shock-energy fraction from this plot.

## What would require a real radio recalculation?

Keeping the field fixed isolates particle normalization. Keeping instead
the production magnetic/electron energy partition eta fixed changes B as
well. In the simple unaged pressure model, the same two chi values give
emissivity factors about 0.0724 and 0.0260, but these cannot be applied as
self-consistent corrections to the archived full-loss spectra: synchrotron
loss histories would change. These are alternative model choices, not
additional factors to multiply together.

Retain gamma_min=500. Review the existing tracer emissivity multiplier and
the thermal/field bookkeeping before adopting a correction; do not count
mixing twice. Changing composition also does not justify adding Willott's
particle-content uncertainty a second time. For now the archived pair
tracks remain the reference, and the new curves are explicitly labelled
sensitivities.

## Supervisor interpretation

Stas agrees that **higher-power jets should be less affected by the
non-radiating/entrainment correction, especially in group environments**.
Carry this as a physical expectation in the discussion, not a measured
power law. Do not apply one common FR-I composition factor to all four
cases: retain G-HI as the negligible-correction pair-plasma reference,
C-LO as the main strong-correction case, and G-LO as uncertain. C-HI is
expected to be less affected than C-LO, but its correction need not vanish
and its morphology still needs review. No complete numerical ordering of
the other cases has been established. Keep the kappa about 3.4 FR-I
reference and gamma_min=500, with composition effects distinguished from
enthalpy and clock biases.

## Reproduction

[Plotted points](assets/radio_composition_effect_2026-12-16/illustrative_points.csv),
[paired slopes](assets/radio_composition_effect_2026-12-16/paired_slopes.csv),
[input hash and numerical summary](assets/radio_composition_effect_2026-12-16/summary.json).

```sh
python3 scripts/science/plot_radio_composition_effect.py
python3 -m unittest discover -s tests -p test_radio_composition_effect.py -v
```

Eight new checks verify unchanged powers, only C-LO shifting, the reference
scaling, paired slopes and the remaining discrepancy. All 17 earlier radio
particle-budget and explanatory-plot checks also pass. The figure was
visually inspected. No canonical table or manuscript was changed.
