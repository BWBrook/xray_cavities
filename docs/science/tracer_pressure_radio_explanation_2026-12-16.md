# What the tracer and pressure tests mean for inferred jet power

## Setup

| Item | Inputs used here |
| --- | --- |
| Sources | Cluster C-HI/C-LO and group G-HI/G-LO; bipolar kinetic labels 2e45/2e43 erg/s |
| Fluid and grid | HD, gamma = 5/3; 960 x 960 x 1014 stretched cells; x/y +/-200 kpc, z +/-250 kpc; central width 0.05 kpc |
| Jets | Speed 0.1c, half-opening angle 15 degrees; active over the retained interval |
| Times | Selected stored outputs near 10, 20, 30, 40 and 50 Myr; G-HI/50 excluded. No new integration or timestep |
| Lobes | Whole cells with jet tracer >0.001; lower/higher cuts change the selected cells, not fractional volume weights |
| Energy reference | Actual cumulative signed net gas delivery D(t), not just labelled kinetic power times age |
| Radio | Archived full-loss PRAiSE2, rest 1.4 GHz, 45-degree side-on azimuth; existing log-frequency interpolation |
| Ages | Native geometry and initial-atmosphere sound speed/gravity; the original frontal drag area for buoyancy |

This explanation reuses public archived measurements. It neither changes
the agreed lobe threshold nor fits spectral ages, recomputes particle
histories or measures an observer-only cavity power.

## The tracer test changes which mixed cells count as lobe

The tracer is the jet mass fraction in a cell, not the fraction of its
volume or its particle number density. Our agreed rule counts a cell as
lobe if that fraction exceeds 0.001. It then includes the cell's **entire
volume and pressure integral**. It does not multiply the volume by 0.001
or by the measured tracer fraction.

There is mixed gas near the lobe boundary. A lower cut admits more weakly
tagged cells; a higher cut excludes them. Consequently the measured lobe
volume and its current enthalpy change, although the underlying simulation
and the energy injected by the jet have not changed.

For the low-power cluster at 50 Myr:

| Minimum jet mass fraction | Cells included | Native 2.5pV / delivered energy |
| --- | --- | ---: |
| 0.0001, or 0.01% | More weakly tagged cells | 112.7% |
| **0.001, or 0.1%** | **Our working definition** | **98.6%** |
| 0.01, or 1% | Fewer mixed cells | 76.5% |

Thus the statement that C-LO recovers almost all jet energy is conditional
on the lobe definition. It is not a robust demonstration that enthalpy is
an exact jet-energy inventory. Lowering the cut mainly increases the
volume: some newly included cells already had substantial pressure before
the jet arrived. The current enthalpy has not had that initial contribution
subtracted. Exceeding 100% in this comparison is therefore not evidence
that the simulation created energy.

The threshold scan found no tenfold interval meeting the pre-set 5%
volume-stability criterion. That is a quantitative sensitivity, not a
reason to abandon the working cut or call all lobe properties unconstrained.
The high-power enthalpy deficit remains present, and the usual case ordering
survives around the working cut. [Tracer results and definitions](lobe_tracer_sweep_2026-12-15.md).

## The pressure test holds the volume fixed

In a simulation we can calculate the mean pressure inside the lobe and use
H_native = 2.5 times mean lobe pressure times volume. An observer generally
has to estimate the bubble pressure from its surroundings. If the bubble
is near pressure equilibrium, that can work. If it remains overpressured,
using a lower external pressure underestimates its enthalpy even with the
correct volume.

The reported comparison substitutes the **initial, undisturbed atmospheric
pressure at the lobe centroid**, not a measured pressure in the evolved
bright rim. Holding the volume and enthalpy convention fixed gives

$$
\frac{H_{\mathrm{using\ initial\ atmosphere}}}{H_{\mathrm{native}}}
=\frac{p_0(R)}{\overline p_{\mathrm{lobe}}}.
$$

| Case | Enthalpy using initial centroid pressure / native enthalpy |
| --- | ---: |
| C-LO | 95-105% |
| G-LO | 52-79% |
| C-HI | 40-65% |
| G-HI | 10-15% |

The ranges cover the selected ages and the two lobe sides. They do not
compare initial pressure with the current lobe pressure at an identical
cell position, and must not be confused with the separate whole-lobe
overpressure calculation in the linked report.

