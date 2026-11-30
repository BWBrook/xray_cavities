# Background drift outside twice the tracer radius

At 50 Myr the low-power cluster atmosphere outside twice the tracer radius gains **20.21 times** the energy delivered by the jet when the region extends to the box faces. The uniform no-jet run with the same outflow boundary gains **19.78 times** that energy in the matched region. Excluding 50 kpc from each face leaves 65.9% of the inset box and changes the production balance to **−0.039% of delivery**, with **0.218%** in summed absolute changes. This comparison measures the distant atmosphere. The gas nearer the jet, where the published C-LO storage surplus was found, lies outside this test. [Matched energy changes](assets/matched_region_drift_2026-12-01/energy_drift.csv)

## Geometry and timing

| Production case | Tracer radius at 30 Myr (kpc) | Tracer radius at 50 Myr (kpc) | Fraction of the 50-kpc-inset production box retained, 30 / 50 Myr |
|---|---:|---:|---:|
| C-HI | 144.69 | 217.59 | 0.000182% / empty |
| C-LO | 62.29 | 71.55 | 77.5% / 65.9% |
| G-HI | 148.56 | 250.40 (boundary contact) | empty / empty |
| G-LO | 62.81 | 84.33 | 76.9% / 46.2% |

At 50 Myr both high-power exclusions extend beyond the box corners, even with the faces included. At 30 Myr the 50-kpc inset is empty for G-HI. Seven exact native tracer radii were already available. For G-HI/50, the August scan found tracer above 0.001 at both axial extrema, ±248.948 kpc. That alone places twice the radius beyond the 377.492-kpc corner of the physical domain. A new tracer-only read gives an exact on-grid maximum of **250.401 kpc** at (−10.16, −24.94, −248.95) kpc and reproduces all six archived tracer extrema. Twice that radius is **500.801 kpc**. Tracer contact makes the source extent beyond the mesh unknown. G-HI/50 retains its boundary-contaminated designation, and its energy-delivery history ends at 47 Myr. [Radius registration](assets/matched_region_drift_2026-12-01/registration.json) · [Native bounding-box audit](assets/four_case_boundary_spectral_field_review_2026-08-28/boundary_audit.csv) · [Verification](assets/matched_region_drift_2026-12-01/verification.json)

Each case supplies its own radius to both controls in the same atmosphere. The primary membership counts a full native cell when its centre lies strictly outside twice the tracer radius and at least the specified distance inside all six faces. The 40- and 50-kpc cuts therefore remove gas near the faces and can also remove much of the gas ahead of the lobe. For every row the geometry table also counts cells contained wholly in the continuous region and cells intersecting it. Where the primary cut leaves less than 10% of the inset box, both definitions also have field measurements. For C-HI/30 at a 50-kpc cut the stretched-grid counts are 0, 24 and 216 under whole-cell, centre and intersection membership. The matching uniform-grid counts are 8, 72 and 200. The centre sums span 65.44 and 72.00 kpc³ respectively. [Cell counts and volumes](assets/matched_region_drift_2026-12-01/coverage.csv)

The cluster control outputs fall at 29.64550 and 50.00000 Myr and the group outputs at 29.51224 and 50.00000 Myr. The eligible production outputs near 30 Myr span 29.99917–29.99999 Myr. Each comparison uses the stored output time. At the first matched age, the cluster controls had taken 99 solver steps and the group controls 79, while the production runs had taken 29,592–34,387. All use HLLC, RK2 and the selective entropy update. The uniform 400 × 400 × 500 controls have 1-kpc cells, an instrumented no-jet executable and double-precision snapshots. The 960 × 960 × 1,014 stretched simulations have an active injector, a different executable and single-precision snapshots. The control outflow condition agrees with the production run on all six faces. The reflective twin is a second comparison. [Native output and solver-step bindings](assets/matched_region_drift_2026-12-01/native_bindings.csv)

## How the face cuts change the result

Each entry gives the signed total change at **0, 40 and 50 kpc** from the faces, as percentages of that production run’s cumulative measured delivery. Every row uses the tracer radius of the named run on all three meshes. The two high-power 50-Myr rows have zero volume at all cuts. [Signed and cellwise absolute values at every cut](assets/matched_region_drift_2026-12-01/energy_drift.csv)

