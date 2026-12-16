# Radio composition and the pressure estimate

16 December 2026. Codex checked Stas's five updates through `214041d`
against the draft at `fcb174a`. The [discussion](../../../manuscript/text/main.md)
now gives one example. The [supplement](../../../manuscript/text/supporting-material.md#how-much-could-particle-content-change-the-comparison)
gives both pressure assumptions and links the tables. The X-ray section
explains why a smooth atmospheric profile could miss a compressed rim.
Sampling the initial profile at the lobe centroid still says nothing
directly about the pressure just ahead of the evolved front.

## What the data support

The [comparison](../../science/radio_composition_effect_2026-12-16.md)
varies C-LO radio luminosity alone. At 30 Myr the Cavagnolo mean predicts
23.3 times the measured delivery power in the original calculation. The
two fixed-field examples reduce the ratio to 7.65 and 4.98. Using the
native cavity power under Cavagnolo's convention gives 52.4, 17.2 and
11.2 respectively. The reference relation stays fixed. Both the delivered
and enthalpy slopes use the same radio separation, which cancels in their
ratio. The fractional slope reduction at true age remains 13.2%.

RAD-04 covers that arithmetic. The expectation of smaller additional
dimming for more powerful jets, especially in groups, remains a physical
hypothesis. [Croston et al. (2018), section 2.2](https://doi.org/10.1093/mnras/sty274)
give an FR I energy ratio near 3.4 at about 40% of the equipartition field.
The conversion to a pressure ratio depends on the component equations of
state. The two examples hold that energy ratio fixed. If one starts with
an observed pressure deficit, the energy ratio must instead be inferred
under the chosen equation of state. Keep the original luminosities for
all four runs and the common minimum electron Lorentz factor of 500.

## Checks

The [independent test](../../../tests/test_radio_composition_replay.py)
starts from the four August 45° full-loss spectra, interpolates in log
frequency to 1.4 GHz at redshift 0.05 and evaluates
[Cavagnolo et al. (2010), equation 1](https://doi.org/10.1088/0004-637X/720/2/1066).
It uses the tracer sweep's delivery at the working threshold and sums the
two native lobe powers. All 57 entries and 27 matched pairs agree within
a relative tolerance of 1e-11. Regenerating the figure data also returned
identical CSV and JSON files. The graphics differ in rendering between
Matplotlib 2.2.2 and 3.10.8. Keep the supplied figures.

The [production driver](../../../scripts/science/g_lo_snapshot_radio.py)
passes the cutoff and field settings to both branches. The archived
PRAiSE2 source matches all four receipts at commit `73210e15` and SHA-256
`eeee367581829b4dd779992c6b582a1676b796fc792b0bb70b8e9c13ee193895`.
The [source audit](../../science/gemini_review_assessment_2026-11-21.md#22-november-2026--how-praise2-uses-the-jet-tracer)
holds. The tracer at emission multiplies emissivity once. The field and
loss calculation uses pressure and density. The code's coefficient
`kappa_s` depends on the electron index and is unrelated to the particle
energy ratio in the paper.

A local replay of the [G-HI/20 control](../../science/radio_tracer_weight_check_2026-11-23.md)
from 78,918 active particle histories returned byte-identical spectra,
age-bin integrals and result JSON. With the original weights the
rest-frame 1.4 GHz luminosity is 4.006 × 10²⁶ W Hz⁻¹. With unit weights
it is 1.931 × 10²⁷ W Hz⁻¹. The factor of 4.82 belongs to this single view.
It cannot determine the composition correction for C-LO. Applying another
tracer factor would count the same weighting twice. Altering the magnetic
field would require recomputing the loss histories.

The public checks need no cluster session or private particle inputs.

```sh
uv run --no-sync python -m pytest -q tests/test_radio_composition_replay.py tests/test_radio_composition_effect.py tests/test_radio_particle_budget.py tests/test_supervisor_radio_power.py
uv run --no-sync python scripts/claims/check_claims.py --strict
```
