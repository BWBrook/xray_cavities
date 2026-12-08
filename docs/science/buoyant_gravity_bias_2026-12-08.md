# Buoyant ages: gravity, geometry and source provenance

## Setup and scope

| Item | Adopted inputs |
| --- | --- |
| Runs | C-HI/C-LO in Stewart cluster 002003; G-HI/G-LO in group 002031 |
| Fluid and grid | HD, gamma = 5/3; stretched Cartesian 960 x 960 x 1014; x/y +/-200 kpc, z +/-250 kpc; central cells 0.05 kpc |
| Jets | Labelled bipolar kinetic power 2e45 erg/s (HI) or 2e43 erg/s (LO); speed 0.1c; two 15-degree half-opening-angle cones; initial radius 0.1 kpc, injection height 0.75 kpc; centred and active throughout |
| Time sampling | Existing approximately annual fluid outputs; this calculation uses actual output times near 10, 20, 30, 40 and 50 Myr; G-HI/50 excluded, leaving 19 case-ages and 38 lobe sides. No new integration or timestep is introduced |
| Native lobes | Full cells with tr1 > 0.001, separated into positive/negative z; no tracer-fraction volume weighting and no shocked ambient gas added to the lobe |
| Gravity | Fixed initial-atmosphere g(r), evaluated at each native volume centroid; not the disturbed pressure profile at the output time |
| Ages and powers | Side-specific terminal buoyant formula with drag coefficient 0.75; bipolar effective ages weighted by native 2.5 sum(p dV). Changing to 4pV leaves ages unchanged |
| Radio | Archived full-loss PRAiSE2 luminosities at rest 151 MHz and 1.4 GHz, with the existing interpolation and low-frequency-extension conventions; no spectral ages |

This is a post-processing sensitivity test on archived, source-bound native
measurements. It does not measure stellar motions, rerun PLUTO, recover
X-ray volumes, or replace the frozen NAT-15 clock results.
[Production setup](four_case_energy_partition_2026-11-26.md) |
[Native geometry and clocks](native_cavity_clocks_2026-11-28.md) |
[Radio assumptions](full_loss_radio_literature_overlays_2026-12-08.md)

## The two effects being separated

For distance R, volume V and area S, the buoyant prescription is

$$
t_b=R\sqrt{\frac{C_D S}{2gV}},\qquad C_D=0.75.
$$

The stellar-dispersion approximation uses

$$
g_\sigma(R)=\frac{2\sigma_*^2}{R},\qquad
\sigma_{\rm eq}(R)=\sqrt{\frac{R g_0(R)}{2}}.
$$

The simulation has no stars. Here sigma_eq is a radius-dependent velocity
scale encoding the initial total gravitational acceleration, not a simulated
central stellar dispersion or a gas velocity dispersion. Holding R, V and S
fixed gives the exact diagnostic identity

$$
\frac{t_{b,\sigma}}{t_{b,g_0}}=\frac{\sigma_{\rm eq}(R)}{\sigma_*}.
$$

