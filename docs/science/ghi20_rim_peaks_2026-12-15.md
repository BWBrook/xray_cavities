# Does the inner brightness peak locate a better edge?

**Decision before the 36 comparison images and 12 controls.** Keep the [7 December image-tip algorithm](../../scripts/science/peak_guided_ellipse.py) unchanged at revision `afb1085`. Every one of the 24 flank profiles in G-HI at 20 Myr has just one peak meeting the brightness and prominence requirements. Neither inner-peak rule changes a pixel on any of the six sides. We therefore have no evidence here for changing the edge, and no test of how either alternative behaves when two peaks are resolved.

[Patrick’s question](../exchange/logs/2026-12-08-q032-ellipse-peak-selection.md) · [Pre-specified comparison](tracer_sweep_plan_2026-12-15.md) · [Original pilot](ghi20_peak_ellipse_development_2026-12-07.md) · [Code](../../scripts/science/check_ghi20_rim_peaks.py)

![The peak symbols coincide on all profiles. The vertical lines show the projected tracer and compression edges.](assets/ghi20_rim_peaks_2026-12-15/rim_profiles.png)

The axes show signed transverse distance and brightness relative to the smoothed on-axis value. Each panel combines two independent flanks. The three symbols coincide. The tracer and compression markers are outer pixel edges at the nearest axial row to the centre of each cut. They were measured after selecting the peaks. The compression marker uses the primary G-HI/20 layer. Its physical interpretation remains provisional.

The single peak lies **8.0–10.5 kpc beyond the tracer edge** at one-third length, compared with −0.07 to +4.92 kpc at two-thirds length. The smallest offset is below one sample spacing. All 24 peaks lie inside the outer compression edge. A peak between these edges need not locate either one. All three rules give the same ranges over the six sides.

| Quantity | Range |
|---|---:|
| Projected tracer area enclosed | 89.2–93.0% |
| Selected area outside the footprint | 712–797 kpc² |
| Tracer volume behind selected pixels, weighted by depth | 95.6–98.0% |
| Revolved volume error relative to native | +28.8 to +51.8% |

**Resolution.** Removing the original 2 kpc peak exclusion still leaves one qualifying peak per flank at each Gaussian smoothing width of 0.5, 0.75, 1 and 1.25 kpc. Thus none of the separation or dip choices can matter here. At 0.5 kpc sampling, two local maxima with a sample between them must be at least 1 kpc apart. At the primary smoothing width the Gaussian has a full width at half maximum of 2.35 kpc. Close physical features may blend. Even the separation-only alternative inherits the original log-prominence test. We cannot exclude weaker or unresolved structure.

[Peaks and edge positions](assets/ghi20_rim_peaks_2026-12-15/peaks.csv) · [Sensitivity](assets/ghi20_rim_peaks_2026-12-15/resolution.csv) · [Six matched sides](assets/ghi20_rim_peaks_2026-12-15/masks.csv)

## Freeze and custody

The [prediction runner](../../scripts/science/seal_peak_ellipse.py) pins the original predictor, geometry code, DET-05 packages and view manifest. Only current brightness and four sky axes pass to the predictor. Each mask or empty failure and its fit record will be sealed before opening the new comparison targets or pressure integrals. The [registered relative rule](peak_ellipse_and_tracer_protocol_2026-12-07.md) governs adoption. Patrick confirmed that ±0.10 dex among detections with a fully enclosed footprint is a target. This is a new method on an exposed benchmark.

The [site repeat](assets/lobe_tracer_sweep_2026-12-15/repeatability.json) and [19 job receipts](assets/lobe_tracer_sweep_2026-12-15/native_run.json) establish output identity. Both G-HI/20 passes produced identical bytes. Its primary native totals and three masks passed the historical checks before the remaining 18 tasks were submitted. The comparison files have been checked by digest only at this point.
