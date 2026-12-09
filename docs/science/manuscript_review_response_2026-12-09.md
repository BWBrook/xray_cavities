# What the December draft review changes

The manuscript keeps Stas’s section order. Four checks using the public measurements reproduce the review. The PLUTO fields, their compact integrals and the two published detector rules are shared inputs. The review and the checks below use separate calculations from those inputs. [Review tables](assets/manuscript_draft_review_2026-12-09/) · [Recalculated tables](assets/draft_revision_2026-12-09/)

## Pressure in the lobe and in the atmosphere

The first comparison assigns a hypothetical observer the *pre-jet* pressure at the volume centroid of each lobe side. At fixed volume this pressure ratio is exactly the inferred-to-native enthalpy ratio. The second compares the mean pressure over both lobes with the pre-jet mean over the same cell mask. Its numerator and denominator run in the opposite order. The pressure in the evolved rim was not measured.

| Case | Pre-jet pressure at side centroid / native side mean | Whole-lobe mean / pre-jet mean in the same cells | Native enthalpy / net delivery |
|---|---:|---:|---:|
| C-HI | 0.396–0.653 | 1.334–2.585 | 0.452–0.481 |
| C-LO | 0.954–1.049 | 0.953–1.049 | 0.583–0.986 |
| G-HI | 0.098–0.153 | 5.365–10.501 | 0.404–0.431 |
| G-LO | 0.520–0.786 | 1.232–1.984 | 0.542–0.682 |

For the 38 side measurements, we divided the native pressure integral by the side volume and interpolated the initial pressure in log radius and log pressure at the three-dimensional centroid. All 487 time-zero pressure and radius pairs for each of the four input profiles also match the original axial archive. For the 19 whole lobes, the fixed-box reader supplies the thermal change in the later tracer mask over the whole domain. Subtracting $2\Delta U/3$ from the current pressure integral recovers the initial integral for $\gamma=5/3$. These pressure ratios agree with the separate legacy masked-thermal integrals to 1.6 parts per million relative. The inverse ordering of overpressure and enthalpy fraction holds at each of the four epochs common to all runs. [Centroids](assets/draft_revision_2026-12-09/pressure/centroid_pressures.csv) · [Whole lobes](assets/draft_revision_2026-12-09/pressure/whole_lobes.csv)

C-LO reaches 0.986 at 50 Myr. Its 20–30, 30–40 and 40–50 Myr enthalpy gains divided by *incremental* delivery are 1.050, 1.101 and 1.210. Thermal change in the same lobe cells at 30 and 50 Myr is +0.23% and −2.94% of cumulative delivery respectively. The last saved state therefore shows a rising fraction still below unity. The pressure integral includes mixed gas that already held thermal energy before the jet arrived. [Interval table](assets/draft_revision_2026-12-09/pressure/intervals.csv)

## What the X-ray outlines recover

The aperture groups use the fraction of the *full projected native target* inside 120 kpc. The numerator of each volume ratio is the volume obtained by revolving the outline. Both the enclosed and extended groups include empty outlines at zero.

| Held-out sides | Seed/grow median $V_X/V$ | Radial median $V_X/V$ |
|---|---:|---:|
| 78 enclosed | 0.053 | 0.406 |
| 30 extending beyond aperture | 0.521 | 0.902 |
| All 108 | 0.164 | 0.508 |

The 30 sides come from C-HI at 30–50 Myr and G-HI at 30–40 Myr. Age, power and aperture extent coincide in this split. Eleven seed/grow and six radial outlines actually touch the boundary. The radial volume exceeds the native one on 28 sides and doubles it on 12. Neither rule passes DET-05 on any side. The conditional enthalpy panel uses native pressure on each side, so it measures the volume factor alone. [Aperture summary](assets/draft_revision_2026-12-09/volume/aperture_summary.csv) · [Side volumes](assets/draft_revision_2026-12-09/volume/side_volume_ratios.csv)

## Which simulated sources resemble the catalogue hosts?

Mass alone places 29 of the 36 catalogue-associated sources nearer the simulated cluster and seven nearer the group. For the same objects, Willott $f=1,5,10,15,20$ assigns 28, 27, 23, 17 and 14 to C-LO. Cavagnolo assigns 15. A change in one normalisation spans both headline counts, although the two prescriptions differ by source, frequency and slope. At the simulated luminosities, Willott with $f=10$ classifies all 19 epochs at their prescribed power level. Cavagnolo classifies all five C-LO and the last three G-LO epochs as high power. Matching the radio luminosity itself assigns 27 to C-LO, and 22 of the 36 are fainter than all simulated outputs in their corresponding atmosphere. These are conditional comparisons of the named hosts. [Source rows](assets/draft_revision_2026-12-09/radio/sources.csv) · [Normalisation sensitivity](assets/draft_revision_2026-12-09/radio/summary.json)

We compared all 33 distinct archived MCXC rows with the HEASARC release. All 330 retained field values and the original full-catalogue checksum match. Using the catalogue mass column also preserves all 36 environment labels. Four source associations use a shared parent halo. Checking catalogue rows leaves those astrophysical identifications as inputs. [Catalogue receipt](assets/draft_revision_2026-12-09/radio/mcxc_crosscheck.json) · [HEASARC MCXC](https://heasarc.gsfc.nasa.gov/W3Browse/all/mcxc.html)

## Radio slopes and the normalisation gap

At fixed full-loss radio luminosity, $D/t$ lies 0.594–1.366 dex below the 1.4-GHz Cavagnolo mean. With native gravity and frontal areas, summing $4pV/t_{\rm buoy}$ on the two sides puts the same epochs 1.043–1.863 dex below it. Subtraction *within each epoch* gives 0.075–0.903 dex of additional shortfall. These offsets apply to the native geometry and pressure. Using an evolved atmospheric pressure and a measured outline could move an observational estimate in either direction. Radio-emission modelling, source evolution and sample selection remain possible contributors to the original offset. [All 19 epochs](assets/draft_revision_2026-12-09/radio/epochs.csv)

Across the nine matched pairs the slopes at 1.4 GHz span 0.834–0.938 for delivery, 0.746–0.831 for enthalpy over true age, and 0.690–0.951 with native buoyant ages. Across all four choices of gravity and drag area, buoyant ages steepen the slope relative to enthalpy over true age in the cluster through 30 Myr and flatten it in the group at every age. In the cluster, either substitution reverses this sign at 50 Myr, and both are required at 40 Myr. [Matched pairs](assets/draft_revision_2026-12-09/radio/matched_slopes.csv)

## Reproduce the checks

Run the following commands from the repository root.

```sh
.venv/bin/python scripts/science/check_lobe_pressure_condition.py
.venv/bin/python scripts/science/plot_projection_and_enthalpy.py
.venv/bin/python scripts/science/check_radio_draft_findings.py
```

Add `--verify-mcxc` to the last command to compare the selected catalogue rows against a fresh download. All three scientific calculations run from the public inputs without that option.
