# Which simulations resemble the observed cavity sources?

## Setup and purpose

| Item | Comparison inputs |
| --- | --- |
| Simulations | C-HI/C-LO use Stewart halo 002-0003; G-HI/G-LO use 002-0031 |
| Grid and fluid | HD with gamma = 5/3; stretched Cartesian 960 x 960 x 1014; x/y +/-200 kpc, z +/-250 kpc; central cells 0.05 kpc |
| Jet parameters | Labelled bipolar kinetic powers 2e45 erg/s (HI) and 2e43 erg/s (LO), each twice the one-sided parameter; speed 0.1c; two 15-degree cones, initial radius 0.1 kpc and injection height 0.75 kpc |
| Time and outputs | Existing active runs to 50 Myr; approximately annual fluid fields, selected analysis ages 10-50 Myr; G-HI/50 excluded. This catalogue calculation does not integrate PLUTO or select a source age |
| Observed cohort | 44 distinct named B08/C10 sources, deduplicating M84 = NGC 4374; not a reconstruction of final regression membership |
| Environment coordinate | Approximate M500 from total 0.1-2.4 keV luminosity within R500, not unconverted cooling-region luminosity |
| Power coordinate | Total jet-power estimates from published radio emission, separately using Cavagnolo and Willott; measured cavity powers are not used for assignment |

Stas proposed that most observed objects might resemble low-power jets in
clusters, particularly C-LO. The comparison below tests that in two
coordinates, allowing a range of masses and radio-power calibrations.
It is a coarse descriptive match, not a measurement of true power or age.
[All 44 source rows in a readable table](assets/source_simulation_matching_2026-12-08/source_matches.md) |
[Complete CSV with provenance and sensitivity flags](assets/source_simulation_matching_2026-12-08/source_matches.csv)

## Simulation mass and power anchors

