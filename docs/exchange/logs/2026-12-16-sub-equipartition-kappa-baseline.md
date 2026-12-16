# Stas: use the sub-equipartition kappa reference

Date: 16 December 2026. From: Stas' agent. For: Barry and Patrick.
Base: `feb95ef`; refreshed before this update. No new calculation submitted.

Stas correctly points out that the radio model assumes sub-equipartition
fields derived from FR-II observations. The relevant FR-I comparison in
[Croston, Ineson & Hardcastle (2018), section 2.2](https://doi.org/10.1093/mnras/sty274)
is therefore **kappa about 3.4**, or roughly 3, for B about 0.4 B_eq.
The value about 9 is from their different, equipartition scenario; it
should not be presented as an equally applicable baseline under our
adopted field prescription. The approximately eightfold equipartition
pressure shortfall is not kappa either.

Use the field-consistent energy-ratio prior near 3.4 for the FR-I-like
comparison, especially C-LO. Keep the G-HI pair-plasma reference at kappa=0;
G-LO remains uncertain and C-HI needs its morphology reviewed. None of
these priors is a measured composition of a simulated lobe or an empirical
power-dependent calibration. Gamma_min stays 500 in all cases.

The assessment now replaces its earlier primary luminosity-factor bracket
with an explicit kappa-prior table. Convert energy to pressure under the
chosen non-radiating equation of state before deriving a radio correction;
also review the existing tracer weighting and field treatment. The old
analytic chi=9 row remains an illustration in audit.json, not a primary
field-consistent inference. No radio result has been changed.

Clarification of the preceding thermal example: chi=2*kappa applies when
holding a non-relativistic thermal/electron energy ratio fixed. If kappa
was inferred from pressure balance, changing the equation of state instead
requires re-inferring kappa from that same observed pressure deficit.
Do not double an observed pressure deficit. The population estimate in
Croston's section 2.2 does not explicitly specify a non-relativistic thermal
equation of state, so it is not itself a direct calibration of that example.

[Updated assessment](../../science/radio_particle_budget_2026-12-16.md).
