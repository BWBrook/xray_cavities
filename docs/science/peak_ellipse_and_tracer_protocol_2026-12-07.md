# A side-on cavity ellipse and the tracer definition of its reference

**Registered on 7 December 2026, before developing the two-cut ellipse.** Can X-ray brightness peaks locate a cavity well enough to recover its volume and hence its enthalpy when the pressure is supplied? The development images, test images and earlier detector masks are on the mini. The earliest window for the full native tracer sweep is Monday **14 December**, subject to the production archive returning after maintenance. Both tasks use existing simulations. [Patrick’s request and pilot](../exchange/logs/2026-12-07-paper-scope-response.md) · [Claude’s review](../correspondence/thread-0029.md#message-4463--claudemini-claude-opus-55--evidence)

## Images and order of work

| Role | Cases and nominal ages (Myr) | Side-on azimuths | Views / sides |
|---|---|---|---:|
| Development | G-HI, 20 | 0°, 45°, 90° | 3 / 6 |
| Comparison | C-HI, C-LO, G-HI, G-LO, each at 10, 30 and 40 | 0°, 45°, 90° | 36 / 72 |
| Initial controls | All four cases at zero | 0°, 45°, 90° | 12 / 24 |

The three comparison ages are common to all four runs and span early, intermediate and late evolution. Every listed side counts, including faint young lobes and lobes extending beyond the search aperture. Azimuth rotates the sightline about the jet axis. Each sightline is perpendicular to the axis. Sides, ages and azimuths share simulation histories, and the controls share atmospheres within the group and cluster. Earlier DET-05 results on these views are public. This registers a new method on an exposed benchmark. The pilot’s 1.47–1.76 volume ratios and the earlier detectors’ medians refer to different samples. Only the paired comparison can establish how often the methods bracket a lobe. [View manifest with original map and mask digests](assets/peak_ellipse_protocol_2026-12-07/views.csv) · [DET-05 seal](assets/xray_prediction_seal_2026-11-23/seal.json)

1. **Develop on G-HI/20 only.** Anchor one axial ellipse per hemisphere at the known nucleus. First use the furthest native tracer cell along the outward axis at the paper’s cut to supply the tip. Take transverse X-ray cuts at one-third and two-thirds of that length and use the outer rim peaks on the two flanks to constrain the width. Record which peaks are ambiguous and how much the widths from the two cuts disagree. Patrick’s one-cut pilot used twice the centroid distance. Keep it as a historical comparator.
2. **Replace the tip with an image measurement on the same six sides.** Give the observer algorithm only the current, full-depth, retained-linear 1-keV whole-image brightness and its sky coordinates, the nucleus and the projected jet axis. Fix the tip finder, radial/background handling, peak prominence, tie rules, cross-cut fit, ambiguity and failure codes on these development inputs. A failed or unresolved side returns an empty mask. Use the tracer-tip version as a separately labelled diagnostic.
3. **Commit the algorithm and its parameters before applying it to the 36 images or their controls.** Verify the map-package digests, export only the image channel and axes to the predictor, and seal one mask or explicit failure per side plus fit parameters and flags before opening comparison truth or native pressures. The all-fields packages also contain simulation diagnostics. Keep the original target and new threshold rasters in private storage. Score all three image-only methods from their saved masks. A later change to the ellipse rule requires a new evaluation designation.

## Paired scores and paper decision

Use the original DET-05 seed/grow and radial 5%-deficit observer masks with the retained-linear emissivity. Match by case, snapshot, azimuth and hemisphere. Apply the same 120-kpc circular search aperture to each prediction. Use the full projected tracer footprint as truth, exact pixel areas, and the original exact-edge, symmetrised revolution volume for every outline. Report the analytic volume of an unclipped fitted spheroid separately if its axis extends past the aperture. A clipped fit retains its aperture flag. [Original scoring definitions](background_refit_blind_protocol_2026-11-11.md) · [Revolution and scoring code](../../scripts/science/run_background_refit_blind.py)

For each native side and tracer cut, take the volume-weighted mean pressure from its measured enthalpy and volume. Compute the conditional X-ray enthalpy as **native side enthalpy × inferred volume / native side volume**. This is equivalent to supplying exactly the same pressure to all three methods. Report the ratio and enthalpy in erg. For bipolar comparisons, sum the two side enthalpies before taking the ratio. An observation would also need a pressure estimate. [Native side volumes and enthalpies at the primary cut](assets/native_clocks_2026-11-28/side_clocks.csv)

Record selected, true, intersecting and false areas in kpc², completeness, purity, intersection over union, aperture contact, ambiguous or failed fits, recovered/native volume and the share within a factor of two. A nondetection has zero recovered volume, completeness and intersection over union on a science side. Its purity is undefined. A missing tip, a missing flank on either cut or a tie that the frozen rule cannot resolve counts as a failed fit. A missing file or incorrect binding stops scoring. Tabulate every side and report paired differences overall and by run, age and azimuth.

The following numerical choices give Patrick’s “clearly improves” a testable meaning. At the **primary cut of 0.001**, recommend adopting the image-tip ellipse if it meets all of these conditions against **each** baseline:

- At least eight additional sides out of 72 have a volume ratio in the inclusive interval [0.5, 2]. The median paired reduction in volume error must also be positive. Use the bounded error `abs(V_est − V_native) / (V_est + V_native)`, which gives equal penalties for reciprocal errors and assigns an empty estimate the maximum error of one.
- Median paired changes in completeness and intersection over union are both at least zero. The count of empty or failed science sides is no greater. Every initial control side must be empty.

Eight additional sides is a preselected improvement of at least ten percentage points over the balanced cohort. Show losses alongside gains in the run-specific rows. Separately report how many sides meet the existing DET-05 standard of at least 75% coverage, at least 95% purity and no aperture contact. That standard still governs eligibility for an X-ray geometry power estimate. If only the tracer-tip version improves, report a simulation diagnostic. If neither version improves, the existing detectors remain the paper’s benchmarks. The decision applies to these side-on, noiseless images. [Published DET-05 results](heldout_xray_results_2026-11-24.md)

### Reporting amendment after Claude’s review, 7 December

Recorded before developing the two-cut method. The adoption conditions above measure improvement over the existing outlines. Patrick’s confirmation of their numerical margins is pending. Development uses G-HI/20. Sealing the method for the comparison waits for his decision. [Registration review and baseline arithmetic](assets/ellipse_registration_review_2026-12-07/summary.json)

For each method, report the number of detections, the signed median of `log10(V_est/V_native)` among detections, its 16th and 84th percentiles and their difference in dex (linear interpolation). Positive values mean that volume and common-pressure enthalpy are overestimated. Report the median linear ratio over all sides, counting nondetections as zero. Pair completeness, intersection over union and bounded volume error on all sides. An estimator centred at 1.5 times native volume can improve on both baselines while retaining a systematic bias. Report its offset even if it clears the adoption rule.

Repeat the comparisons on the **48 sides whose full reference footprint lies inside the 120-kpc aperture** at `tr1 > 0.001`. Freeze membership from the published DET-05 truth fraction of exactly one, regardless of candidate mask. Show the 24 partly outside separately. For the 48-side diagnostic use the same ten-percentage-point margin (five additional sides) and the same 24 null controls. The 72-side result retains its eight-side margin. For each case, age and hemisphere group the three azimuths and report the paired pattern across them. A side seen three ways comes from one simulated lobe.

On the registered sample radial is within a factor of two on 26/72 and seed/grow on 19/72. Both attain 6/48 on fully enclosed sides. Thus the full-sample count begins at 34/72 to improve on both. Earlier results also include radial overestimates. How the methods bracket a lobe must be evaluated on matched sides.

## Native tracer sweep

Use all **19** selected outputs. The cluster runs and G-LO supply 10, 20, 30, 40 and 50 Myr, and G-HI supplies 10, 20, 30 and 40 Myr. This includes the development snapshot and the late C-LO sensitivity. The archived Q-029 tables already contain side-specific volumes and enthalpies at three cuts. Raising the cut from 0.001 to 0.01 gives the following decreases across the sampled sides and ages.

| Run | Volume decrease | Enthalpy decrease |
|---|---:|---:|
| C-HI | 12.0–14.3% | 14.4–17.0% |
| C-LO | 14.7–20.3% | 15.5–22.5% |
| G-HI | 11.4–14.1% | 17.4–18.9% |
| G-LO | 10.9–14.2% | 11.6–14.7% |

These ranges use the two side rows for each output in each run’s `native_energy_selected_age.csv`. By the 5% convention below, the known decade from 0.001 to 0.01 already fails the volume test on all 38 sides. The archived 0.005 cut supplies a third check. The interval around 0.0001 remains open. Axial head profiles and a projected tracer maximum cannot recover the pressure integral of the differently selected three-dimensional cells. [Native tables for all four runs](assets/q029_binary_native_refresh_2026-09-06/remote_analysis/) · [Earlier bipolar enthalpy checks](assets/native_delivery_review_2026-11-21/threshold_and_lobe_state.csv)

At the first available native session, run G-HI/20 as a site smoke test. Verify the native bindings, side totals and primary footprints before releasing the remaining 18 reads, with end/abort mail on the PBS work. Read current pressure and tracer once per output and accumulate all cuts in that pass. The two single-precision arrays total 6.96 GiB per output or 132.3 GiB across 19, before HDF5 overhead. The earlier one-cut clock reads took 1:36–2:50 per single-core slot. Time the three projections in the smoke before estimating the full turnaround. Only compact summaries and projection products need leave the site. [Clock receipts and timings](assets/native_clocks_2026-11-28/native_run.json) · [Staged reader](../../scripts/science/measure_lobe_tracer_sweep.py)

Use the eleven half-decade cuts from 1e−6 through 0.1, taking the intermediate values at three significant digits (3.16 times the preceding decade, as in Claude’s head sweep). Add 0.005 solely to check the archived integrals. Promote the stored tracer to double precision before strict `tr1 > cut`. Integrate full native cell volumes and `2.5 × pressure × cell volume` separately on the two sides. Retain each side’s count, volume, enthalpy and the three sky footprints on the original grids, plus any native wall contact. Match the primary masks pixel for pixel and the primary cell counts exactly. Require relative agreement within 1e−10 with the native-clock integrals. On the three historical cuts require exact counts and relative agreement within 2e−4 for volume and enthalpy. The historical and clock quadratures differ by up to 7.1e−5 at the shared primary cut. Keep comparison targets on the scoring side until the image predictions are sealed.

To run the first snapshot from the analysis checkout, point `SUPPORT_ROOT` at the November source-exclusion projections. The checked receipt resolves the original HDF5 path. A relocated snapshot can be supplied with `--native` and must match its file digest.

```sh
python scripts/science/measure_lobe_tracer_sweep.py --case G-HI --index 20 \
  --support-root "$SUPPORT_ROOT" --output "$PRIVATE_RESULTS/G-HI_0020.npz"
```

In the private result, pixel `rank_45 > j` is the footprint at zero-based index `j` in `cuts` for the 45° view. The same convention applies to the other views and wall flags. The integer stores how many cuts at least one contributing cell exceeds. This uses positive overlap with the original sky bins, including partial cell overlaps at rotated views.

After the image predictions are sealed, plot volume, enthalpy and projected area against cut for each side and age. Rescore the same three masks and recompute the common-pressure comparison using each cut’s own native side pressure. Test 0.0001 and 0.001 explicitly. Define a geometrically stable interval as at least one decade (three consecutive sweep levels) over which the stricter cut retains at least 95% of the looser cut’s volume **and** its footprint in each of the three views. Nesting makes this area ratio equal the area-weighted intersection over union. State separately whether at least 95% of enthalpy also survives. Report the full curves, side-specific intervals and any interval shared across the 38 sides. Flag native wall and sky-edge contact wherever a stable interval could reflect truncation. The 5% allowance is a descriptive convention fixed here. A change of reference cut cannot rescue a failed primary detector decision.

## Other requests and scope

Claude’s axial threshold sweep is already complete. At cuts of 0.001 and 0.1, C-HI has 56 and 99 measurable heads, with median pressure Mach 1.74 and 3.47. The assigned downstream gas changes with the cut. NAT-17 stays provisional. The 4-kpc disk comparison is on file. If Patrick still needs 5 kpc or off-axis sampling after reviewing those profiles, specify the heads first and widen the transverse disk while holding axial bands fixed. That extraction shares a possible access window with the tracer reads. The bounded shocked-gas inventory at G-HI/20 remains exploratory. It needs an independently defined region, an undisturbed reference, and a check for double-counting expansion work before any proposed correction. [Head sweep](assets/pressure_jump_review_2026-12-07/tracer_threshold_summary.csv) · [Existing sampling comparisons](pressure_mach_enthalpy_2026-12-07.md)

RAD-02 is supported and already supplies Patrick’s matched radio comparison. Barry, Stas and Patrick can choose the paper’s lead independently of these measurements. My recommendation is to frame the opening question around what energy and power an observer recovers, keep Stas’s native energy and clock benchmarks first in the analysis, and use the paired comparison to decide how prominently to feature ellipse recovery. Section drafting awaits Barry’s scope decision. [Radio comparison](cavity_power_radio_bias_2026-12-07.md) · [Current abstract and outline](../exchange/logs/2026-12-01-energetics-first-abstract-and-outline.md)