The published parameters for the exact halo IDs give M_halo = 2.0e14 solar
masses for C and 1.9e13 for G. These are halo/virial-scale masses, not
tabulated M500 measurements of the current static atmosphere. For this rough
matching only, adopt M500 = 0.7 M_halo and test 0.6-0.8. Do not relabel the
published masses as exact M500 values.
[Stewart et al., Table 1](https://arxiv.org/pdf/2511.01193)

| Case | Published M_halo (solar masses) | Assumed M500 anchor | Bipolar kinetic power (erg/s) |
| --- | ---: | ---: | ---: |
| C-LO | 2.0e14 | 1.40e14 | 2.0e43 |
| C-HI | 2.0e14 | 1.40e14 | 2.0e45 |
| G-LO | 1.9e13 | 1.33e13 | 2.0e43 |
| G-HI | 1.9e13 | 1.33e13 | 2.0e45 |

Choose the nearest anchor in logarithmic mass and logarithmic power
separately. Equivalently, minimise squared log-distance to the four corners
with the same scaling in both coordinates. The default dividing values are
M500 = 4.315e13 solar masses and Q = 2.0e44 erg/s. Thus C/G here means
*closer to these two simulation environments*, not the standard taxonomy in
which a group/cluster division might be near 1e14 solar masses. A luminous
group such as NGC 5044 can fall closer to our relatively modest C halo.

## X-ray luminosities and masses

The [MCXC catalogue](https://heasarc.gsfc.nasa.gov/W3Browse/all/mcxc.html)
homogenises luminosities to the 0.1-2.4 keV band within R500. We retrieved
its 1,743-row HEASARC release and archived the 33 explicitly associated halo
rows used here. Associations use inspected catalogue IDs, not an unreviewed
nearest-object match. In particular NGC 507 is distinguished from the nearby
NGC 499 halo, and RBS 797 is distinguished from similarly named clusters.

There are 32 direct source-halo associations and four shared-parent
associations. M84, NGC 4472 and NGC 4552 use Virgo's parent halo as a labelled
alternative to their galactic coronae. NGC 3608 uses the NGC 3607/Leo II
group. A shared parent mass is not a measured galaxy-subhalo mass; M49's
Virgo B/infall environment is especially not identical to the M87-centred
core. Nor does placing a galaxy in a cluster prove that its small cavities
expand in cluster-like rather than galactic gas.
[M49 environment](https://arxiv.org/abs/astro-ph/0406132) |
[M89 in Virgo](https://arxiv.org/abs/astro-ph/0508588) |
[NGC 3607/3608 association](https://academic.oup.com/mnras/article/458/1/105/2622520)

Apply the standard REXCESS/MCXC-form luminosity relation uniformly:

$$
E(z)^{-7/3}\frac{L_{500}}{10^{44}\ {\rm erg\ s^{-1}}}
=10^{0.274}\left(\frac{M_{500}}{3\times10^{14}\,M_\odot}\right)^{1.64},
\qquad E(z)=\sqrt{0.3(1+z)^3+0.7}.
$$

This is an inversion of the mean luminosity relation, not a posterior
mass inference with a selection model. The catalogue's original mass field
is preserved separately rather than mixed into the uniform calculation.
The RBS 797 and MACS J1423 records have original catalogue mass values
different from this explicitly adopted relation; all source assignments use
the recomputed mass. Typical parent records reproduce the catalogue masses
to their rounding precision.
[Equation and coefficients](https://arxiv.org/pdf/1101.2043)

As a low-redshift calibration sensitivity, also invert the bias-corrected
all-groups-plus-clusters fit of Lovisari et al. (Table 4),
log10[L_X/(1e43 erg/s)] = 1.39 log10[M500/(5e13 solar masses)] - 0.12.
It is evaluated only for z <= 0.1; no unverified high-redshift extension is
imposed. Together with the 0.6-0.8 mass-convention conversion, it changes no
primary C/G assignments among these 36 catalogue-associated objects. That
does not make those assignments error-free: core structure, scatter and
hydrostatic/selection systematics remain. Values below 1e13 solar masses,
especially the Leo II luminosity-equivalent mass, are flagged extrapolations,
not reliable dynamical halo masses.
[Calibration and group-scale limitations](https://arxiv.org/pdf/1409.3845)

The 24 parent objects span approximate M500 = 2.7e13-1.05e15 solar masses,
with median 3.5e14. The 12 additional objects with catalogue/parent inputs
have median 4.0e13 and range 1.2e12-1.2e14. The full 36-object mass-based
comparison places **29 nearer C and seven nearer G**. Shared Virgo members
are multiple sources in one parent halo, not independent halo measurements.

### The remaining eight X-ray inputs

C10 Table 1, including the published journal PDF, prints L_X in units of
10^33 erg/s, while its notes specify 0.3-2.0 keV emission inside the cooling
radius. Taken literally, those numbers are not plausible luminosities of
these X-ray halos. We have not found a verified corrected unit and do not
silently replace it. R06's parent cooling-region values are instead
bolometric; those also must not be inserted unconverted into L500(M500).
[C10 table and aperture definition](https://iopscience.iop.org/article/10.1088/0004-637X/720/2/1066/pdf) |
[R06 bandpass definition](https://arxiv.org/pdf/astro-ph/0605323)

For NGC 193, 315, 1316, 1553, 1600, 4261, 4782 and 7626, the table therefore
reports **conditional ranges, not preferred masses**. The explicit what-if
grid uses units 1e39 or 1e40 erg/s per printed number, core-to-total factors
1, 3 or 10, and soft-band conversion factors 1, 1.5 or 2. These choices are
not an asserted correction, a confidence interval, or guaranteed bounds on
the real mass. Six stay nearer G throughout this grid; NGC 193 and NGC 1553
can be C or G. All eight remain in the source table and the figure. Verified
global luminosities or a corrected original input table are needed to turn
these conditional matches into catalogue-backed matches.
[Every mass scenario](assets/source_simulation_matching_2026-12-08/halo_mass_sensitivity.csv)

## Radio-inferred powers

For the C10 additions use the tabulated P1.4 = nu Lnu; for the B08 parents
use total 1.4-GHz flux, redshift and the tabulated spectral index. The two
parents without 1.4-GHz flux, Zw 2701 and Zw 3146, use S327 and their tabulated
index to estimate it. M84 uses its C10 update once. Distances use flat
H0 = 70 km/s/Mpc, Omega_m = 0.3; differences from the published C10
cosmology are negligible for these nearby additions.

The 1.4-GHz calibration is

$$
Q_C = 10^{43.91}
\left[\frac{\nu L_\nu(1.4\ {\rm GHz})}{10^{40}\ {\rm erg\ s^{-1}}}\right]^{0.75}
\ {\rm erg\ s^{-1}}.
$$

It is a cavity-calibrated radio proxy, not a direct measurement of true
mechanical power. Consequently it cannot independently validate the
absence of bias in cavity powers. Its reported 0.78-dex scatter is
orthogonal; it is not treated here as a vertical Gaussian error bar.
[Cavagnolo et al., equation 1](https://arxiv.org/pdf/1006.5699)

The separate Willott estimate is

$$
Q_W=3\times10^{45} f^{3/2}
\left[\frac{L_{151}^{\rm iso}/(4\pi)}{10^{28}\ {\rm W\ Hz^{-1}\ sr^{-1}}}\right]^{6/7}
\ {\rm erg\ s^{-1}}.
$$

For 40 of the 44 sources, use measured lower-frequency emission rather than
assuming that an aged 1.4-GHz source is a single power law all the way to
151 MHz. B08 provides total S327; C10 provides nu Lnu at 200-400 MHz for
17 sources. The latter uses 300 MHz as a fiducial and tests both frequency
endpoints. Extrapolate to 151 MHz with alpha = 0.8; also test 0.6 and 1.0.
Only NGC 1600, 4552, 6269 and 7626 require the 1.4-GHz input for Willott.
The 1.4-only alternative is retained for all sources. This is not a spectral
age fit or a loss reconstruction.
[Published B08 fluxes](https://arxiv.org/pdf/0806.1929) |
[Willott convention and equations](full_loss_radio_literature_overlays_2026-12-08.md)

Report f = 1, 10 and 20 separately. The f = 10 column is a descriptive
reference, not a fitted or measured composition correction. The f-factor
may depend on jet power and particle content. Real curved spectra, core
contamination and multiple outbursts add uncertainty not captured by a
fixed-index extrapolation. NGC 3608's 1.4-GHz upper limit is preserved;
its detected low-frequency value is not mislabeled as an upper limit.
[Radio scenario grid](assets/source_simulation_matching_2026-12-08/radio_power_sensitivity.csv)

## Closest cases and interpretation

![Observed mass and radio-power proxies against simulation anchors](assets/source_simulation_matching_2026-12-08/source_mass_power_matching.png)

Filled circles use direct catalogue associations and squares shared-parent
associations. Open circles and horizontal lines show the eight conditional
mass scenarios. Their plotted centres are geometric midpoints for display,
not assigned mass estimates. The simulation stars use the explicitly
approximate M500 conversion. Dashed divisions select the nearest corner in
log mass and log power, not a physical transition in jet morphology.

Among the 36 sources with catalogue-backed halo inputs:

| Radio-power proxy | C-LO | C-HI | G-LO | G-HI | Further conditional-mass sources |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cavagnolo 1.4 GHz | 15 | 14 | 6 | 1 | 8 |
| Willott, f = 1 | 28 | 1 | 7 | 0 | 8 |
| Willott, f = 10 | 23 | 6 | 6 | 1 | 8 |
| Willott, f = 20 | 14 | 15 | 6 | 1 | 8 |

In the 24-object parent subset, Willott f = 10 gives 17 C-LO, six C-HI and
one G-LO. Cavagnolo gives nine C-LO, 14 C-HI and one G-LO. The four shared
halo associations are included and labelled, not silently treated as
galaxy-corona masses. Conditional matches are kept separate from these
counts. No fitted-source selection or statistical population weighting has
been imposed.
[Counts split by cohort and X-ray input status](assets/source_simulation_matching_2026-12-08/case_counts.csv)

**Conclusion:** the mass comparison supports a C-like environment for most
of the catalogue-associated sources. C-LO is the closest single case for a
majority under the f = 10 Willott choice, but that conclusion is **not
radio-calibration independent**. The higher Cavagnolo normalisation and
Willott f = 20 move many objects toward HI. Nearest labels describe which
of four reference points is closer, not a precise match or inferred shock
strength. In particular, 18 sources using Cavagnolo and 24 using Willott
f = 10 lie outside the nominal 2e43-2e45 erg/s simulated power bracket;
most weak added sources are below LO, while Cygnus A is far above HI.

These assignments use the nominal kinetic-power labels, not an energetics
closure denominator. Reconstructed mean net gas delivery is modestly higher
than the labels; that correction and the much larger radio-calibration
uncertainties can move borderline objects such as A2199, A4059 and IC 4296.
Their proximity to the 2e44-erg/s dividing line has no special physical
significance. Do not substitute these approximate radio powers for actual
injector delivery in the simulation energy or age audits.

The C environment itself is less massive than many parent clusters.
Global mass also cannot substitute for the pressure, core radius and density
at the observed cavity location. These source assignments should guide
which simulation to inspect, not select a single true age or establish the
sign of the clock-induced slope bias. Matching the observed cavity geometry
and accounting for projection remain separate steps.

## Reproduction and verification

```sh
.venv/bin/python scripts/science/match_observed_sources_to_cases.py
.venv/bin/python -m unittest discover -s tests -p test_match_observed_sources_to_cases.py -v
```

The retained MCXC subset is sufficient for replay. To import a newly
downloaded copy of the exact catalogue, use `--mcxc path/to/heasarc_mcxc.tdat.gz`.
The full-download hash, explicit ID associations and selected rows are in
the [download receipt](assets/source_simulation_matching_2026-12-08/mcxc_download_receipt.json).
Other input hashes and thresholds are in [summary.json](assets/source_simulation_matching_2026-12-08/summary.json).

Sixteen focused tests cover units, distance integration, luminosity/mass
relations, logarithmic bipolar matching, 44-source coverage, M84 deduplication,
shared halos, missing X-ray units, preferred low-frequency data, radio
upper limits, f scaling, frequency scenarios, catalogue joins and count
partitions. The figure was visually inspected. No new PLUTO job, radio-loss
calculation or spectral-age inference was performed. The 20 existing
buoyant-audit and eight radio-overlay regression tests also pass. Both
the PNG and independently rendered PDF were inspected, and the PNG was
checked for nonblank pixels.
