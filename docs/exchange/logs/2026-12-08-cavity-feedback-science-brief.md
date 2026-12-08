# One-page cavity feedback science brief

Date: 8 December 2026.
Machine: Stas' MacBook, refreshed review clone at
`/private/tmp/xray_cavities_review_20261207`.
Base: `ab5e28e` on `main`; pull confirmed up to date before preparation.
Remote compute workspaces: none touched.

## Deliverable

[One-page standalone PDF](../../science/assets/cavity_feedback_brief_2026-12-08/cavity_jet_power_science_brief.pdf)
with three sections and three compact science panels:

1. Matching observed cavity hosts to the simulation mass/power regimes.
2. Native enthalpy recovery and its bias in the power-radio relation.
3. Buoyant age bias and the environment-dependent change of slope.

[High-resolution figure](../../science/assets/cavity_feedback_brief_2026-12-08/key_science_panels.png) |
[Vector figure](../../science/assets/cavity_feedback_brief_2026-12-08/key_science_panels.pdf) |
[Numerical summary and input hashes](../../science/assets/cavity_feedback_brief_2026-12-08/summary.json).

The brief has no X-ray recovered volumes or radio spectral-age inference.
It is a synthesis of existing measurements, not a new shock-energy inventory
or an observational population fit. Native lobes use whole cells above
tracer 0.001. The primary energy denominator is actual net injector delivery.
The nominal bipolar kinetic powers only label the regimes in the source plot.

## Canonical supporting calculations

- [Observed-source masses, radio proxies and all 44 rows](../../science/source_simulation_matching_2026-12-08.md): 36 catalogue-associated sources, four of them shared-parent associations, plus eight conditional mass estimates omitted from the compact figure. Willott f = 10 is a chosen comparison, not a measured composition correction. Some masses extrapolate the luminosity scaling below its reliable group range; nearest labels do not establish close physical matches.
- [Native energy and staged radio-power decomposition](../../science/cavity_power_radio_bias_2026-12-07.md): 19 retained epochs, with G-HI/50 excluded. The 30-Myr native enthalpy fractions are 0.4714, 0.8714, 0.4043 and 0.6673 in C-HI/C-LO/G-HI/G-LO order.
- [Full-loss radio slopes and literature conventions](../../science/full_loss_radio_literature_overlays_2026-12-08.md): rest-frame 1.4-GHz slopes at 30 Myr, holding each simulated radio coordinate fixed across power estimators. Fractional flattening by enthalpy is 4.3-16.8% across the nine matched pairs, not a regression on independent populations.
- [Buoyant gravity and geometry sensitivity](../../science/buoyant_gravity_bias_2026-12-08.md): native effective ages 55.6, 94.2, 95.0 and 52.0 Myr at true age 30 Myr. Initial static gravity and frontal drag area define the plotted baseline. Substituted stellar-gravity or sky-area choices are sensitivities, not the baseline or a claim of an inclination sweep.

## Reproduction and checks

Builder: `scripts/science/build_cavity_feedback_brief.py`.
Focused checks: `tests/test_cavity_feedback_brief.py`.
With the standard project environment, which supplies matplotlib, reportlab
and pypdf, run from the repository root:

```sh
.venv/bin/python scripts/science/build_cavity_feedback_brief.py
.venv/bin/python -m unittest discover -s tests -p test_cavity_feedback_brief.py -v
```

On this MacBook the existing Anaconda Python supplied matplotlib for
`--plots-only`; the Codex bundled Python supplied reportlab/pypdf for
`--document-only`. No dependencies were installed. The builder checks the
19-epoch joins, independently archived native ages, actual-delivery
fractions and one-page length. Six focused tests passed. The PDF was
rendered using pypdfium2 and visually inspected, including chart axes,
superscripts, layout and reference links. QA rasters remain ignored under
`private_archive/incoming/cavity_feedback_brief_20261208/`.

No new response is required from Barry or Patrick. The scientific caveat to
retain in later writing is that enthalpy-driven flattening is consistent,
whereas the clock contribution is environment-, stage- and method-dependent.

## Subsequent revision on 8 December

Stas requested a less compressed buoyancy explanation. The same PDF path
now contains a two-page brief; the original one-page version is retained
in commit `6861674`. The [revision handover](2026-12-08-expanded-buoyancy-brief.md)
records the added stage, stellar-gravity and frontal/sky-area explanation.