For G-HI the pressure substitution yields only about a tenth to a seventh
of the native enthalpy. That is the quoted extra factor of roughly 6-10.
It is **in addition to** native enthalpy missing part of the jet delivery,
not a replacement statement about that first energy deficit.

The evolved gas immediately outside an expanding lobe can itself be
compressed and overpressured. Measuring that gas could give a different,
possibly closer estimate. The present test therefore does not establish
that real observers always underestimate by this factor. It tests the
specific use of the undisturbed atmosphere. [Pressure comparison and original tables](manuscript_review_response_2026-12-09.md#pressure-in-the-lobe-and-in-the-atmosphere).

## Power against full-loss radio luminosity

![Three stages of the power-radio comparison](assets/supervisor_radio_power_2026-12-16/power_radio_tracks.png)

Left: measured net delivery divided by true age. Middle: native enthalpy
divided by that same true age, isolating the enthalpy substitution. Right:
the same native enthalpy divided by the side-specific buoyant ages, with
the two side powers summed. Each source has the identical radio coordinate
in all panels. Solid lines use 2.5pV; the dashed enthalpy tracks use 4pV.
Symbols identify the five selected ages. Dotted links compare high and low
power at 30 Myr within one atmosphere; the quoted slopes apply to those
pairs, not a population regression.

The grey dash-dot line is the native-frequency 1.4-GHz mean relation of
[Cavagnolo et al. (2010), equation 1](https://arxiv.org/pdf/1006.5699), using
nu Lnu in erg/s and their 4pV/buoyant convention. The dashed right-hand
tracks are closest to that convention, but use native pressures and
geometry. No new conversion of the Willott relation from 151 MHz is imposed.
Its separate [native-frequency comparison](full_loss_radio_literature_overlays_2026-12-08.md)
remains available.

At 30 Myr the matched cluster slope changes from 0.933 to 0.810 to 0.916;
the group changes from 0.912 to 0.813 to 0.694. Enthalpy alone flattens both.
The native buoyant clock partly reverses that change in the cluster and
reinforces it in the group. A constant 4/2.5 multiplier shifts normalisation,
not the matched slope. None of these three panels substitutes an X-ray
recovered volume or the initial atmospheric pressure for native quantities.

The absolute offset from Cavagnolo is not caused entirely by cavity bias:
the measured-delivery points already sit below that mean relation for the
adopted radio-emission model. Particle content, magnetic-field assumptions,
source populations and age remain relevant to its normalisation.

## Recovered power through time

![Power recovered under four age assumptions](assets/supervisor_radio_power_2026-12-16/recovered_power_vs_time.png)

Here 100% means the estimated mean power equals actual delivery divided by
true age. The black curve uses the correct age, so it is also H/D. The
other curves use sound-crossing, buoyant-rise or refill age instead, still
with the same native 2.5pV. These are power-recovery fractions; the fractional
deficit is one minus the plotted fraction.

Grey shading varies the tracer cut from 0.0001 to 0.01 for the true-age
curve only. It is a definition sensitivity, not a statistical error band.
The clock curves retain the primary 0.001 geometry. Exact three-dimensional
centroids and frontal areas at other cuts have not been measured, so this
plot does **not** rescale those clocks as if they had.

## Reproduction

The builder joins 19 archived full-loss radio/power rows with the native
threshold sweep. It verifies actual ages, the primary enthalpy fractions,
radio units, the 1.6 normalisation and the published Cavagnolo curve. Eight
focused checks pass. Both PNGs were visually inspected; vector PDFs and
the exact plotted points accompany them. No underlying measurements were
overwritten.

```sh
.venv/bin/python scripts/science/plot_supervisor_radio_power.py
.venv/bin/python -m unittest discover -s tests -p test_supervisor_radio_power.py -v
```

[Plotted points](assets/supervisor_radio_power_2026-12-16/plotted_points.csv) |
[Matched slopes](assets/supervisor_radio_power_2026-12-16/matched_slopes.csv) |
[Input hashes and pressure ranges](assets/supervisor_radio_power_2026-12-16/summary.json) |
[Power-radio PDF](assets/supervisor_radio_power_2026-12-16/power_radio_tracks.pdf) |
[Time comparison PDF](assets/supervisor_radio_power_2026-12-16/recovered_power_vs_time.pdf).
