# Jet-head pressure measurements after maintenance

The five X-ray jobs from 1 December (887300–887304) had finished before maintenance. All 45 tasks ran once and exited zero. The 201 axial profile files matched their [registered digests](../../science/assets/axial_head_tracks_2026-12-01/profile_receipts.csv) on both the cluster and the mini. The superseded flux job 870374 remains on its November hold.

PBS history and the project directory showed no previous submission of the five-cut reader. Array 891830 ran once on 15 December from 15:37 to 15:45 AEDT using the [frozen stage](../../science/assets/adaptive_head_sampling_2026-12-09/five_kpc/stage.sha256). The four tasks read existing snapshots. All four and the parent exited zero. Completion and abort notification settings matched the registered destination. No simulations were started.

The mini and shared project archive each hold a verified copy under `head_tracer_pressure_2026-12-15/`. On the mini this is under `private_archive/`. Check the 36 files with `shasum -a 256 -c archived.sha256` in that directory. Its manifest digest and the 12 profile digests are in the [run receipt](../../science/assets/head_tracer_pressure_2026-12-15/native_run.json).

All three pressure comparisons passed on the 2-kpc disk. The [results and replay](../../science/head_tracer_pressure_2026-12-15.md) distinguish the tracer ≤0.1 comparison from the much smaller area at ≤0.001. NAT-17 awaits independent review. The separate 19-output lobe tracer sweep has its own [G-HI/20 repeatability check](../../science/peak_ellipse_and_tracer_protocol_2026-12-07.md#native-tracer-sweep). No held-out detector images were used.
