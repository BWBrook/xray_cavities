# Can brightness peaks improve cavity volumes?

**16 December 2026 · DET-09**

The ellipse returned an outline on 23 of 72 sides. Every one overestimated volume by 22–54%. It needed at least 34 volumes within a factor of two to improve sufficiently on both existing methods. We retain seed/grow and the radial deficit rule as benchmarks. At the working lobe edge no method qualified a side for an X-ray power estimate.

[Primary scores](assets/peak_ellipse_scores_2026-12-16/primary.csv) · [Paired results](assets/peak_ellipse_scores_2026-12-16/paired.csv) · [Full decision](assets/peak_ellipse_scores_2026-12-16/decision.json) · [All side scores, compressed CSV](assets/peak_ellipse_scores_2026-12-16/sides.csv.gz)

## What the comparison measures

The [registration](peak_ellipse_and_tracer_protocol_2026-12-07.md) fixed the 36 side-on views and the scoring rule. We used the four runs at 10, 30 and 40 Myr, viewed at 0°, 45° and 90° about the jet axis. Each of the 24 physical lobes therefore contributes three correlated views. This is a balanced subset of the [54-view comparison](heldout_xray_results_2026-11-24.md). The older scores were already public. Development used only G-HI at 20 Myr, which lies outside this subset.

The [ellipse finder](../../scripts/science/peak_guided_ellipse.py) seeks a brightness maximum beyond an axial deficit in a noiseless 1-keV image. It uses the nucleus and this tip to set the length and transverse brightness peaks at one-third and two-thirds of that length to set the width. The [inner-peak check](ghi20_rim_peaks_2026-12-15.md) left the development masks unchanged. We kept that rule, [sealed the predictions](assets/peak_ellipse_seal_2026-12-15/seal.sha256) and then opened the new tracer targets.

Each method uses the same 120 kpc search aperture and volume of revolution from the selected pixels. At each tracer threshold we supply the same native mean pressure for a given lobe side. The inferred-to-native enthalpy ratio then equals the volume ratio. The [bipolar table](assets/peak_ellipse_scores_2026-12-16/bipolar.csv) sums the two inferred enthalpies before dividing by their native sum. Measuring external pressure and choosing an age would add further uncertainties.

## Registered decision at a jet mass fraction above 0.1%

| Method | Detections / 72 | Volumes within ×2 | Median volume ratio, all sides | Median log ratio [16th, 84th] among detections, dex |
|---|---:|---:|---:|---:|
| Seed/grow | 50 | 19 | 0.083 | −0.539 [−1.369, −0.263] |
| Radial | 60 | 26 | 0.468 | −0.274 [−0.428, +0.111] |
| Ellipse | 23 | 23 | 0 | +0.154 [+0.127, +0.174] |

An empty outline has zero volume, coverage and intersection over union, and undefined purity. We required at least eight more factor-of-two successes than **each** benchmark, positive median paired error reduction, no decline in paired median coverage or intersection over union, no additional failed sides and empty controls. Volume error is the absolute volume difference divided by the sum of the two volumes. The [clarification](../exchange/logs/2026-12-08-q032-ellipse-peak-selection.md) made ±0.10 dex a reporting target only.

| Ellipse relative to | Gained / lost within ×2 | Extra failures | Median error reduction | Median coverage change | Median intersection-over-union change |
|---|---:|---:|---:|---:|---:|
| Seed/grow | 23 / 19 | +27 | 0 | 0 | 0 |
| Radial | 21 / 24 | +37 | −0.387 | −23.6 points | −23.6 points |

All three methods left the 24 initial sides empty. These controls share two atmospheres. At least two of the three views gave volumes within a factor of two for 8 of 24 lobes with the ellipse, 8 with seed/grow and 10 with the radial method.

**Enclosed lobes.** On the 48 sides wholly within the aperture, the ellipse recovered 23 volumes within a factor of two. Each benchmark recovered six. The ellipse still missed 25 sides, against 20 for seed/grow and 12 for radial, and the median paired error reduction was zero against each. On the other 24 sides the corresponding counts within a factor of two were 0, 13 and 20. The enclosed subset was specified before fitting.

**Outline quality.** The 23 detections had median volume ratio 1.425, median coverage 94.6% and median purity 86.1%. All covered at least 75% of the footprint and none touched the aperture. Purity ranged from 79.5% to 92.5%, below the 95% required by DET-05. The 49 empty sides lacked a qualifying axial maximum after a deficit. This outcome alone cannot identify whether the deficit, peak prominence or available search radius limited the fit.

| Run | Ellipse detections at 10 / 30 / 40 Myr, each out of six | Gains / losses against seed/grow | Gains / losses against radial |
|---|---:|---:|---:|
| C-HI | 6 / 0 / 0 | 6 / 9 | 6 / 10 |
| C-LO | 0 / 0 / 0 | 0 / 6 | 0 / 4 |
| G-HI | 6 / 0 / 0 | 6 / 4 | 4 / 10 |
| G-LO | 0 / 5 / 6 | 11 / 0 | 11 / 0 |

## Sensitivity and the simulation diagnostic

Changing the [tracer edge](lobe_tracer_sweep_2026-12-15.md) changes the reference and the supplied pressure. The image masks remain fixed. Of eleven cuts, only the three loosest (0.000001, 0.00000316 and 0.00001) gave any qualifying ellipse sides, with six, five and two respectively. These exploratory comparisons cannot change the registered decision. Neither benchmark qualified a side at any cut.

Giving the ellipse the simulated lobe tip at the working cut raised the count within a factor of two to 36. The method still missed 36 sides and none passed the outline test. This diagnostic uses simulation information. It is separate from the three image-only methods.

## Reproduction and limits

The predictor was fixed at `afb1085` and retained after the development check at `2e8a348`. Commit `ddf5cee` bound the private seal before scoring. The [scorer](../../scripts/science/score_peak_ellipse_sweep.py) at `bdf07f1` recovered all 192 original benchmark scores including controls. A fresh replay reproduced all eight original scoring files byte for byte. The [independent review](../../scripts/science/review_tracer_sweep_results.py) verified the seal, 48 image hashes and 48 mask-package hashes. Its analytic ellipse volumes differed from our pixel-based ratios by at most 0.00355 in the primary comparison. All 72 primary coverage values agreed. Counts, paired gains and losses agreed at all eleven cuts. That review did not independently test ellipse aperture contact.

The [public export](../../scripts/science/release_peak_ellipse_scores.py) retains numerical scores and registered labels. Input images, targets, masks, fit parameters and correspondence stay private. The public replay checks the released scores against native totals and regenerates the [image-tip scores](assets/peak_ellipse_scores_2026-12-16/image_tip.csv), [summaries](assets/peak_ellipse_scores_2026-12-16/summary.csv), paired and bipolar tables and decision. Repeating the original extraction requires the private data.

```sh
uv run --no-sync python scripts/science/release_peak_ellipse_scores.py
uv run --no-sync python -m pytest -q tests/test_release_peak_ellipse_scores.py
```

The compressed table contains 2,376 science scores (72 sides × three methods × eleven cuts), 72 control scores and 72 separate simulation-tip scores. The three observer arms are `seed_grow`, `radial` and `image_tip`. The assisted diagnostic is `tracer_tip`. A control passes when it is empty. In the paired table, `bracketed` uses zero for a missing detection. Any interpretation about two measured volumes bracketing the reference must first restrict to joint detections.
