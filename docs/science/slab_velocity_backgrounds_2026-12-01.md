# Velocity-excluded X-ray backgrounds on midplane slabs

Using the evolved gas velocity to exclude pixels from the background fit drew a false cavity on the undisturbed image in **12 of 18 case-ages at each depth**. In the six where both time-zero outlines were empty, the median paired change in coverage was **+1.0 percentage point at ±30 kpc and +0.4 at ±10 kpc**. The clearest gain was C-HI at 10 Myr in the thinner slab. Its outline added 180.9 kpc² inside the lobe, of which 180.0 kpc² was more than 5% dimmer than at time zero. The larger median gains across the whole cohort depend on cases that fail their controls. [Results grouped by both controls](assets/slab_velocity_review_2026-12-01/strata.csv) · [Pixel overlap in the six cases with empty controls](assets/slab_velocity_2026-12-01/clean_control_overlap.csv)

## Eighteen case-ages

Each coverage value is the median of 18 bipolar area ratios, with the two hemispheres summed first. False exterior is the total selected area outside the full projected tracer lobe. Each snapshot contributes once. The previously examined G-HI/20 pilot is reported separately. All images use the same native-y sightline and 1-keV emission prescription. [Supervisor's request](../exchange/logs/2026-11-30-velocity-excluded-slab-background-request.md)

| Emitting depth | Unmasked coverage | Velocity-excluded coverage | Unmasked false area (kpc²) | Velocity-excluded false area (kpc²) | Lobe area gained / lost on refitting (kpc²) |
| --- | ---: | ---: | ---: | ---: | ---: |
| ±30 kpc | 58.9% | 67.3% | 171,217 | 167,401 | 8,887 / 539 |
| ±10 kpc | 81.2% | 87.5% | 176,390 | 202,794 | 5,712 / 6 |

At full depth, the same velocity-excluded fit covered a median 42.25% of the lobe in these 18 views. The ±30-kpc fit covered more than its own full-depth counterpart in 17 of 18 snapshots. The ±10-kpc fit did so in all 18. The median fractions of the footprint physically dimmed by more than 5% against their matched initial images were 67.7% and 91.2% in the two slabs. These photometric values reproduce the earlier slab measurements. [Matched full-depth ratios](assets/slab_velocity_2026-12-01/cohort_summary.csv) · [Earlier physical dimming measurements](four_case_midplane_slab_results_2026-11-26.md)

Summed false area changed by −2.2% at ±30 kpc and +15.0% at ±10 kpc. The eight group case-ages supplied 90–98% of the false area under either fit and failed both controls at each depth. The small net change at ±30 kpc combines 21,218 kpc² removed with 17,401 kpc² newly selected. At ±10 kpc those figures were 3,640 and 30,045 kpc². Only 1.6% and 4.4% of the exterior selected by the velocity-excluded fit had dimmed by more than 5% against the matched initial slab. Median purity among detected bipolar outlines fell from 85.0% to 81.5% at ±30 kpc and from 84.7% to 73.2% at ±10 kpc. [Side and bipolar area accounts](assets/slab_velocity_2026-12-01/areas.csv) · [False area by control outcome](assets/slab_velocity_review_2026-12-01/strata.csv)

![Median bipolar lobe coverage and summed false exterior area for the 18 comparison case-ages, grouped by slab depth and fit](assets/slab_velocity_2026-12-01/slab_comparison.png)

## Exposed G-HI/20 pilot

| Emitting depth | Unmasked coverage | Velocity-excluded coverage | Unmasked false area (kpc²) | Velocity-excluded false area (kpc²) |
| --- | ---: | ---: | ---: | ---: |
| ±30 kpc | 67.1% | 73.4% | 15,335 | 14,037 |
| ±10 kpc | 79.7% | 85.4% | 14,417 | 17,111 |

At 19.99961 Myr the full-depth velocity-excluded fit covered 58.5%. On the thin slab its outline overlapped more of the lobe and extended over more exterior gas. Both slab controls produced false outlines. [Pilot scores and matched full-depth baseline](assets/slab_velocity_2026-12-01/cohort_summary.csv)

## What the initial controls show

At each depth the four cases have distinct initial image hashes. Within an atmosphere the high- and low-power images differ on 716 pixels, all within 0.75 kpc of the source, and give identical outline areas. All fast initial cells lie within 0.417 kpc of the midplane, so both slab depths use the same physical initial exclusion.

| Background fit applied to the initial image | ±30 kpc | ±10 kpc |
| --- | ---: | ---: |
| Cluster, unmasked or initial-velocity exclusion, both powers | empty | empty |
| Group, unmasked or initial-velocity exclusion, both powers | 27,028 kpc² | 30,936 kpc² |
| Evolved-velocity exclusion on matched initial image, 18 comparison case-ages | 12/18 nonempty | 12/18 nonempty |

The last row holds the evolved gap in fitting support fixed while restoring initial brightness. All eight group case-ages and four C-HI ages from 20 to 50 Myr produced false outlines at both depths. The pilot also produced support-matched false areas of 21,592 and 25,213 kpc². This demonstrates that exclusion and extrapolation can yield apparent cavities on the initial atmosphere, including in C-HI where the physical initial control was empty. Low gas speed identifies fitting pixels and does not establish that their brightness is undisturbed. [False areas, status, control overlap with the evolved lobe, and mask identity](assets/slab_velocity_2026-12-01/initial_controls.csv)

| Result on the initial image | Case-ages | Median paired coverage change at ±30 kpc | At ±10 kpc |
| --- | ---: | ---: | ---: |
| Both fits empty (C-HI/10 and five C-LO ages) | 6 | +1.0 points | +0.4 points |
| Only the velocity-excluded fit selects area (C-HI/20–50) | 4 | +6.5 points | +4.3 points |
| Both fits select area (group runs) | 8 | +7.7 points | +5.3 points |

Each entry is the median of the case-by-case change in the fraction of the full projected lobe covered. In C-HI/20–50 the velocity-excluded initial outlines alone cover medians of 11.9% and 8.2% of the later lobe. [Control-stratified arithmetic](assets/slab_velocity_review_2026-12-01/strata.csv)

In C-HI/10 at ±10 kpc, lobe coverage rose from 71.8% to 79.5%, a gain of 7.8 points using unrounded areas. A direct comparison with the matched initial image shows that 99.5% of the newly selected lobe area had dimmed and no previously selected lobe area was lost. At ±30 kpc the same fit reduced coverage from 32.5% to 29.0%. In C-LO/10 at ±30 kpc both fits missed the lobe entirely although 33.4% of it dimmed. Smaller genuine gains also occur. At C-LO/30 in the same ±30 kpc slab, the refit newly selected 29.6 kpc² of dimmed lobe and lost no dimmed lobe, a net gain of 3.1% of the footprint. The pixel check reproduced all 48 published outline hashes for the two fits, their matched controls, both depths and the six case-ages. [Areas gained and lost on dimmed sightlines](assets/slab_velocity_2026-12-01/clean_control_overlap.csv) · [Pixel-check script](../../scripts/science/check_slab_dimming_overlap.py)

## How the comparison was made

Each exclusion contains sightlines with positive native path length through at least one cell whose three-component speed reaches 100 km/s. The speed cut includes all gas. Brightness always includes every emitting cell in the slab. Both fits use the existing 180-kpc fitting aperture, 5-kpc annuli, 12 angular sectors, retained-pixel median and 10-kpc Gaussian smoothing. Gaps between measured bins interpolate in brightness. A missing centre uses the slope of log brightness against radius in the first three supported bins, or two if only two exist. Both fits select strict deficits greater than 5% within 120 kpc, using eight-connected components of at least 25 kpc² in each hemisphere. [Registered fitter](../../scripts/science/fit_source_excluded_background.py) · [Original protocol](source_excluded_background_protocol_2026-11-25.md)

Every evolved fit had enough support. At each depth, 13 of the 18 comparison snapshots required central extrapolation, reaching as far as 55 kpc. Low-speed fitting pixels still overlapped the full projected lobe in seven snapshots at ±30 kpc and nine at ±10 kpc. Two of 36 sides had empty velocity-excluded outlines at ±30 kpc, and none did at ±10 kpc. Eight and ten selected sides respectively touched the aperture. At both depths ten sides had part of their full tracer target beyond it. The denominators include that missed area. The table also gives each slab's own tracer area and retained volume separately. [Annular support and slope anchors](assets/slab_velocity_2026-12-01/fit_support.csv) · [Per-annulus measurements and interpolated or extrapolated bins](assets/slab_velocity_2026-12-01/annuli.csv.gz) · [Side scores](assets/slab_velocity_2026-12-01/areas.csv)

Nineteen existing native outputs supplied the velocity projections. Their full-depth sky masks and underlying fast-cell counts reproduce the existing source-exclusion archive. Perpendicular containment also verifies ten evolved ±30-kpc masks and all physical initial exclusions. All 38 original evolved outlines and 38 original initial outlines match their archived hashes, and every original annular median and smoothed profile reproduces. A second implementation, previously written by Claude for DET-06, reproduces all 190 profiles and outlines from the same brightness images and speed masks. The new comparison was run by Codex on previously inspected simulations and uses simulation-only velocities and tracer evaluation. [Input and outline receipts](assets/slab_velocity_2026-12-01/receipts.json) · [Native compute accounting](assets/slab_velocity_2026-12-01/native_accounting.json)

The collaboration archive holds 19 paired map sheets, one per case-age. Each shows both deficit maps and outlines, the tracer boundary, the velocity exclusion, the radial fits, measured annuli and extrapolation. The index is `private_archive/stas_2026-12-01/slab/figures/index.html`. The same directory tree is bundled in `private_archive/stas_2026-12-01/slab/slab_velocity_panels.zip`. The public aggregate tables retain the full tracer criterion `tr1 > 0.001`. [Figure archive digest](assets/slab_velocity_2026-12-01/figure_receipt.json)

The independent rerun from the retained project archives uses scikit-image 0.26.0.

```sh
uv run --with scikit-image==0.26.0 python scripts/science/measure_slab_velocity.py \
    --check-independent --output docs/science/assets/slab_velocity_2026-12-01 \
    --figures private_archive/stas_2026-12-01/slab/figures
.venv/bin/python scripts/science/summarise_slab_velocity.py \
    --directory docs/science/assets/slab_velocity_2026-12-01 \
    --figures private_archive/stas_2026-12-01/slab/figures
.venv/bin/python scripts/science/check_slab_dimming_overlap.py
```
