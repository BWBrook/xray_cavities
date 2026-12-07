# X-ray rim peaks recover much of the G-HI/20 footprint and overestimate its volume

On G-HI at 20 Myr, an ellipse fitted to the current X-ray image covered **89.2–93.0%** of the projected tracer lobe on all six development sides. Its volume was **1.29–1.52 times native** (median 1.34). Supplying the native mean pressure gives the same factor for enthalpy. The selected rim peaks sit well outside the tracer edge near the base of each lobe. Only 86.8–88.2% of the selected area belongs to the lobe, below the registered 95% purity threshold on every side. These are two lobes of one simulated source, viewed at three side-on azimuths. [All side scores](assets/ghi20_peak_ellipse_development_2026-12-07/side_scores.csv) · [Patrick’s request and earlier one-cut pilot](../exchange/logs/2026-12-07-paper-scope-response.md)

![Side-on X-ray images of the G-HI lobes, showing the bright flank peaks, fitted ellipses and narrower tracer footprint near the nucleus](assets/ghi20_peak_ellipse_development_2026-12-07/ghi20_peak_ellipses.png)

The grey scale shows current 1-keV brightness divided by the equatorial brightness at the same projected radius (brighter shades mean a larger ratio). The cyan points are the two pairs of transverse rim peaks fitted on each side. The orange outlines come from the image alone. The green tracer contours were added for scoring and display.

## Replacing the native tip with an image tip

| Method on the same six sides | Recovered/native volume, median [range] | Signed median log ratio (dex) | 16th–84th percentile width (dex) | Lobe area covered | Purity |
|---|---:|---:|---:|---:|---:|
| Seed/grow | 0.62 [0.49–0.68] | −0.206 | 0.136 | 55–68% | 99.8–100% |
| Radial 5% deficit | 1.09 [1.01–3.99] | +0.037 | 0.591 | 49–60% | 44–80% |
| Two cuts, native tracer tip | 1.46 [1.45–1.58] | +0.164 | 0.008 | 96–98% | 86–90% |
| Two cuts, X-ray tip | 1.34 [1.29–1.52] | +0.128 | 0.048 | 89–93% | 87–88% |

All four methods returned six detections. The two baseline replays matched their saved full-depth, exact-image masks pixel for pixel. Both ellipses were within a factor of two on six sides. Seed/grow and radial each reached four. All four methods had zero sides meeting the full DET-05 standard. Radial’s near-unit median hides a fourfold volume overestimate at 0°. The two baseline methods can therefore lie on opposite sides of the native volume even on the same target. [Areas, volumes and common-pressure enthalpies](assets/ghi20_peak_ellipse_development_2026-12-07/side_scores.csv)

The native tips are 102.32 and 103.20 kpc from the source. The brightest qualifying axial caps put the image tips at 94.0–99.0 kpc, **4.2–8.7 kpc inward** on the matched sides. The shorter ellipse partly offsets its excessive width. Even so, it selects 712–797 kpc² outside the lobe per side. Its common-pressure enthalpies are 3.94–4.63 × 10⁵⁹ erg, against 3.05–3.06 × 10⁵⁹ erg in the corresponding native lobes.

The tracer-tip diagnostic locates the width error. At one-third length, all twelve outer X-ray peaks lay **29–50% farther from the axis** than the outer tracer pixel edge in the matching row. At two-thirds length they lay **1–10% farther out**. Keeping the same native tip and spheroid shape but substituting the measured tracer flank widths gives 1.03–1.13 times native volume. The widths explain most of the excess in this diagnostic. Identifying the gas at a brightness peak as shocked would require a separate measurement. [Measurements at both cuts](assets/ghi20_peak_ellipse_development_2026-12-07/transverse_cuts.csv)

A second Codex calculation took the fitted lengths and semiaxes, rebuilt all twelve ellipse masks and integrated contiguous row spans on the same three development grids. It reproduced every mask, the four tracer flank widths per fit, and the image-tip volume ratios within 1.4 × 10⁻¹⁵. This checks geometry and scoring given the fitted parameters. Analytic and rasterised image-tip volumes agree within 0.061%. [Geometry checks and fit receipts](assets/ghi20_peak_ellipse_development_2026-12-07/development.json)