Thus a gravity-proxy error and the failure of terminal buoyancy as an
elapsed-age clock can be measured separately. The original native drag area
is the largest occupied section perpendicular to the jet. A separate
sensitivity uses the full side-on tracer sky area at azimuth 0 degrees.
It is not an X-ray outline or the lobe silhouette viewed along its axis.
[Side-level values, including all three sky areas](assets/buoyant_gravity_bias_2026-12-08/simulation_sides.csv)
| [Literature buoyancy prescription](https://arxiv.org/pdf/astro-ph/0402348)

## Simulation results

![Initial-potential velocity scales](assets/buoyant_gravity_bias_2026-12-08/equivalent_dispersion_profiles.png)

At nominal 30 Myr, the ranges in sigma_eq are across the two lobes. Ages
below are bipolar effective ages, H_total / sum(H_side/t_side), not arithmetic
averages of the sides. The calculation uses actual times in the linked CSV.

| Case | sigma_eq (km/s) | Initial g, frontal S (Myr) | sigma = 295, same S (Myr) | Initial g, sky S (Myr) | sigma = 295, sky S (Myr) |
| --- | ---: | ---: | ---: | ---: | ---: |
| C-HI | 346.9-352.8 | 55.6 | 65.9 | 90.8 | 107.6 |
| C-LO | 312.3-320.3 | 94.2 | 100.9 | 150.2 | 160.9 |
| G-HI | 280.07-280.08 | 95.0 | 90.2 | 121.7 | 115.5 |
| G-LO | 204.6-204.8 | 52.0 | 36.1 | 85.3 | 59.2 |

Even the initial-potential calculation overestimates the elapsed age.
Substituting 295 km/s increases both cluster ages at 30 Myr but decreases
both group ages, especially G-LO. Apparent agreement in the latter can
cancel an existing clock error; it does not validate the gravity model.

![Buoyant clock biases over time](assets/buoyant_gravity_bias_2026-12-08/buoyant_age_bias.png)

The grey band applies the 11 documented measured host dispersions to each
fixed simulated geometry. It is a counterfactual range, not a confidence
interval. The 280-km/s curve is the older B04-default sensitivity, not the
R06 default. The separate 0.65 c_s prescription reproduces C10's rule for
poorly confined sources; it is not a dispersion measurement.

Across the selected epochs:

| Case | Median t_b/t_true, initial g/frontal S | Temporal std(log10 ratio), dex | Median ratio, 295/frontal S | Temporal std, dex | Median ratio, 295/sky S |
| --- | ---: | ---: | ---: | ---: | ---: |
| C-HI | 1.854 | 0.156 | 2.380 | 0.046 | 3.669 |
| C-LO | 3.140 | 0.138 | 3.108 | 0.083 | 5.363 |
| G-HI | 3.580 | 0.109 | 3.309 | 0.066 | 4.144 |
| G-LO | 1.733 | 0.195 | 1.202 | 0.088 | 1.972 |

Temporal spread is deterministic evolution, not independent observational
noise. There are four histories, with only four or five epochs in each.
[Every simulation epoch](assets/buoyant_gravity_bias_2026-12-08/simulation_epochs.csv) |
[History summaries](assets/buoyant_gravity_bias_2026-12-08/simulation_history_summary.csv)

## Does the clock flatten the radio-power relation?

Stas proposed that stronger early supersonic expansion in high-power jets
could make their buoyant ages too long by a larger factor, suppressing their
inferred powers more strongly and flattening Q versus radio luminosity.
This is a plausible mechanism to test, not an assumption to impose.

Write b = t_b/t_true. At matched environment and approximately matched true
age, the clock-only change relative to H/t_true is

$$
\Delta\beta_{\rm clock}
=-\frac{\log_{10}(b_{\rm HI}/b_{\rm LO})}
{\log_{10}(L_{\rm HI}/L_{\rm LO})}.
$$

Hence b_HI/b_LO > 1 flattens the slope, and a ratio below one steepens it.
An absolute age overestimate in both sources is not sufficient to establish
the sign. The denominator uses the same archived full-loss luminosities
for every power estimator. No population fit is made.

![Matched high/low clock-bias ratios](assets/buoyant_gravity_bias_2026-12-08/matched_high_low_clock_bias.png)

At 30 Myr and rest 1.4 GHz:

| Atmosphere | Clock convention | b_HI/b_LO | Delivery slope | H/t_true slope | Clock-only slope change | H/t_b slope |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Cluster | Initial g, frontal S | 0.590 | 0.933 | 0.810 | +0.106 | 0.916 |
| Cluster | 295 km/s, frontal S | 0.653 | 0.933 | 0.810 | +0.086 | 0.895 |
| Cluster | 295 km/s, sky S | 0.669 | 0.933 | 0.810 | +0.081 | 0.891 |
| Group | Initial g, frontal S | 1.828 | 0.912 | 0.813 | -0.119 | 0.694 |
| Group | 295 km/s, frontal S | 2.502 | 0.912 | 0.813 | -0.181 | 0.632 |
| Group | 295 km/s, sky S | 1.953 | 0.912 | 0.813 | -0.132 | 0.680 |

With the original native clock, the clock contribution steepens all five
cluster pairs and flattens all four group pairs. Using both constant-sigma
gravity and sky area makes the cluster contribution flatten at 40 and
50 Myr, with changes -0.016 and -0.074 in the 1.4-GHz slope. The signs are
therefore environment-, stage- and convention-dependent. Enthalpy itself
still flattens all nine pairs relative to delivered power at known age.

Replacing one common constant stellar dispersion by another, applied to
both powers in the same atmosphere, changes normalisation but not that
matched slope: every substituted age is proportional to 1/sigma. A real
correlation of host dispersion with power across observed systems would be
a separate population effect, not measured by this controlled test.
[All 108 frequency/method/pair rows](assets/buoyant_gravity_bias_2026-12-08/matched_clock_slope_effects.csv)

## Source-by-source observational audit

The audit covers the named B08 parent sample plus C10 Table 1: 45 entries
but 44 distinct sources because M84 is NGC 4374. This is not a reconstructed
list of final regression members or the additional Croston FR-I comparison
set. B08 explicitly contains 22 clusters, HCG 62 and M84. C10 adds lower-power
ellipticals whose halos need not be rich clusters. L_X inside r_cool is a
core luminosity, not a homogeneous global halo-mass measurement.
[B08 sample definition](https://arxiv.org/pdf/0806.1929) |
[C10 sample and methods](https://arxiv.org/pdf/1006.5699)

| Input category | Unique sources | Meaning |
| --- | ---: | --- |
| Measured parent sigma | 11 | R06 central stellar measurements with quoted uncertainties |
| Assumed parent sigma | 13 | Explicit R06 default of 295 km/s; not measurements |
| Scaled sound speed | 5 | C10 poorly confined systems, v = 0.65 c_s; excluded from its calibration fit |
| Unconfirmed adopted input | 15 | Other added ellipticals whose adopted sigma/geometry/age is not supplied by C10 Table 1 |

The supplied C10 Table 1 confirms the new-source powers and flags. Those
central powers are retained in the audit, but P_cav alone does not determine
an age without cavity enthalpy. Its D_L is luminosity distance from Earth,
not cavity-centroid radius R. Do not impute missing sigma values as 295,
or label an unreported adoption as an absent optical measurement.

The following parent measurements are from R06 Table 1. Parent buoyant ages
are from its Table A1. The last column is independently recomputed from the
published rounded geometry using S = pi a b; a range denotes different
cavities in one object, not an uncertainty interval. These are not known
true ages or confirmed updated C10 values, including for the M84 duplicate.
[R06 tables and default footnote](https://arxiv.org/pdf/astro-ph/0605323)

| Measured parent source | sigma +/- error (km/s) | Published parent age(s), Myr | Recomputed age(s), Myr |
| --- | ---: | ---: | ---: |
| A1795 | 294 +/- 10 | 37 | 38.5 |
| A2052 | 259 +/- 11 | 10-19 | 9.9-18.4 |
| A2199 | 302 +/- 4 | 32-38 | 31.8-36.9 |
| A2597 | 222 +/- 18 | 66-68 | 68.4 |
| A262 | 255 +/- 8 | 16-17 | 18.0-20.0 |
| A4059 | 296 +/- 49 | 35-42 | 33.8-43.2 |
| Centaurus | 257 +/- 6 | 7-13 | 7.4-13.5 |
| Hydra A | 322 +/- 20 | 51-170 | 51.3-171.2 |
| M84 | 298 +/- 2 | 4-5 | 3.4-4.4 |
| M87 | 341 +/- 3 | 4 | 3.9-4.3 |
| Perseus | 247 +/- 10 | 11-100 | 11.3-100.3 |

| Assumed parent source, all sigma = 295 km/s | Published parent age(s), Myr | Recomputed age(s), Myr |
| --- | ---: | ---: |
| 2A 0335+096 | 54-110 | 53.8-114.2 |
| A133 | 51 | 49.1 |
| A1835 | 27-41 | 28.0-39.6 |
| A478 | 18 | 18.2 |
| Cygnus A | 78-85 | 78.2-85.0 |
| HCG 62 | 15-16 | 14.6-15.7 |
| MACS J1423.8+2404 | 25-28 | 25.9-28.4 |
| MKW 3S | 120 | 117.5 |
| MS 0735.6+7421 | 260-330 | 269.7-318.2 |
| RBS 797 | 34-50 | 35.7-50.1 |
| Sersic 159/03 | 38-42 | 36.6-40.0 |
| Zw 2701 | 72-78 | 73.1-77.0 |
| Zw 3146 | 68-100 | 68.6-102.8 |

The scaled-sound objects are IC 4296, NGC 315, NGC 4261, NGC 4782 and
NGC 7626. The other unconfirmed added adoptions are NGC 193, 507, 777,
1316, 1553, 1600, 3608, 4472, 4552, 4636, 5044, 5813, 5846, 6269 and
6338. C10's four grade-C systems are flagged separately; named-source
counts must not be treated as fitted-source counts.

Every named source has rows in the audit and the controlled simulation
comparison. Unavailable values remain blank. The 49 parent cavities have
their own table rather than collapsing multi-generation bubbles into a
single observational age. No observed source has a known simulation-style
true age, so observational age/true-age residuals cannot be calculated.
[All-source audit](assets/buoyant_gravity_bias_2026-12-08/observed_source_audit.csv) |
[Per-cavity reconstruction](assets/buoyant_gravity_bias_2026-12-08/observed_parent_cavities.csv) |
[Per-source simulation comparison](assets/buoyant_gravity_bias_2026-12-08/source_simulation_epochs.csv) |
[Labelled 30-Myr source matrix](assets/buoyant_gravity_bias_2026-12-08/per_source_bias_at_30myr.png)

## Scatter and the area convention

At fixed simulated geometry the 11 measured parent inputs span 222-341
km/s and produce a population standard deviation of 0.0532 dex in log age,
a multiplicative factor of 1.13. This is variation across adopted source
inputs, not intrinsic scatter in observed age error. All 13 identical
defaults give zero input scatter by construction, not zero physical
uncertainty. Assumed-value error bars remain blank. Quoted sigma errors
propagate only their first-order fractional contribution, delta t/t =
delta sigma/sigma, omitting geometry and gravity-model systematics.
[Fixed-epoch source-class summaries](assets/buoyant_gravity_bias_2026-12-08/fixed_epoch_source_scatter.csv)

There is an additional geometry convention worth reviewing. With prolate
V = 4 pi a b^2 / 3, the frontal area pi b^2 reproduces the 49 published
parent buoyant times with median recomputed/published = 0.830. Substituting
the projected ellipse area pi a b gives median 1.005 and 16th-84th percentiles
0.967-1.038, with full range 0.848-1.177. This numerical replay supports
the projected-area convention for the parent table; it is not proof of the
unpublished C10 implementation. Rounded geometry or other input differences
can affect the residuals. Keep this sensitivity separate from the
gravity-only comparison and have Patrick review it before changing the
paper's canonical clock convention.

![Drag-area sensitivity](assets/buoyant_gravity_bias_2026-12-08/drag_area_sensitivity.png)

## Frontal area, sky area and available projections

For an ideal prolate lobe with long semi-axis a parallel to its motion and
transverse semi-axis b, the physical frontal section is pi b^2, whereas its
side-on sky silhouette is pi a b. Keeping R, V and g fixed, replacing the
former by the latter lengthens the buoyant time by sqrt(a/b). This is an
area-convention substitution, not a change in the actual gravitational
acceleration or source age. The native irregular-lobe sections are measured
directly rather than fitted as ellipses.

Projection affects the apparent geometry. If inclination i is measured
from the line of sight, the ideal prolate silhouette is

$$
S_{\rm sky}(i)=\pi b\sqrt{a^2\sin^2 i+b^2\cos^2 i}.
$$

It is pi a b side-on and pi b^2 looking along the axis; the apparent
centroid distance also changes, R_projected = R sin(i). The physical frontal
area for axial motion does not change because an observer changes position.
Using a sky silhouette directly as S is therefore not the same as inferring
the physical frontal area from an observed ellipse and an inclination model.

There are 57 retained paired tracer/X-ray projections: three azimuths at
each of 19 case-ages. Their 0/45/90-degree labels rotate around the jet axis;
all have the jets in the sky plane. They do not sample i toward zero.
Using all three archived tracer sky areas with the same native R, V and g
changes the bipolar buoyant time by median max/min = 1.0231 and maximum
1.0799. Thus azimuthal asymmetry is a 2.3% median, 8.0% worst sensitivity
here, not a test showing arbitrary inclinations are unimportant. The native
frontal section and axial-union silhouette are separately available in the
original clock archive; no rerun is needed to compare those definitions.
[All 57 side-on ages](assets/buoyant_gravity_bias_2026-12-08/side_on_projection_ages.csv)

## Do observed sizes select the late snapshots?

Stas suggested that most observed bubbles may be large enough that the
late cluster clock behaviour is more appropriate. The reconstructable
cluster parent subset has 45 cavities in 22 systems, excluding HCG 62 and
M84 but retaining the cluster-centre M87. Its median published buoyant age
is 42 Myr; 24/45 have quoted ages at least 40 Myr and 21/45 at least
50 Myr. Eleven of the 22 systems contain at least one cavity in the latter
group. These model ages do not supply the true ages needed to choose a
true-age simulation bin.

The median projected centroid distance is 23 kpc, the median semi-major
axis 15 kpc, and the median prolate volume 4,126 kpc^3. Only 7/45 centroids
are at least 50 kpc from the nucleus. At 50 Myr the native C-HI lobes have
centroid distances 103-107 kpc and volumes about 4.0e5 kpc^3 per side;
only two parent cavities reach even the smaller of those distances or
volumes. C-LO/50 is more comparable in volume, about 7.5e3 kpc^3 per side,
but its centroids are still 51-53 kpc out. Nineteen observed cavities reach
the smaller C-LO volume, while only seven reach its smaller centroid radius.

The largest old systems, such as MS 0735 and Hydra A's outer cavities,
are relevant to the late-snapshot hypothesis. The observed distribution
does not establish that *most* cavities should be represented by our
40-50 Myr outputs, especially C-HI. Radius, volume, jet power, atmosphere,
inclination and detectability should be matched together. Projected
distances are lower bounds on true distances, so these comparisons are
descriptive rather than an age inversion. Missing original C10 input
geometry still prevents this check for all added ellipticals.
[Observed distributions](assets/buoyant_gravity_bias_2026-12-08/observed_size_age_distributions.csv) |
[Size comparisons to each native cluster epoch](assets/buoyant_gravity_bias_2026-12-08/native_observed_size_comparison.csv) |
[Published cavity definitions](https://arxiv.org/pdf/astro-ph/0605323)

## Interpretation and remaining inputs

The simulations show a systematic age excess even with the initial gravity
known. A terminal-buoyancy clock is not generally an elapsed-age clock for
these actively driven lobes. Gravity approximations can either increase
that excess or partially cancel it. The high/low-power differential, not
the absolute excess alone, determines the slope contribution. Strong early
shocks remain a physically plausible contributor, but these tests do not
isolate that cause from evolving shape, drag area and centroid position.
No sound-speed cap is imposed, matching the archived formula: its predicted
terminal speed exceeds the initial local sound speed on 23 of 38 native
sides. These formula speeds are not measured subsonic lobe-rise velocities.

To reproduce every *observed* C10 age exactly still requires the adopted
per-cavity R, axes/line-of-sight geometry, enthalpy or pressure, sigma/gravity
and age table used in the Nulsen/Jones input analysis, plus any parent
updates. Later optical dispersions or individual-source studies can be
reported as alternative inputs, but must not silently replace the original
adoptions. No true dynamical ages can be manufactured from C10's published
power table.

## Reproduction and checks

```sh
.venv/bin/python scripts/science/buoyant_gravity_bias.py
.venv/bin/python -m unittest discover -s tests -p test_buoyant_gravity_bias.py -v
```

The script verifies the 19-epoch/38-side/114-sky-area cohort, reproduces the
archived side and effective native buoyant clocks to 1e-12 relative, checks
the analytic gravity identity, and reconstructs every archived native
matched radio slope. All 20 focused tests and the eight existing radio-overlay
tests passed. Five PNGs were visually inspected and checked for nonblank
pixels. Input hashes are in [summary.json](assets/buoyant_gravity_bias_2026-12-08/summary.json).
The local modern Python ran the numerical tests; the installed Anaconda
matplotlib rendered the figures. No environment or HPC state was changed.
