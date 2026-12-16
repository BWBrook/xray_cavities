# Which gas shares the pressure peak at the jet head?

At all three high-power heads, gas with up to 10% jet tracer had **86–96% of the mean pressure** on the plane of peak pressure. All three pass the [9 December test](head_tracer_pressure_protocol_2026-12-09.md) individually. This puts elevated pressure in weakly tagged gas as well as in gas richer in jet material. The pressure of the surrounding atmosphere at the shock remains uncertain.

**Independent review, 16 December.** The [three decisions](assets/tracer_sweep_review_2026-12-15/head_pressure_verdicts.csv) reproduce from the returned profiles. At the selected planes, gas with at most 10% tracer has 1.26, 1.18 and 2.10 times the initial density in the order below. This is an on-axis measurement. For C-HI at 32 Myr the pressure ratio falls from 0.862 on the 2-kpc disk to 0.74991 and 0.71453 at 4 and 5 kpc. The registered verdict applies to 2 kpc only. NAT-17 remains provisional pending physical review.

## Where the pressure peaks

We kept the registered faces and the 2-kpc disk. Within the first eight planes behind each face, the highest-pressure plane met both selection criteria in every example. Cells with tracer ≤0.1 occupied at least 10% of the disk and the rest of the disk contained more strongly tagged cells. The peak lay 3.06–4.20 kpc behind the face.

| Case, age, side | Face (kpc) | Peak (kpc) | Area at ≤0.1 | Pressure at ≤0.1 / all | Pressure at ≤0.1 / >0.1 | Density at ≤0.1 / >0.1 |
|---|---:|---:|---:|---:|---:|---:|
| C-HI, 30 Myr, +z | 145.28 | 142.22 | 30.2% | 0.955 | 0.937 | 4.43 |
| C-HI, 32 Myr, −z | 150.31 | 147.15 | 15.7% | 0.862 | 0.840 | 3.84 |
| G-HI, 40 Myr, −z | 200.63 | 196.42 | 58.1% | 0.901 | 0.793 | 2.47 |

The registered test compares the weakly tagged cells with the whole plane, including those cells. Its acceptance interval was 0.75–1.25. Comparing the two disjoint groups shows the weakly tagged gas was denser and its mean pressure was 6–21% lower. The distinction matters most for G-HI, where it filled more than half the disk. [All eight planes, five cuts and three decisions](assets/head_tracer_pressure_2026-12-15/weak_tag_pressure_verdicts.json)

At the paper's ambient cut of tracer ≤0.001, **neither cluster peak plane contains a qualifying cell**. The corresponding pressure is undefined. In G-HI such cells occupy only 3.14% of the plane, with 87.2% of its mean pressure. The 0.1 test therefore cannot establish a jump in purely ambient gas.

## Widening the disk

The pressure-jump Mach estimates below use the original three-plane downstream and two-plane upstream bands. Both bands stay at the same axial positions as the disk widens. The last column gives the fraction of downstream volume at tracer ≤0.001 on the **2-kpc disk**. A band can include such gas even when its central plane contains none.

| Case, age, side | 2 kpc | 4 kpc | 5 kpc | Ambient volume in 2-kpc band |
|---|---:|---:|---:|---:|
| C-HI, 30 Myr, +z | 4.754 | 4.336 | 3.920 | 1.18% |
| C-HI, 32 Myr, −z | 5.321 | 4.854 | 4.482 | 0.46% |
| G-HI, 40 Myr, −z | 14.453 | 13.164 | 12.504 | 4.71% |
| C-LO, 30 Myr, −z | 1.129 | 1.129 | 1.129 | 100% |

Widening the disk from 2 to 5 kpc lowers the three high-power estimates by 13.5–17.5%. The weak cluster example changes by less than 0.001 in Mach. The pressure contrast also varies across the head. At the C-HI/32 peak, the pressure of gas at tracer ≤0.1 relative to the whole plane falls from 0.862 to 0.715 as the radius increases to 5 kpc. The primary test applies only to 2 kpc. These selected heads do not establish the shock-normal Mach number or the energy deposited across the bow. NAT-17 remains provisional. [Fixed windows, both sides of eight case-ages](assets/head_tracer_pressure_2026-12-15/fixed_windows.csv.gz)

## Verification and replay

PBS array 891830 read 12 existing snapshots on 15 December. Each of the four tasks finished on its first attempt with exit status zero. The reader checked the registered file identities, grids and times. All 168 control comparisons with the 1 December profiles matched exactly. Of 140 fixed windows, 130 have complete geometry at each radius. The ten missing windows remain missing at each radius. A separate calculation on the returned profiles used plane centres and native widths to check all 390 populated rows and reproduced the three choices and verdicts. It shares the original field extraction. [Task and profile digests](assets/head_tracer_pressure_2026-12-15/native_run.json) · [Reader, stage and control tables](assets/adaptive_head_sampling_2026-12-09/five_kpc/README.md)

The private project archive holds the 12 NPZ and JSON pairs under `head_tracer_pressure_2026-12-15/results/`. From the repository root, with the archive restored, run

```sh
profiles=private_archive/head_tracer_pressure_2026-12-15/results
assets=docs/science/assets
saved=$assets/head_tracer_pressure_2026-12-15
work=$(mktemp -d)
uv run --no-sync python scripts/science/five_kpc_head_profiles.py compare \
  --profiles "$profiles" --receipts "$assets/axial_head_tracks_2026-12-01/profile_receipts.csv" \
  --windows "$assets/adaptive_head_sampling_2026-12-09/measurements.csv.gz" \
  --window-sha256 efe2b5a5b0e47d3490476fb015850a871c99b242e71f946dace38933161011a7 \
  --output "$work/fixed_windows.csv"
gzip -dc "$saved/fixed_windows.csv.gz" | cmp - "$work/fixed_windows.csv"
uv run --no-sync python scripts/science/score_head_tracer_pressure.py \
  --profiles "$profiles" --output "$work/verdicts.json"
cmp "$saved/weak_tag_pressure_verdicts.json" "$work/verdicts.json"
```