## The development candidate

The predictor receives the complete current retained-linear image, its sky coordinates, the nucleus and the known jet axis. Distances are in kpc. It samples at 0.5-kpc intervals by bilinear interpolation and smooths one-dimensional profiles with a Gaussian of standard deviation 1 kpc. The search aperture is the same 120-kpc circle as DET-05. [Predictor](../../scripts/science/peak_guided_ellipse.py)

1. For the **image tip**, take an axial strip from −3 to +3 kpc about the jet axis. At each point divide by the median brightness on ten equatorial rays at the same projected radius (0°, ±6°, ±12° and the opposite rays). Smooth the median strip ratio as a function of axial distance. A cap must follow at least 3 kpc of continuous deficit of 5% or greater beyond the central 3 kpc. Require a cap at least 10% above the reference and a peak prominence of at least ln(1.10) on the log profile. Use the most prominent cap. If the next cap has at least 80% of its log prominence, flag competing tips and return an empty side.
2. For the **width**, average the raw X-ray brightness across a ±1-kpc axial band at each of one-third and two-thirds of the measured length. Smooth each transverse profile. On each flank take the outermost local peak at least 5% brighter than the smoothed on-axis brightness and with log prominence of at least ln(1.10). Resolve peaks at least 2 kpc apart and record all qualifying candidates. Missing peaks are failures. A ratio greater than 1.5 between the largest and smallest of the four implied transverse semiaxes also returns an empty side. All six development sides had a single qualifying cap and a single qualifying peak on each flank.
3. For a nucleus-anchored spheroid of axial length $L$ and transverse semiaxis $b$, the half-width at fractional length $f$ is $2b\sqrt{f(1-f)}$. Average the four width-derived values of $b$. Rasterise each ellipse on the original sky grid and score it with the DET-05 exact-edge revolution integral. The analytic volume $2\pi Lb^2/3$ is a check. The native-tip diagnostic uses the identical width rule with the furthest outward tracer cell face supplied.

The development driver verifies the three registered package hashes and exports only current brightness and the four sky coordinate arrays to each image-only subprocess. Tracer depths, native stocks and baseline masks enter evaluation separately. The 36 comparison images and 12 control images have yet to be opened by the new method. This is a development candidate. Its parameters and predictions have not been sealed. [Driver](../../scripts/science/develop_ghi20_peak_ellipse.py) · [Registration and view manifest](peak_ellipse_and_tracer_protocol_2026-12-07.md)

To reproduce locally with the three original G-HI/20 emission packages and their completion receipt, use a fresh output directory:

```sh
uv run --no-sync python scripts/science/develop_ghi20_peak_ellipse.py \
  --maps "$GHI20_EMISSION" --output "$NEW_DEVELOPMENT_RESULTS"
```

## Decision for Patrick before sealing

The registered full-sample improvement requires at least 34/72 sides within a factor of two, paired gains in volume accuracy without loss of projected overlap, no extra failures, and empty initial controls. The amended report also gives signed bias and scatter, the 48 fully enclosed sides, and comparisons grouped by physical lobe. On those 48 sides the two baseline methods each achieve factor-of-two accuracy on six. Their detected-side median biases are −0.337 dex for radial and −0.785 dex for seed/grow. [Baseline report on all three aperture groups](assets/peak_ellipse_protocol_2026-12-07/baseline_bias.json)

**Should meeting the relative improvement rule suffice for adoption as the paper’s main recovery method, or should adoption also require absolute median signed bias within 0.10 dex on the detected, fully enclosed sides?** I recommend the additional condition if the paper will present the resulting volumes as accurate. It would require a central ratio between 0.79 and 1.26 while the original failure and overlap conditions remain in force. This is a proposal made after inspecting G-HI/20 and the published benchmark summaries. The comparison images are still available for a prospective application once Patrick confirms the rule.
