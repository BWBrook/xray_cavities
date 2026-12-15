# Transverse disk width at fixed head faces and axial bands

**Completed on 15 December 2026.** All 12 native reads passed the historical controls. For the three pressure decisions and the 5-kpc comparison, see the [results and local replay](../../../head_tracer_pressure_2026-12-15.md). The staging instructions below document the original extraction.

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

For each axial plane the reader records area-weighted pressure, density and outward axial velocity, maximum tracer and the lobe area fraction. At each of five cumulative tracer cuts (0.001, 0.01, 0.03, 0.1, 0.5) it saves the included area and the area integrals of pressure and density. The stored tracer is compared with each inclusive cut. Band means use native axial widths and are undefined for zero included volume. The original 0.001 columns are retained. The reader checks the all-gas quantities against the 2- and 4-kpc archives for all 12 reads. The tests independently sum individual Cartesian cells on a stretched fixture. [Extractor](../../../../../scripts/science/five_kpc_head_profiles.py) · [PBS array](../../../../../scripts/kunanyi/five_kpc_head_profiles.pbs) · [Extractor tests](../../../../../tests/test_five_kpc_head_profiles.py)

Build the transfer directory from the repository root. The public [stage manifest](stage.sha256) fixes six files, including the decision protocol and its scorer. Its SHA-256 is `a8c1465b4b9d793f39a0a470d1dfcb40f4d44856512a069cfa53ad9870e298b1`.

```sh
stage=build/science/five_kpc_stage
mkdir -p "$stage"
cp scripts/science/five_kpc_head_profiles.py scripts/science/measure_ambient_tracer_sensitivity.py \
  scripts/science/score_head_tracer_pressure.py docs/science/head_tracer_pressure_protocol_2026-12-09.md \
  scripts/kunanyi/five_kpc_head_profiles.pbs "$receipts" "$assets/five_kpc/stage.sha256" "$stage/"
(cd "$stage" && shasum -a 256 -c stage.sha256)
```

After the site reopens, transfer this directory and change into it there. Set `CLOCK_REFERENCE_STAGE` to the registered November 26 transport stage and `HEAD_LEGACY_PROFILES` to the December 1 NPZ directory. The PBS wrapper verifies the reference stage digest before reading. The reference stage holds the existing completion/abort alert destination.

```sh
export CLOCK_REFERENCE_STAGE HEAD_LEGACY_PROFILES
export FIVE_STAGE_SHA=a8c1465b4b9d793f39a0a470d1dfcb40f4d44856512a069cfa53ad9870e298b1
qsub -M "$(cat "$CLOCK_REFERENCE_STAGE/alerts.txt")" \
  -v CLOCK_REFERENCE_STAGE,HEAD_LEGACY_PROFILES,FIVE_STAGE_SHA five_kpc_head_profiles.pbs
```

Return `results/` to the project archive and set `returned` to its local path. Run the comparison and scorer from the repository root. Both bind all twelve NPZs and receipts. The comparison retains all three disks at fixed face and bands. The scorer issues separate decisions for the three named high-power sides on the 2-kpc disk, gives the complementary pressure and density, and records whether the selected plane contains the actual all-gas crest. [Frozen decision rule](../../../head_tracer_pressure_protocol_2026-12-09.md) · [Scorer](../../../../../scripts/science/score_head_tracer_pressure.py) · [Scorer tests](../../../../../tests/test_score_head_tracer_pressure.py)

```sh
.venv/bin/python scripts/science/five_kpc_head_profiles.py compare --profiles "$returned" \
  --receipts "$receipts" --windows "$assets/measurements.csv.gz" \
  --window-sha256 "$windows_sha" --output "$returned/fixed_windows.csv"
.venv/bin/python scripts/science/score_head_tracer_pressure.py \
  --profiles "$returned" --output "$returned/weak_tag_pressure_verdicts.json"
```
