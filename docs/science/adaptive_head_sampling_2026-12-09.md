# Where does the pressure jump sit at the jet head?

The pressure drops Patrick identified lie at 145.28 kpc in C-HI at 30 Myr (+z) and 200.63 kpc in G-HI at 40 Myr (−z). A separate feature he identified in C-HI at 32 Myr (−z) is a downstream pressure crest at 147.15 kpc. The three high-power examples illustrate the limit of an axial disk average. Cells classified as lobe occupy 95–100% of the volume of their peak-pressure bands. The pressure of shocked ambient gas in those bands remains unresolved. In the weak C-LO example the entire band is ambient by the tracer cut, and its inferred Mach stays close to 1.13. [Patrick’s review](../exchange/logs/2026-12-08-shock-head-sampling-response.md) · [Annotated comparisons](assets/adaptive_head_sampling_2026-12-09/patrick_review_profiles.png)

A subsequent comparison with the front’s advance narrows the interpretation. For the three visual high-power examples, the peak bands give Mach 4.75, 5.32 and 14.45 (C-HI/30+, C-HI/32−, G-HI/40−), compared with 6.88, 6.63 and 16.88 from five-output fits. All 93 sides that pass the width and tracer criteria below stand outside the tracer tip. The pressure of the weakly tagged subset in a mixed crest remains to be measured. [Front speeds, timing sensitivity and the low-power exceptions](head_front_speed_check_2026-12-09.md) · [Native pressure test](head_tracer_pressure_protocol_2026-12-09.md)

## Moving the downstream band at the original face

We held the head face, the 2-kpc transverse disk and the two upstream planes fixed. The original downstream band uses two planes. The alternative uses three planes around the nearest resolved pressure enhancement behind the face. The bar on each plot spans the selected planes at their volume-weighted mean pressure. We fixed the rule before applying it across the annual histories. The eight illustrated profiles had already been examined in development. [Sampling protocol](adaptive_head_sampling_protocol_2026-12-09.md) · [Four further profiles](assets/adaptive_head_sampling_2026-12-09/additional_review_profiles.png)

| Case | Previously qualified sides | Median ratio of peak-band to original Mach at the same face | Peak band entirely ambient |
|---|---:|---:|---:|
| C-HI | 56 | 2.72 | 4 |
| C-LO | 49 | 1.04 | 32 |
| G-HI | 74 | 1.34 | 32 |
| G-LO | 88 | 1.24 | 0 |

At the accepted C-HI/32− face of 154.20 kpc, moving only the downstream band raises the pressure-jump Mach from 1.25 to 5.46. The highest three-plane mean available entirely in ambient cells at that face gives Mach 1.18. In the band giving 5.46, fully lobe-classified planes alone account for at least 62% of the downstream pressure integral. This lower bound uses only planes with every cell above the 0.001 tracer cut. The remaining planes have a disk-averaged pressure that cannot be split by tracer using the archive. [Band edges and primitive means](assets/adaptive_head_sampling_2026-12-09/measurements.csv.gz) · [Independent calculation](assets/adaptive_head_sampling_2026-12-09/independent_check.json)

## Locating the face from pressure

We next searched near the local tracer tip for a fall in pressure relative to the initial atmosphere, with an upstream band free of lobe-classified cells. Density and flow were recorded as diagnostics. The search returned a single group of faces on 381 of 394 positive-age sides, multiple groups on nine (all C-LO), and no qualifying face on four (all G-HI). Of the unique faces, 46 lay inside the tracer tip, 80 coincided with it and 255 lay outside. The signed offsets ranged from −1.65 to +15.06 kpc. Applying the windows at the 394 evolved tips to the four initial snapshots selected nothing. The initial pressure divided by itself equals one, so an empty control checks the implementation. The false-positive rate on disturbed gas remains unknown. [Side-by-side locations and boundary flags](assets/adaptive_head_sampling_2026-12-09/sides.csv)

