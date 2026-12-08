# How cavity enthalpy and age change the jet-power–radio-luminosity relation

At every one of the nine high- versus low-power comparisons matched in atmosphere and age, the high-power jet is brighter in the radio and its lobes contain a smaller fraction of delivered energy as enthalpy. On the same radio points, using native enthalpy divided by true age reduces the slope of log jet power versus log spectral luminosity by **4.3–16.8%**. At 30 Myr the reduction is **13.2% in the cluster and 10.9% in the group**. The dynamical clock can reinforce or reverse the change. [Matched slopes and separate energy and clock terms](assets/cavity_power_radio_bias_2026-12-07/matched_slopes.csv)

| 30-Myr radio luminosity | Atmosphere | Delivered power | Enthalpy / true age | Sound crossing | Buoyant rise | Refill |
|---|---|---:|---:|---:|---:|---:|
| Equation 4 prediction | Cluster | 0.832 | 0.722 | 0.689 | 0.816 | 0.613 |
| Equation 4 prediction | Group | 0.847 | 0.755 | 0.578 | 0.644 | 0.627 |
| PRAiSE2, lossless | Cluster | 0.918 | 0.797 | 0.761 | 0.901 | 0.677 |
| PRAiSE2, lossless | Group | 0.919 | 0.820 | 0.627 | 0.699 | 0.681 |

Each entry is the HI-minus-LO log power difference divided by the HI-minus-LO log luminosity difference for that row. At 30 Myr the true HI/LO power ratios are 104.28 and 100.88. Enthalpy alone gives 56.40 and 61.12. The buoyant clock steepens the enthalpy-only slope at all five cluster ages. At 20 Myr its +0.260 dex contribution to the HI/LO power span exceeds the −0.210 dex enthalpy contribution, taking the simulated slope to 0.934 against 0.911 for measured delivery. All three clocks further flatten the enthalpy-only slope at every group age. [Powers, true times and boundary flags for all 19 case-ages](assets/cavity_power_radio_bias_2026-12-07/staged_tracks.csv)

![Jet-power tracks across four simulated sources using the model radio coordinate above and lossless PRAiSE2 below.](assets/cavity_power_radio_bias_2026-12-07/cavity_power_radio_tracks.png)