| Case and age | Stretched production | Uniform outflow | Uniform reflective |
|---|---:|---:|---:|
| C-HI, 30 Myr | +2.42 / +1.93×10⁻⁶ / +2.45×10⁻⁹ | +2.29 / +5.17×10⁻⁷ / +6.40×10⁻¹⁰ | +0.000465 / +5.14×10⁻⁷ / +6.40×10⁻¹⁰ |
| C-LO, 30 Myr | +1,230 / −0.182 / −0.148 | +1,165 / +0.108 / +0.094 | +0.492 / +0.108 / +0.094 |
| C-LO, 50 Myr | +2,021 / −3.81 / −0.039 | +1,978 / −0.924 / +0.075 | +0.472 / −0.014 / +0.082 |
| G-HI, 30 Myr | +0.0335 / +1.99×10⁻⁸ / empty | +0.0309 / −2.34×10⁻⁹ / empty | +0.0000203 / −2.34×10⁻⁹ / empty |
| G-LO, 30 Myr | +21.5 / −0.00615 / −0.00533 | +19.9 / +0.0107 / +0.00932 | +0.0286 / +0.0107 / +0.00932 |
| G-LO, 50 Myr | +34.7 / −0.00199 / −0.00129 | +33.5 / +0.00319 / +0.00224 | +0.0211 / +0.00319 / +0.00224 |

In C-LO at 50 Myr, the stretched run gains 7.16 × 10⁵⁹ erg across the full matched region, including the faces. The signed gain is 3.92% of the matched initial thermal stock, compared with 3.84% for uniform outflow and 0.000915% for uniform reflection. Thermal energy and the centre-zero potential each contribute about half the production gain. The 40-kpc cut leaves a **loss of 3.81% of delivery**, including −2.00 points thermal and −1.81 points gravitational. Summing the absolute cellwise total changes gives 4.04%. With a 50-kpc cut these become −0.039% and 0.218% (−1.38 × 10⁵⁵ erg net and 7.72 × 10⁵⁵ erg absolute). The outflow control gives −0.924% and 1.572% at 40 kpc, then +0.075% and 0.288% at 50 kpc. The reflective control gives −0.014% and 0.483%, then +0.082% and 0.285%. [Measured energy changes](assets/matched_region_drift_2026-12-01/energy_drift.csv)

At 50 Myr in the low-power cluster, the stretched run’s maximum local Mach number falls from 0.0795 at a point 0.85 kpc inside a face, to 0.000641 with a 40-kpc cut and 0.0000531 with a 50-kpc cut. With the faces included, 3.92% of the matched volume exceeds Mach 0.05 in production and 3.58% in the uniform outflow run. At 30 Myr the production maximum is only 0.0489 across the same selection rule even though the model gains **12.30 times** the delivered energy in that massive region. Thus the Mach tolerance and the energy account answer different questions. [Motion and mass](assets/matched_region_drift_2026-12-01/motion_mass.csv)

The low-power group shows the same dependence on the faces. At 50 Myr the signed change across its full matched region is 2.076% of the common initial thermal stock in production, 2.004% in uniform outflow and 0.00126% in uniform reflection. The 40-kpc cut is already sufficient to bring the production absolute change below 0.007% of G-LO delivery. At 50 kpc it falls to 0.00491%, with a net loss of 0.00129%. The maximum Mach number falls from 0.0520 to 0.00000486 by the first inset and stays there at the second. At both low-power ages the 40-to-50-kpc cut reduces the absolute energy summed over the remaining cells. Some volume-weighted drifts and RMS speeds rise slightly as the volume shrinks. [Energy table](assets/matched_region_drift_2026-12-01/energy_drift.csv) · [Motion table](assets/matched_region_drift_2026-12-01/motion_mass.csv)

The 30-Myr high-power rows sample only 9.04% (C-HI) and 6.69% (G-HI) of the entire box even with its faces included. A 40-kpc cut leaves 0.126% and 0.026% of the respective inset boxes. C-HI’s 50-kpc corner holds 2.75 × 10³⁹ g on the stretched mesh and 3.03 × 10³⁹ g on each uniform mesh. The stretched signed total is undefined for wholly contained cells and 0.00142% of the corresponding uniform initial thermal energy when every intersecting cell counts. These high-power measurements at 40 and 50 kpc apply only to the surviving corners. [Coverage](assets/matched_region_drift_2026-12-01/coverage.csv) · [Measured totals](assets/matched_region_drift_2026-12-01/energy_drift.csv)

