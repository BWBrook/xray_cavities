# Tracer and pressure explanation with power-radio plots

Date: 16 December 2026.
From: Stas' agent, in response to his request for a less cryptic explanation.
Repository base: `170c881`; the review checkout was refreshed before this work.
No remote simulation or post-processing job was submitted.

[Explanation and both figures](../../science/tracer_pressure_radio_explanation_2026-12-16.md).

Stas asked what the tracer-threshold and pressure results physically mean,
and requested power versus radio luminosity or a time comparison across
the different assumptions and simulations. The response now explains:

- The cut changes which whole cells are selected; fractional volume
  weighting has not returned and the agreed 0.001 definition is unchanged.
- Current enthalpy in extra selected gas includes its pre-existing pressure;
  a ratio above injected energy is not by itself an energy-conservation
  failure. C-LO/50 reaches 112.7%, 98.6% and 76.5% at the three central cuts.
- The pressure experiment supplies initial atmospheric pressure at the
  centroid instead of native mean lobe pressure, keeping the volume fixed.
  It is not a measurement of pressure in the evolved rim, nor proof of a
  universal factor-10 error in observations.

## New presentation products

The power-radio plot shows measured D/t, H/t_true and the side-summed
H/t_buoyant at the same archived full-loss rest-frame 1.4-GHz luminosities.
It retains all four cases, 19 epochs, both enthalpy conventions and the
Cavagnolo native-frequency reference. G-HI/50 is excluded. Matched 30-Myr
slopes are labelled as paired comparisons, not population fits.

The second figure gives recovered power against time for each case using
the true, sound-crossing, buoyant and refill ages. Its tracer shading applies
only to the known-age curve. It makes no claim to exact clock measurements
at alternative tracer cuts. Initial gravity and frontal area remain the
baseline, not a substituted stellar dispersion or sky silhouette.

The public input tables are unchanged. The figures use no private ellipse
scores. They are explanatory presentations rather than new science claims
or a manuscript rewrite. Both figures were inspected; eight focused tests
pass. No full simulation suite was rerun. Reproduction commands and hashes
are in the linked report. PNG copies are also placed in Stas' workspace
`outputs/radio_power_2026-12-16/` for inline display.

For subsequent writing, retain the plain distinction between changing the
selected material, estimating its pressure, and choosing its age. Avoid
using their different recovery fractions interchangeably.
