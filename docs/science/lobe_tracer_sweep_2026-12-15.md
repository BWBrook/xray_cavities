# How much does the tracer threshold change the lobe?

**15 December 2026 · NAT-18 · supported after independent review, updated 16 December**

**No lobe side has a stable decade anywhere on the tested grid.** Increasing the minimum jet tracer fraction tenfold reduces volume by at least 5.46% and enthalpy by at least 6.00%. The smallest changes are on the negative side of G-LO at 40 Myr, between 10⁻⁶ and 10⁻⁵. The [registered allowance](peak_ellipse_and_tracer_protocol_2026-12-07.md#native-tracer-sweep) was 5%. Keep `tr1 > 0.001` as the working definition for comparability and state the sensitivity to adjoining cuts. The sweep provides no preferred physical boundary. The [follow-up analysis](tracer_implications_2026-12-16.md) separates conclusions about native energy, X-ray recovery, radio slopes and dynamical ages.

The 19 outputs give 38 physical sides, 11 thresholds per side and nine overlapping tenfold steps per side. Each step had to retain at least 95% of the starting volume **and** at least 95% of each of the three projected areas. Enthalpy was tested separately. Neither 0.0001 nor 0.001 belongs to any qualifying interval, including the intervals centred on those two values. There was no native wall or outer sky-edge contact at any cut. The 120 kpc aperture of the X-ray methods is a different boundary.

## The case ordering is more stable than the absolute fractions

The table shows bipolar enthalpy as a percentage of cumulative net gas energy delivered by the injector. For each run and output, only the selection of lobe cells changes. The denominator is the [same measured delivery](native_delivery_restatement_2026-11-21.md) throughout. The ratio is equivalent to a comparison of powers when both energies are divided by true age. It contains no age proxy or X-ray pressure estimate.

| Output | 0.0001 (0.01%) | 0.001 (0.1%) | 0.01 (1%) |
|---|---:|---:|---:|
| C-HI, 30 Myr | 52.5% | 47.1% | 40.1% |
| C-LO, 30 Myr | 98.7% | 87.1% | 71.7% |
| G-HI, 30 Myr | 46.6% | 40.4% | 33.1% |
| G-LO, 30 Myr | 73.2% | 66.7% | 58.8% |
| C-LO, 50 Myr | 112.7% | 98.6% | 76.5% |

At 30 Myr the increasing order G-HI, C-HI, G-LO, C-LO holds for **all eleven cuts**. At the three cuts in the table it holds at every common sampled age (10, 20, 30 and 40 Myr). At the most restrictive cut, 0.1, G-LO overtakes C-LO at 40 Myr. At 50 Myr only three runs are available. These comparisons describe the four simulations. There are no independent replicates.

![At 30 Myr the order of enthalpy ratios persists. The 50 Myr low-power cluster value crosses unity when the tracer threshold is lowered.](assets/lobe_tracer_sweep_2026-12-15/enthalpy_by_cut.png)

**What changes in C-LO?** At 50 Myr, lowering the threshold from 0.001 to 0.0001 adds 13.0% to the volume and 1.1% to the volume-weighted mean pressure. Raising it from 0.001 to 0.01 reduces volume by 20.1% and mean pressure by 3.0%. The volume change accounts for most of the shift in both directions. Over 40–50 Myr, the enthalpy increment divided by the energy delivered during that interval is 1.411, 1.210 and 0.848 at those three cuts in ascending order. The interval and cumulative ratios answer different questions.

The numerator is current absolute enthalpy, including the pressure of everything in a selected cell. Lowering the threshold admits more weakly tagged gas. Its pre-existing enthalpy has not been subtracted. A ratio above unity therefore gives no evidence by itself for energy creation. The threshold dependence alone cannot distinguish mixing, compression or numerical diffusion. At the extreme cut of 0.1, C-LO at 50 Myr retains only 15–21% of the volume it had at 0.01, depending on side.

## A nearly fixed outline can conceal a changing volume

All three projected areas pass together in 196 of the 342 comparisons. Volume fails in every one. In particular, in 26 of 38 sides the projected areas all change by at most 5% between 0.0001 and 0.001. A sightline stays in the footprint as long as even one selected cell remains along it. Its selected depth can change substantially.

| Minimum jet fraction, loose → strict | Volume lost | Enthalpy lost | All three areas retain ≥95% |
|---|---:|---:|---:|
| 0.0000316 → 0.000316, centred on 0.0001 | 7.10–13.56% | 7.96–14.15% | 28/38 |
| 0.0001 → 0.001 | 7.77–14.54% | 8.57–15.16% | 26/38 |
| 0.000316 → 0.00316, centred on 0.001 | 8.61–16.09% | 9.33–16.72% | 24/38 |
| 0.001 → 0.01 | 10.92–20.29% | 11.55–22.53% | 18/38 |

Each range is the minimum and maximum over the 38 sides. The nine windows overlap, both sides share an atmosphere, and the three rotated views show the same lobe. The counts are descriptive. The 5% criterion was fixed in advance. The smallest volume loss exceeds the allowance by 0.46 percentage points. This result does not exclude a stable range below 10⁻⁶ or between the sampled thresholds.

![Volume, 2.5pV and three area curves by run, age and hemisphere. Each series is divided by its value at 0.001.](assets/lobe_tracer_sweep_2026-12-15/native_curves.png)

[All side curves](assets/lobe_tracer_sweep_2026-12-15/curves.csv) · [Bipolar energy ratios](assets/lobe_tracer_sweep_2026-12-15/bipolar.csv) · [342 comparisons](assets/lobe_tracer_sweep_2026-12-15/intervals.csv) · [Side-specific intervals](assets/lobe_tracer_sweep_2026-12-15/by_side.csv) · [All nine decades](assets/lobe_tracer_sweep_2026-12-15/by_decade.csv)

## Verification and replay

The [site reader](../../scripts/science/measure_lobe_tracer_sweep.py) promotes the single-precision tracer to double before testing strict `tr1 > cut`. It sums cell volume and 2.5 times pressure times cell volume on each side. Each projected pixel retains the number of cuts exceeded by its most strongly tagged contributing cell, using positive overlap with the original sky grid. Pixel areas use exact edges. The separate 0.005 measurement checks historical values and contributes to none of the curves or decade tests.

- Two independent invocations on G-HI/20 returned byte-identical archives under Python 3.11.7 and NumPy 1.26.4. The site then read the other 18 outputs. All 19 tasks finished on their first attempt. Together they used 2,370 single-core wall seconds, including the repeat. No new simulation ran.
- The [pre-scoring sequence](tracer_sweep_plan_2026-12-15.md) retained the original rim rule after the [development-only check](ghi20_rim_peaks_2026-12-15.md). The [prediction commitment](assets/peak_ellipse_seal_2026-12-15/seal.sha256) binds 48 image packages, 96 mask outcomes and their fit records. It was committed before opening the comparison arrays. The [paired scores and decision](peak_ellipse_results_2026-12-16.md) are public. Images, masks and fit records remain private.
- All 57 primary footprints agree pixel for pixel with the November projections. All 38 primary cell counts match the clock read. The largest absolute relative discrepancies are 1.48 × 10⁻¹⁴ in volume and 1.11 × 10⁻¹⁵ in enthalpy. Across the historical three cuts all 114 counts agree and the largest integral discrepancy is 7.10 × 10⁻⁵ or less, within 2 × 10⁻⁴. These are consistency checks on the same simulated outputs. The [independent review](assets/tracer_sweep_review_2026-12-15/summary.json) reproduced the projected areas, 342 decade tests and enthalpy ratios using the returned archives. It used the same native reader for side totals. Relaxing the retention criterion to 90% after scoring gives 183 qualifying intervals and 28 of 38 sides with a qualifying interval containing 0.001. The [tolerance comparison](assets/tracer_sweep_review_2026-12-15/allowance_scan.csv) shows why the registered 95% criterion matters.

[Staged checksums](assets/lobe_tracer_sweep_2026-12-15/stage.sha256) · [Repeat](assets/lobe_tracer_sweep_2026-12-15/repeatability.json) · [Job and product hashes](assets/lobe_tracer_sweep_2026-12-15/native_run.json) · [Numerical checks](assets/lobe_tracer_sweep_2026-12-15/historical_checks.csv) · [Summary](assets/lobe_tracer_sweep_2026-12-15/summary.json)

The first command requires the private archive. The second regenerates both figures from the public tables alone.

```sh
uv run --no-sync python scripts/science/summarise_lobe_tracer_sweep.py \
  --folder private_archive/lobe_tracer_sweep_2026-12-15/results \
  --support private_archive/turn30_source_excluded_2026-11-25/native_outputs \
  --sealed private_archive/peak_ellipse_seal_2026-12-15 \
  --output docs/science/assets/lobe_tracer_sweep_2026-12-15
uv run --no-sync python scripts/science/plot_lobe_tracer_sweep.py
```
