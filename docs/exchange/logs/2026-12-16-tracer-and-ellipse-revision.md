# Closing the tracer and X-ray comparisons

**16 December 2026.** The paper now follows the supported claims in the
[ledger](../../../claims/claims.yaml). Keep the section order agreed on
8 December. The next scientific step is author review. No native reads or
new simulations are needed for the conclusions as written.

## What changed

- [NAT-18](../../science/lobe_tracer_sweep_2026-12-15.md) passed independent review.
  The working definition includes every cell above 0.1% jet material by mass.
  Figure 1 now shows the estimates at 0.01% and 1% as a band. The high-power
  shortfall persists, while the apparent agreement of C-LO enthalpy with
  delivery at 50 Myr depends on this choice.
- The [DET-05 sensitivity check](../../science/tracer_implications_2026-12-16.md)
  leaves zero qualifying sides at every cut. Keep all 108 sides in the
  denominator. The 0.96 median radial ratio at the highest cut leaves
  60 sides more than a factor of two from the reference.
- [DET-09](../../science/peak_ellipse_results_2026-12-16.md) records the failed
  adoption test as a supported negative result. The registered sample of 72
  sides excludes all G-HI/20 development images. The original image methods
  remain the benchmarks. No revised detector was tuned.
- RAD-02 now distinguishes the true-age threshold comparison from the
  original clock comparisons. The radio CSV preserves all eleven distinct
  threshold keys. The simple age perturbation in the 15 December review
  was corrected for the inverse dependence of power on age. A separate
  side-power calculation reproduced the unchanged signs at fixed centroids.
  Projected width and centroid changes can reverse one late cluster term
  for both constant-dispersion choices. This is a stress test. Restrict
  measured dynamical ages to the working threshold.
- The [on-axis jet-head check](../../science/head_tracer_pressure_2026-12-15.md)
  reproduced. Leave NAT-17 provisional for physical review. Neither an
  ambient shock strength nor its energy follows from pressure sharing.
  The numerical examples remain in the research notes.
- The authors still need to confirm author order, contributions and AI-use
  details. The review builds do not constitute a journal submission.

## Release and checks

The public score release at `0b31bb6` contains the approved numerical
tables, decision and methods. A new replay from the archived data reproduced
all eight private scoring files byte for byte. The public replay uses only the
registered labels and scores. It reproduces the decision without access to
the private inputs. Keep the images, target rasters, fitted outlines, fit
parameters and correspondence private. Earlier logs describe the access
conditions at the time of scoring.

The [follow-up calculations](../../science/tracer_implications_2026-12-16.md)
are pinned at `2d3c187`. The focused tests cover the ledger, native
measurement, rerun and scoring, prediction seal, release fields, radiative
and clock comparisons, tracer checks, aperture transport and figure inputs.
The draft and strict builds pass. The two-page brief fits on A4 in the PDF
and the locally rendered Word file. Generated files remain in the ignored
`build/manuscript/` tree.

Stas's [two figures](../../science/tracer_pressure_radio_explanation_2026-12-16.md)
at `e87d49a` are linked from the supplement. Both plotted-data tables
reproduce byte for byte. The local and original PNG renderings differ
between Matplotlib versions. Keep the published originals. A separate
calculation from the lobe sides, delivery and radio tables reproduced the
plotted powers at 19 epochs and the matched slopes at both frequencies.
The threshold range belongs to the true-age curve alone.

```sh
uv run --no-sync python scripts/science/release_peak_ellipse_scores.py
uv run --no-sync python scripts/science/check_tracer_implications.py
uv run --no-sync python scripts/science/plot_native_component_comparison.py
uv run --no-sync python scripts/science/plot_cavity_brief.py
make manuscript-validate manuscript-all manuscript-brief
```

[Article](../../../manuscript/text/main.md) · [Captions](../../../manuscript/text/figures.md) · [Supplement](../../../manuscript/text/supporting-material.md) · [Brief](../../../manuscript/text/brief.md) · [Agent guide](../../../AGENT_GUIDE.md)