The figure uses a nominal observing frequency of 150 MHz, or 157.5 MHz in the source frame at the adopted redshift of 0.05. Both rows use identical powers. The upper row uses the relative luminosity predicted by Shabala & Godfrey’s equation 4 with measured delivery as an input. The lower row uses the 45° PRAiSE2 luminosity computed from the simulated source. Each row holds its radio coordinates fixed across all five columns. The dotted segments join the 30-Myr HI and LO points within the cluster (blue) and group (ochre). The 4pV convention raises the four enthalpy-based tracks by exactly log₁₀(4/2.5) = 0.2041 dex. This common shift leaves each slope unchanged. [Luminosity assumptions, atmosphere fits and source bindings](radio_luminosity_reference_2026-12-07.md) · [Shabala & Godfrey (2013), equation 4](https://arxiv.org/pdf/1304.6089)

At the same nominal power and age, the cluster is **0.393–0.497 dex brighter** in simulated lossless luminosity than the group. The corresponding model offsets are 0.402–0.513 dex. Actual mean delivery differs by −0.0203 to +0.0014 dex between these same runs. The stage comparisons therefore retain offsets in both coordinates. Substituting the archived full-loss 150-MHz luminosities changes any of the five simulated slopes by at most 0.015. The 19 epochs share four histories. [Environment offsets, cluster minus group](assets/cavity_power_radio_bias_2026-12-07/environment_offsets.csv)

## Comparison with observed relations

Willott et al.’s 151-MHz relation has slope 6/7 (0.857) and an adjustable normalisation. At 30 Myr both simulated delivered-power slopes lie above 6/7 and both enthalpy-only slopes lie below it. With the common lossless spectrum $L_\nu\propto\nu^{-0.6}$, conversion of our isotropic-equivalent 157.5-MHz luminosity to per-steradian 151-MHz luminosity multiplies every point by $(151/157.5)^{-0.6}/(4\pi)$. This comparison uses the slope only. The matched HI and LO source sizes differ at the same age. [Willott et al. (1999), section 4.1](https://arxiv.org/pdf/astro-ph/9905388)

For Cavagnolo et al. we use native 4pV/buoyant power and the full-loss spectrum. Their reference is $\log_{10}(Q_{\rm cav}/10^{42})=a\log_{10}(\nu L_\nu/10^{40})+b$, with both powers in erg/s. We interpolated the archived spectrum linearly in log luminosity and log emitted frequency to rest-frame 1.4 GHz and 327 MHz. Across the 19 outputs the native powers lie **1.04–1.86 dex below** the 1.4-GHz fit ($a=0.75\pm0.14$, $b=1.91$), and **0.41–1.22 dex below** the 200–400 MHz fit at interpolated 327 MHz ($a=0.64\pm0.09$, $b=1.54$). These are vertical residuals at the adopted radio normalisation. The published scatters of 0.78 and 0.61 dex measure orthogonal distances. Four simulated histories with known lobe pressures and volumes cannot establish a population slope or the origin of an offset from those fits. The paper reports formal agreement of its slopes with Willott within the uncertainties. [Per-output spectrum, power and residual](assets/cavity_power_radio_bias_2026-12-07/cavagnolo_comparison.csv) · [Cavagnolo et al. (2010), equations 1–2](https://arxiv.org/pdf/1006.5699)

## Full-loss overlay follow-up, 8 December

The archived particle spectra also support plots with full losses rather
than this figure's lossless coordinate. The new [literature-overlay report](full_loss_radio_literature_overlays_2026-12-08.md)
shows all five power columns at rest 151 MHz and 1.4 GHz, with Cavagnolo and
the Willott f-family. It records frequency, units, composition, age and
normalisation assumptions, plus a native-frequency-only companion. The
19 retained radio epochs are not a complete annual snapshot series. The
figure and frozen numerical results above are unchanged.

## Energy reference, shock comparison and reproduction

For each case-age $t$ we use the net gas energy $D$ through the injector and sum $H_s=2.5\sum_{i\in s} p_i V_i$ over tracer-selected native cells on each side. Each clock $j$ gives $Q_j=\sum_s H_s/\tau_{j,s}$. Dividing by $D/t$ separates $f_H=\sum_s H_s/D$ from the age factor $b_j=tQ_j/\sum_s H_s$. Differencing $\log f_H$ and $\log b_j$ between powers gives the separate energy and clock contributions in the table. The largest actual-age mismatch within a nominal HI/LO pair is 0.00087 Myr. C-HI/50 and G-HI/40 reach into the outer 50-kpc band, with 31.6 and 47.7 kpc clearance respectively. None of the 19 lobes meets a wall. G-HI/48–50 are outside the retained science range. Both image-only rules qualified zero of 108 held-out sides for an observer power. [Native clock and geometry definitions](native_cavity_clocks_2026-11-28.md) · [Delivery and tracer convention](native_delivery_restatement_2026-11-21.md) · [X-ray eligibility](heldout_xray_results_2026-11-24.md)

The independent pressure-head join retains both sides. At matched ages a pressure estimate passes the location criteria in both runs on 2 of 10 cluster side-pairs and 7 of 8 group side-pairs. In those nine comparisons the HI head has the larger pressure jump and the HI lobes recover a smaller fraction of delivery. Both sides share each bipolar enthalpy measurement, and the locator still uses density conditions. These comparisons leave the energy attributable to shocks open. [Side-specific pressure and lossless-radio contrasts](assets/cavity_power_radio_bias_2026-12-07/pressure_matches.csv) · [Independent join](../../scripts/science/match_radio_pressure_heads.py)

Run these commands from the repository root. The analysis checks both conventions against all published native side-summed power estimates and verifies the energy and age decomposition on every matched contrast. [Calculation and figure](../../scripts/science/cavity_power_radio_bias.py)

```sh
.venv/bin/python scripts/science/radio_luminosity_reference.py
.venv/bin/python scripts/science/cavity_power_radio_bias.py
.venv/bin/python scripts/science/match_radio_pressure_heads.py
.venv/bin/python -m pytest -q tests/test_cavity_power_radio_bias.py
```
