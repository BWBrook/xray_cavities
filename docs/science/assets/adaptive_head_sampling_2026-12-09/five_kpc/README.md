# Transverse disk width at fixed head faces and axial bands

Patrick requested a 5-kpc extraction independently of the axial band change. The December 1 archive contains the central four cells and 1-, 2- and 4-kpc disk averages for 201 snapshots. On all four registered meshes the 4-kpc disk contains 19,232 cell centres and covers 50.3071 kpc². The 5-kpc disk contains 28,228 centres and covers 78.5456 kpc². Its outer annulus supplies 35.95% of the area. Its pressure, density, tracer and axial velocity require the existing native snapshots.

## Archived 2- and 4-kpc disks

We fixed the face and both physical bands from the 2-kpc measurement at each of the eight case-ages illustrated on 7 December. Both hemispheres enter. The frozen table supplies 140 combinations of side, face and band. Of those, 130 have complete geometry; ten have no downstream window under the recorded rule. [Frozen measurements](../measurements.csv.gz) · [Fixed-window 2- and 4-kpc table](archived_disk_controls.csv)

| Case, time and side | Fixed pressure-led face (kpc) | Peak-band pressure Mach, 2 kpc | Same band, 4 kpc |
|---|---:|---:|---:|
| C-HI, 30 Myr, +z | 145.28 | 4.754 | 4.336 |
| C-HI, 32 Myr, −z | 150.31 | 5.321 | 4.854 |
| G-HI, 40 Myr, −z | 200.63 | 14.453 | 13.164 |
| C-LO, 30 Myr, −z | 70.59 | 1.129 | 1.129 |

These values use the pressure of all gas in three downstream planes and two upstream planes, including any jet-tagged gas. The wider aperture weakens the ratio in the three high-power examples. The low-power cluster example changes by less than 0.001 in Mach. A separate calculation that selected cell centres directly on the archived profiles reproduced 2,340 entries for the 260 populated rows to a largest relative difference of 6.7 × 10⁻¹⁶.

To reproduce from the repository root, set `profiles` to the returned December 1 directory of profile NPZs. The script checks their contents against the published receipts.

```sh
assets=docs/science/assets/adaptive_head_sampling_2026-12-09
receipts=docs/science/assets/axial_head_tracks_2026-12-01/profile_receipts.csv
windows_sha=efe2b5a5b0e47d3490476fb015850a871c99b242e71f946dace38933161011a7
python scripts/science/five_kpc_head_profiles.py compare --archived-controls \
  --profiles "$profiles" --receipts "$receipts" --windows "$assets/measurements.csv.gz" \
  --window-sha256 "$windows_sha" --output "$assets/five_kpc/archived_disk_controls.csv"
```

## Native 5-kpc extraction

The reader is staged for the first available production-data session following maintenance. It needs 12 existing native snapshots. The positive-age set is C-HI/30,32, C-LO/30,36, G-HI/9,30,40 and G-LO/30. Each case supplies its own initial reference. The array has four single-core slots, each with 4 GB and a 90-minute limit.

For each axial plane the reader records area-weighted pressure, density and outward axial velocity, the maximum tracer and the lobe area fraction. It also saves the area and the integrated pressure of cells with jet tracer ≤0.001; those two sums give the ambient-only pressure in a band when weighted by the native axial cell widths. Bands without ambient cells receive an empty ambient pressure. The old and new measurements share the simulations, grids and native reader dependencies. The new disk reducer is checked against all archived 2- and 4-kpc profiles for the 12 reads, and tests independently sum individual Cartesian cell volumes on a stretched fixture. [Extractor and comparison](../../../../../scripts/science/five_kpc_head_profiles.py) · [PBS array](../../../../../scripts/kunanyi/five_kpc_head_profiles.pbs) · [Tests](../../../../../tests/test_five_kpc_head_profiles.py)

Build the transfer directory from the repository root. The public stage manifest fixes all four files; its SHA-256 is `f9b5b912be2b0f33c4a5689457ffe5d72c18b04c9f030cc66c7fb16c8827a6fc`.

```sh
stage=build/science/five_kpc_stage
mkdir -p "$stage"
cp scripts/science/five_kpc_head_profiles.py scripts/science/measure_ambient_tracer_sensitivity.py \
  scripts/kunanyi/five_kpc_head_profiles.pbs "$receipts" "$assets/five_kpc/stage.sha256" "$stage/"
(cd "$stage" && shasum -a 256 -c stage.sha256)
```

After the site reopens, transfer this directory and change into it there. Set `CLOCK_REFERENCE_STAGE` to the registered November 26 transport stage and `HEAD_LEGACY_PROFILES` to the December 1 NPZ directory. The PBS wrapper verifies the reference stage digest before reading. The reference stage holds the existing completion/abort alert destination.

```sh
export CLOCK_REFERENCE_STAGE HEAD_LEGACY_PROFILES
export FIVE_STAGE_SHA=f9b5b912be2b0f33c4a5689457ffe5d72c18b04c9f030cc66c7fb16c8827a6fc
qsub -M "$(cat "$CLOCK_REFERENCE_STAGE/alerts.txt")" \
  -v CLOCK_REFERENCE_STAGE,HEAD_LEGACY_PROFILES,FIVE_STAGE_SHA five_kpc_head_profiles.pbs
```

Return `results/` to the project archive and set `returned` to its local path. The comparison requires all twelve bound profiles and receipts, checks the frozen 2-kpc band means, and reports all three widths at the same face and bands. The all-gas and ambient-only pressure jumps occupy separate columns. A pressure jump alone cannot identify a three-dimensional bow shock.

```sh
python scripts/science/five_kpc_head_profiles.py compare --profiles "$returned" \
  --receipts "$receipts" --windows "$assets/measurements.csv.gz" \
  --window-sha256 "$windows_sha" --output "$returned/fixed_windows.csv"
```