![Signed and cellwise absolute total energy changes versus face exclusion in all four matched comparisons](assets/matched_region_drift_2026-12-01/total_drift.png)

![Maximum and volume-weighted RMS local Mach number versus face exclusion, with Stas’s Mach 0.05 reference](assets/matched_region_drift_2026-12-01/mach_drift.png)

## Interpreting the tables

At each age the same current region selects initial and evolved cells. The signed sums record a net gain or loss. The cellwise absolute sums capture changes that cancel in the signed sum. For total energy, we add each cell’s thermal, kinetic and fixed-potential change before taking its absolute value. The potential follows the initial tabulated atmosphere with zero at the centre. The local Mach number uses the three-dimensional speed, evolved pressure and evolved density. The motion table gives each maximum’s position and distance to the nearest face, volume-weighted mean and RMS diagnostics, and the fraction of volume above the 0.05 local-Mach reference. These quantities apply to gas *presumed* outside the jet disturbance by the radius rule. [Energy table](assets/matched_region_drift_2026-12-01/energy_drift.csv) · [Motion and mass table](assets/matched_region_drift_2026-12-01/motion_mass.csv)

The energy table provides erg, erg per kpc³, fractions of the matched uniform-outflow region’s **initial thermal energy**, and fractions of the matched **production** injector delivery. Both no-jet controls have zero jet input. Compare the same case, mask and time across the three arms. Comparing HI and LO percentages of delivery alone confounds a hundredfold power difference with grid or atmosphere. A change of energy in these open regions can include transport across their surfaces. Production differs from the no-jet runs in its grid, jet, timestep history and executable, so subtracting a control’s drift would not isolate a production error. [Stas’s comparison request](../exchange/logs/2026-11-30-uniform-stretched-background-drift-request.md)

## Reproduction

All 18 native measurements completed. Of 72 primary arm/cut rows, 51 have measured fields and 21 have zero volume and undefined drift statistics. The registered native-axis geometry and the field reader compute membership separately. A second read of the C-HI/30 corner enumerates every retained cell, computes its initial and final stocks before differencing, and checks 36 sums and all six speed/Mach maxima across the three runs. All 48 absolute component changes for uniform low-power masks at 50 Myr lie within the independently archived whole-inset totals for the corresponding boundary and atmosphere. [Verification](assets/matched_region_drift_2026-12-01/verification.json) · [Native regional receipts and corner check](assets/matched_region_drift_2026-12-01/native_region_receipts.zip) · [Matched comparisons](assets/matched_region_drift_2026-12-01/task_map.csv)

```sh
.venv/bin/python -m pytest -q tests/test_matched_region_drift.py
.venv/bin/python scripts/science/summarise_matched_region_drift.py
```

With the retained native histories and control receipts available, run `.venv/bin/python scripts/science/prepare_matched_region_drift.py` to build a fresh private replay stage. At kunanyi, submit the four-slot dispatcher with `qsub -J 0-3`, the usual mail recipient, and environment variables `DRIFT_STAGE_SHA` (the printed replay-stage hash) and `CLOCK_REFERENCE_STAGE` (the pinned 26 November reference stage). From the stage directory, run:

```sh
qsub -J 0-3 -M "$PBS_EMAIL" -v DRIFT_STAGE_SHA,CLOCK_REFERENCE_STAGE drift_dispatch.pbs
```

The four slots cover task indices 0–17 in steps of four. Slot zero also checks the individual retained corner cells. Job 887302 used this dispatcher. It invokes the original per-task worker as a shell script, preserving its science manifest `278abcecfcc120c7a364ccc4245b9225f0a918c82283cf71f9b3a29b751e5300`. Job 887303 read the G-HI/50 tracer field separately. [Stage preparation](../../scripts/science/prepare_matched_region_drift.py) · [Submitted dispatcher](../../scripts/kunanyi/matched_region_drift_dispatch.pbs) · [Scalar corner check](../../scripts/science/review_matched_region_drift.py) · [Endpoint tracer scan](../../scripts/science/measure_matched_region_drift_radius.py)