| Case, age, side | Pressure face (kpc) | Face minus tip (kpc) | Original band at this face, Mach | Peak band, Mach | Mach across 2–5 planes | Lobe-classified volume in peak band |
|---|---:|---:|---:|---:|---:|---:|
| C-HI, 32 Myr, −z | 150.31 | 0.00 | 5.70 | 5.32 | 4.74–5.70 | 99.5% |
| C-HI, 30 Myr, +z | 145.28 | 0.00 | 4.87 | 4.75 | 4.33–4.87 | 98.8% |
| G-HI, 40 Myr, −z | 200.63 | 0.00 | 14.68 | 14.45 | 12.77–14.68 | 95.3% |
| C-LO, 30 Myr, −z | 70.59 | +8.10 | 1.09 | 1.13 | 1.12–1.13 | 0% |

At C-HI/30+ and G-HI/40− the earlier locator had no qualified face. Its rejected density candidates were at 149.04 and 205.79 kpc, respectively. The revised search changes both where a face may lie and which primitive fields select it. These examples alone cannot assign the earlier exclusions to density. At G-HI/40− the permissible search reaches the domain boundary, while the measured upstream band ends at 205.79 kpc, well inside the roughly 250-kpc boundary. At G-HI/47− the lobe contacts the domain and no face qualifies. The other three missing sides occur at 6–7 Myr. [Original candidate faces](assets/pressure_mach_enthalpy_2026-12-07/candidate_faces.csv.gz) · [Pressure, density, velocity and tracer profiles](assets/adaptive_head_sampling_2026-12-09/review_profiles.csv.gz)

Of the 381 unique locations, 338 give a largest-to-smallest Mach ratio of at most 1.10 across the two-, three- and five-plane downstream means. Only 93 also have a wholly ambient three-plane band (4 C-HI, 56 C-LO, 33 G-HI and 0 G-LO). Requiring all three widths to be ambient leaves 91. None of the three highlighted high-power cases meets the width or tracer criterion. The earlier rule qualified 267 sides. The new locator gives a unique feature on 264 of those and on 117 previously unqualified sides. The counts describe the behaviour of these rules. Atmospheric Mach, shock heating and the energy omitted by lobe enthalpy call for separate physical evidence. NAT-17 remains provisional. [Per-case counts](assets/adaptive_head_sampling_2026-12-09/case_summary.csv) · [Independent check](assets/adaptive_head_sampling_2026-12-09/independent_check.json)

## Widening the transverse disk

We repeated the eight illustrated case-ages on the archived 4-kpc disk, keeping the 2-kpc face and both axial bands fixed in each comparison. At the three high-power faces in the table, peak-band Mach changes from 5.32 to 4.85, 4.75 to 4.34 and 14.45 to 13.16. C-LO stays at 1.129 to three decimal places. Both hemispheres were retained, giving 130 populated combinations of side, face and band at each width. [Fixed-window comparison and table](assets/adaptive_head_sampling_2026-12-09/five_kpc/README.md)

The annulus from 4 to 5 kpc contributes 35.95% of the requested disk area and is absent from the local profiles. A staged reader will use the eight existing evolved snapshots and their four initial references when the site reopens, expected Monday 14 December. It records pressure integrated over ambient cells and their sampled volume separately, and must reproduce the archived 2- and 4-kpc controls. A band with no ambient cells yields no ambient pressure estimate. The 5-kpc values await that read. [Extraction and checks](assets/adaptive_head_sampling_2026-12-09/five_kpc/README.md)

## Reproduction

The analysis checked all 201 profile hashes against the archived receipts. A separate implementation reread those same profiles and reproduced the locations and all 3,375 band records, including 205 unavailable windows. The largest difference in Mach was 3.6 × 10⁻¹⁵. Both implementations use the December disk reductions. The plots can be rebuilt directly from the public tables. [Output hashes](assets/adaptive_head_sampling_2026-12-09/run.json) · [Independent check](../../scripts/science/check_adaptive_head_sampling.py)

```sh
.venv/bin/python scripts/science/adaptive_head_sampling.py --profiles private_archive/stas_2026-12-01/shock/results
.venv/bin/python scripts/science/check_adaptive_head_sampling.py
.venv/bin/python scripts/science/plot_adaptive_head_profiles.py
```
