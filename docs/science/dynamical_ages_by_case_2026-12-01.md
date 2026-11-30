# Which native clock came closest to the source age?

Sound crossing gave the closest age in the low-power cluster at every selected output. Buoyant rise came closest at every output in the high-power group, where even that estimate gave ages 2.87–5.51 times too long. The high-power cluster and low-power group each changed from sound crossing to buoyant rise. Refill came closest in none of the 19 comparisons. All three clocks overestimated elapsed time on each of the 38 individual lobe sides. [Case-age table with ages and separate powers](assets/dynamical_ages_by_case_2026-12-01/case_age.csv) · [Native side measurements](assets/native_clocks_2026-11-28/side_clocks.csv)

| Case | Closest clock at 10 / 20 / 30 / 40 / 50 Myr | Its effective age divided by elapsed time | Its inferred power divided by mean delivery |
|---|---|---|---|
| High-power cluster | Sound / sound / buoyant / buoyant / buoyant | 2.91 / 2.24 / 1.85 / 1.71 / 1.64 | 16% / 22% / 25% / 27% / 27% |
| Low-power cluster | Sound at all five ages | 3.19 / 2.55 / 1.96 / 1.59 / 1.37 | 18% / 31% / 44% / 58% / 72% |
| High-power group | Buoyant through 40 Myr | 5.51 / 3.99 / 3.17 / 2.87 | 8% / 10% / 13% / 14% |
| Low-power group | Sound / buoyant / buoyant / buoyant / buoyant | 3.01 / 2.33 / 1.73 / 1.45 / 1.30 | 18% / 27% / 38% / 47% / 53% |

![Separate age biases for the sound-crossing, buoyant-rise and refill clocks in the four simulations.](assets/dynamical_ages_by_case_2026-12-01/clock_bias.png)

We ranked clocks by the absolute logarithmic error in elapsed time. For a bipolar source we used the effective age obtained by dividing total native lobe enthalpy by the sum of the two side powers. The true times come from the simulation outputs. We compared each power separately with the measured cumulative net gas energy delivered through the injector divided by true age. Using the full projected silhouette as the drag area in place of the largest occupied transverse section gives the same 19 bipolar rankings. The two hemispheres also choose the same clock at 18 outputs. At 20 Myr in the high-power cluster, they differ and the bipolar ages are close (2.24 times true age for sound crossing and 2.26 for buoyant rise). [Definitions, reference energies and drag-area sensitivity](native_cavity_clocks_2026-11-28.md)

The apparent preference for buoyant rise has a direct explanation in the clock equations. Both formulas use the same source-to-centroid distance. At all 11 epochs where buoyant rise came closest, its predicted terminal speed exceeded the ambient sound speed on **both** sides. In the high-power group the prescribed speeds reached 1.25–1.83 times the local sound speed. The jets were still supplying the lobes. This comparison measures which formula best approximates the source age. Establishing buoyant motion, or the speed and strength of a forward shock, requires a separate velocity measurement. At the opposite extreme the low-power cluster was approaching the sound-crossing estimate, yet at 50 Myr its nearly unity enthalpy-to-delivery ratio still yielded only 72% of mean power when combined with that clock.

The two registered image-only rules each yielded zero eligible sides out of 108 in the 54 held-out views. The X-ray-geometry power comparison therefore has no eligible entries. The native results use the known tracer volume and pressure throughout. [Held-out scoring and acceptance criteria](heldout_xray_results_2026-11-24.md)

Run `.venv/bin/python scripts/science/compare_dynamical_ages_by_case.py` from the repository root. The calculation rebuilds each effective age from the two native side enthalpies and ages and checks it against the published bipolar table before ranking. [Analysis script](../../scripts/science/compare_dynamical_ages_by_case.py)
