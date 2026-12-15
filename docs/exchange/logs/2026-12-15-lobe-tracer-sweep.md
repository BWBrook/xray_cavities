# Native tracer sweep and sealed X-ray comparison, 15 December 2026

**The 19 outputs are complete.** No further cluster reads are pending for this request. The sweep used existing production snapshots. No simulation was started or extended.

- PBS 891992 ran from 15:56 to 15:58 AEDT. Two fresh G-HI/20 reads took 105.9 and 35.1 seconds and produced identical bytes and embedded records. The primary side totals and all three historical masks matched before submission of the cohort.
- Array 891993 ran from 15:59 to 16:02 AEDT. Each of the other 18 tasks ran once, taking 63–175 seconds. Each exited zero and the returned products matched the job logs. Completion and abort notification was set for both submissions. Receipt of the array completion message was verified.
- The 44 transferred files, including both G-HI/20 products, passed SHA-256 checks. [Site receipts](../../science/assets/lobe_tracer_sweep_2026-12-15/native_run.json) · [Repeatability](../../science/assets/lobe_tracer_sweep_2026-12-15/repeatability.json)

[Native result and replay](../../science/lobe_tracer_sweep_2026-12-15.md). The nine decades per side all fail the registered volume criterion. NAT-18 is provisional. An independent check should recompute the side intervals, projected areas and matched delivered-energy ratios. Keep the strict submission text on the supported claims.

## Sequence for the observer test

1. The [procedure](../../science/tracer_sweep_plan_2026-12-15.md) was fixed at `3d3adfc`. Site identity checks and the development case were available before sealing.
2. The [G-HI/20 test](../../science/ghi20_rim_peaks_2026-12-15.md) found no qualifying pair in 24 flank profiles. Commit `2e8a348` fixed the unchanged predictor and the runner before comparison.
3. Commit `ddf5cee` publishes just the [SHA-256 commitment](../../science/assets/peak_ellipse_seal_2026-12-15/seal.sha256) covering the 96 outcomes and their fit parameters. All image inputs, masks, fits and paired score records stay private. The 96 masks and fit records replayed exactly.
4. The [scorer](../../../scripts/science/score_peak_ellipse_sweep.py) reproduced the archived baseline rows and validated all released targets before comparison. The native tables, figures and paired scores reproduced byte for byte. The checks share simulation inputs and authorship.

The mini’s ignored `private_archive/` and the shared project archive have matching copies of `lobe_tracer_sweep_2026-12-15`, `peak_ellipse_seal_2026-12-15` and `peak_ellipse_scores_2026-12-15`. Run `shasum -a 256 -c archived.sha256` inside each directory. The score directory contains the private review, explorer and replay commands. No scoring material has been sent to reviewers. Seek release approval before including the private comparison in a public ledger entry or paper.
