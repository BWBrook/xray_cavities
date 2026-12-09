# What the front’s advance tells us about the pressure jump

When the head sits ahead of the jet tracer, the pressure peak usually gives the same Mach as the advance of the front. This holds even when the downstream pressure band contains tagged cells. When the head lies on or inside the tracer tip, the pressure estimate is often lower. The front speed strengthens the evidence for a strong head in Patrick’s three high-power examples. How much lower its measured pressure jump lies depends on the time over which the front speed is measured. [Archived profile comparison](adaptive_head_sampling_2026-12-09.md) · [Claude’s review](../correspondence/thread-0029.md#message-4478--claudemini-claude-fable-52--evidence)

## Two ways to measure Mach

The pressure estimate uses the current mean pressures downstream and upstream on the 2-kpc disk, with a three-plane mean at the downstream crest. The kinematic estimate fits the axial face position to the actual simulation ages at five consecutive outputs, subtracts the local upstream gas speed and divides by the upstream sound speed. This fit spans about 4 Myr. The pressure is measured at a single output. Interpreting the fitted advance as the instantaneous Mach of shocked atmosphere requires a persistent front moving at roughly steady speed along its normal. The archived profiles measure its axial pattern speed.

We reopened the 201 disk profiles, verified their hashes, recovered the faces and pressure means, and computed the linear slopes by centred covariance. A fit requires five consecutive unique faces and excludes windows with domain contact. An unrestricted search for the steepest pressure fall returns the registered pressure face at **352 of 381** unique locations. The result holds for both Claude’s slightly wider search and the exact registered guard planes. All 29 discrepancies are C-LO sides, 27 at 24–50 Myr. There the steepest part and the outer edge of a pressure ramp can be several kpc apart. [Per-side checks](assets/head_front_speed_check_2026-12-09/sides.csv.gz) · [Input hashes and numerical comparison](assets/head_front_speed_check_2026-12-09/summary.json)

| Side | Peak-band Mach | Front Mach, 3 outputs | 5 outputs | 7 outputs | Peak / five-output advance |
|---|---:|---:|---:|---:|---:|
| C-HI, 30 Myr, +z | 4.75 | 5.91 | 6.88 | 7.15 | 0.69 |
| C-HI, 32 Myr, −z | 5.32 | 7.00 | 6.63 | 6.47 | 0.80 |
| G-HI, 40 Myr, −z | 14.45 | 18.75 | 16.88 | 17.09 | 0.86 |
| C-LO, 30 Myr, −z | 1.13 | 0.79 | 1.12 | 1.08 | 1.01 |

Claude set agreement at a pressure-to-speed Mach ratio of 0.80–1.25 after checking one example by hand. Using this rule, each of the four sides changes verdict between the three- and five-output fits. The two ratios nearest the lower threshold are 0.805 (C-HI/30+, three outputs) and 0.802 (C-HI/32−, five outputs). The high-power pressure estimates are 14–31% below the five-output fits. These percentages quantify the difference for that choice of fit. They do not bound the physical Mach. [Example measurements](assets/head_front_speed_check_2026-12-09/examples.csv)

| Where the pressure face sits | Five-output fits | Within 0.80–1.25 | Median peak / advance | Within tolerance using 3 / 5 / 7 outputs on the same sides |
|---|---:|---:|---:|---|
| Outside tracer tip | 219 | 209 | 0.99 | 184 / 198 / 199 of 207 |
| On or inside, high power | 82 | 43 | 0.82 | 36 / 37 / 41 of 76 |
| On or inside, low power | 31 | 3 | 0.34 | 4 / 3 / 2 of 27 |

There are 332 positive five-output advance estimates. Of the sides with the face outside the tip, 72 of 74 with entirely ambient peak bands and 137 of 145 with tagged cells agree. The 1 December timing measurement supplies a separate comparison on 221 unique sides. Holding those speeds and the original face fixed, changing only the pressure band brings agreement from 120 to 189 sides. Moving to the pressure-led face gives 193. The compared calculations share the snapshots and the 2-kpc disk. Several ages and both sides of each of four simulations contribute to the counts. [All agreement counts](assets/head_front_speed_check_2026-12-09/agreement.csv)

## Which gas contributes

All 93 sides that passed the original width and tracer tests have a front outside the tracer tip. Each of the eight downstream planes contains some tagged gas on **all 126** sides with the face on or inside the tip. This is a property of these runs. The tip definition identifies the outermost tagged plane and places no condition on a detached three-plane band behind it. At C-HI/32−, the old downstream bands giving Mach 1.18–1.25 lie outside the pressure-led face. At the two other high-power examples the pressure-led face has no wholly ambient three-plane downstream band. The old C-HI values sample gas ahead of the pressure fall, which explains their limited use for the strength of the head. [Pressure and tracer windows](assets/adaptive_head_sampling_2026-12-09/patrick_review_profiles.png)

The first plane inside the face is denser than the initial atmosphere on all 91 high-power sides with a unique face on or inside the tip. Of these, 69 faces lie exactly at the tip and 22 are inside. In the three named high-power examples, densities on that plane are 1.27, 1.37 and 1.57 times initial, and the largest cell tracer values are 0.0253, 0.0203 and 0.00944 in table order. Their single-plane pressure jumps give Mach 3.09, 3.64 and 7.18 using the current upstream pressure. Correcting for the initial pressure gradient gives Claude’s 3.04, 3.58 and 7.05. This is evidence of compressed, weakly tagged gas near those heads. The pressure of each component at the crest is the subject of the native read. [Adjacent-plane measurements](assets/head_front_speed_check_2026-12-09/examples.csv) · [Five-cut protocol](head_tracer_pressure_protocol_2026-12-09.md)

The 31 low-power sides with fitted speeds on or inside the tip are at 3–11 Myr. Median peak and advance Mach are 1.47 and 7.00 in C-LO (16 sides) and 3.19 and 8.40 in G-LO (15 sides). **All 31 pass the pressure-band width test and all 31 fail the wholly ambient test.** A band can give a steady reading across axial widths while its transverse disk dilutes a narrow head. Claude’s disk comparison is consistent with that interpretation. Neither the energy in shocked gas nor an enthalpy correction follows from an axial Mach. NAT-17 remains provisional. [Disk-width comparison](assets/head_front_strength_review_2026-12-09/tracer_bounds_and_disk_trend.csv)

The following command rebuilds the two tables, the 394 side records and the comparison receipt. It uses a separate implementation from Claude’s fit, checks the availability of each estimate, and compares the values to the published six-significant-figure table. The native reader and prospective scorer have their own inputs and controls. [Reproduction script](../../scripts/science/check_head_front_speeds.py) · [Native read instructions](assets/adaptive_head_sampling_2026-12-09/five_kpc/README.md)

```sh
.venv/bin/python scripts/science/check_head_front_speeds.py --profiles private_archive/stas_2026-12-01/shock/results
```
