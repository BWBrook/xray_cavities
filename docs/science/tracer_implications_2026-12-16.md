# Which estimates depend on the lobe edge?

**16 December 2026.** We retained a jet mass fraction above 0.001 as the working definition. The [native sweep](lobe_tracer_sweep_2026-12-15.md) tests how changing this convention affects the same simulations. The comparisons below were made after scoring. They share the same outputs and do not supply independent samples.

## Current enthalpy and delivered energy

Across all eleven thresholds and sampled ages, the largest ratio of lobe enthalpy to cumulative net delivery was 0.661 for C-HI and 0.588 for G-HI. Thus at least one third of delivery falls outside this enthalpy estimate even at the most inclusive cut. This is a statement about the estimator. Determining where energy went requires the separate [energy accounts](four_case_energy_partition_2026-11-26.md).

The increasing order G-HI, C-HI, G-LO, C-LO holds at every cut at 10, 20 and 30 Myr. At 40 Myr the low-power cases reverse at the 10% threshold. G-HI has no 50 Myr point. At the working cut C-LO reaches 0.986 at 50 Myr. Moving the cut either way by a factor of ten spans 0.765–1.127. The same choice changes the fraction for the last 10 Myr alone from 0.848 to 1.411. Even the direction of that interval's departure from unity depends on the edge.

[All ratios](assets/lobe_tracer_sweep_2026-12-15/bipolar.csv) · [Ordering at shared ages](assets/tracer_sweep_review_2026-12-15/case_order.csv)

## Fixed X-ray outlines

Each set of 108 sides uses the same [DET-05](heldout_xray_results_2026-11-24.md) image selections at all thresholds. Only the targets change. The [separate ellipse test](peak_ellipse_results_2026-12-16.md) covers a subset of 72 sides and uses a different adoption rule.

| Minimum jet mass fraction | Seed/grow median volume ratio | Radial median | Radial within a factor of two / 108 |
|---:|---:|---:|---:|
| 0.0001 | 0.149 | 0.462 | 35 |
| 0.001 | 0.164 | 0.508 | 42 |
| 0.01 | 0.189 | 0.587 | 52 |
| 0.1 | 0.285 | 0.959 | 48 |

Zero estimates count in the median. At the strictest cut 27 radial estimates are below half the native volume and 33 exceed twice it. The 16th–84th percentile range spans 0.142–3.217. The median alone conceals both errors.

Neither rule qualifies a side at any threshold. Of 2,376 repeated decisions (108 sides × two methods × eleven cuts), five reach 75% coverage. Three fail 95% purity. The other two hit the 120 kpc aperture on the same G-HI/30 negative side at 90° at cuts of 0.0316 and 0.1. The original conclusion that coverage alone decides the result applies at the working cut.

[Volume distributions](assets/tracer_implications_2026-12-16/volume_distributions.csv) · [Pixel-based review](assets/tracer_sweep_review_2026-12-15/detector_sensitivity.csv) · [Five coverage cases](assets/tracer_sweep_review_2026-12-15/detector_coverage_reached.csv)

## Radio slopes at true age

We hold the elapsed times and rest-frame 1.4 GHz luminosities fixed for each high/low pair. Substituting $H/t$ for $D/t$ changes the slope by $\Delta\log(H/D)/\Delta\log L_\nu$, with both differences taken high power minus low power. This term is negative in all nine pairs at the first ten cuts through 0.0316. At 0.1 the cluster pair at 50 Myr is the only reversal, from 0.897 for delivery to 1.012 for enthalpy. The C-LO ratio there falls to 0.135. This test varies only the set of cells contributing to enthalpy. It uses the same simulated radio emission throughout.

[All 99 matched comparisons](assets/tracer_sweep_review_2026-12-15/radio_slopes_by_cut.csv) · [Power inputs](assets/cavity_power_radio_bias_2026-12-07/staged_tracks.csv)

## Is another native clock read needed?

**Defer it.** The paper reports dynamical ages only for the measured 0.001 geometry. The three-dimensional centroid and maximum cross-section normal to the jet were measured at that cut alone. The following sensitivity calculations use projections. They cannot establish a bound on the missing measurements.

1. **Keep centroid and gravity fixed.** Scale buoyant age by $\sqrt{(A'/A)/(V'/V)}$ using the 0° projected area for $A$. Across 38 sides the age factors are 0.963–0.983 at 0.0001 and 1.035–1.059 at 0.01. The corresponding power factors are 1.11–1.22 and 0.74–0.85. The age shifts are small compared with the original age overestimates. The enthalpy change still matters for power.
2. **Sum the two powers before comparing sources.** For each case let $B=(\sum_s H_s/t_s)/(\sum_s H_s/t)$. The clock contribution to the matched slope is $\log_{10}(B_{\rm HI}/B_{\rm LO})/\Delta\log_{10} L_\nu$. We used the new side enthalpies at each cut and the projected area factor as a proxy even for the three frontal-area prescriptions. The fixed-speed clock has no area term. All six baseline terms reproduce for each of nine pairs matched by age and atmosphere. With both neighbouring cuts, all 108 signs persist under this approximation.
3. **Allow the projected geometry to move.** As an exploratory stress test, use the ratio of projected centroid heights for the change in radius and the square of the ratio of greatest widths for the change in frontal area. The two sky-area clocks retain their measured projected area ratios. At fixed sound speed or native gravity the distance factor is $R'/R$. For $g=2\sigma^2/R$ it is $(R'/R)^{3/2}$. At the 1% cut the 50 Myr cluster term moves from −0.0140 to +0.0042 for both 280 and 295 km/s with frontal area estimated from width. These are the **same** comparison because the common dispersion cancels. Repeating with unrounded projected quantities gives the same sign. No other signs change. This sensitivity cautions against claiming a general late-time sign. It does not demonstrate a reversal in the native geometry.

**Correction to the 15 December review.** An increase in high-power age lowers high-power $H/t$. The original simple mean of side factors at `a40cd18` used the opposite sign for that shift. The [amended table](assets/tracer_sweep_review_2026-12-15/clock_term_margin.csv) preserves that common perturbation with the sign corrected. For the 10 Myr cluster with native gravity and a cut of 0.0001, the change is −0.00260 in a term of +0.00747. The sign correction alone changes no verdict. The [side-power calculation](assets/tracer_implications_2026-12-16/clock_checks.csv) is preferred. The [review script](../../scripts/science/review_tracer_sweep_results.py) also now preserves the two smallest tracer levels as distinct numbers in the radio CSV.

[Fixed-centroid experiment](assets/tracer_sweep_review_2026-12-15/buoyant_clock_bound.csv) · [Projected sizes](assets/tracer_sweep_review_2026-12-15/projected_proxies.csv) · [Original clock terms](assets/buoyant_gravity_bias_2026-12-08/matched_clock_slope_effects.csv)

## Reproduction

The [public check](../../scripts/science/check_tracer_implications.py) recomputes the 2,376 volume ratios, the 99 true-age slope contrasts and the clock experiments. A separate pixel replay on the archived masks recovered all five coverage cases and the same empty set of qualifying sides. That step requires the original private arrays. The projected sizes used in the public check are rounded to four decimal places.

```sh
uv run --no-sync python scripts/science/check_tracer_implications.py
uv run --no-sync python -m pytest -q tests/test_tracer_implications.py
```
