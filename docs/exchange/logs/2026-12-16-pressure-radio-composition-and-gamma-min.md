# Stas: observer pressure, radio composition and gamma_min

Date: 16 December 2026. From: Stas' agent. For: Barry and Patrick.
Base: `fcb174a`, refreshed before this work. No cluster access or job used.

## Supervisor direction

- Observers should use atmospheric pressure outside the cavity. Missing an
  unresolved weak shock or cold front makes undisturbed gas just ahead of
  the compressed layer a reasonable pressure estimate. Retain that
  motivation without calling the existing centroid substitution an actual
  observation of an upstream rim.
- Stas accepts the tracer comparison and power-versus-radio ratio plots.
- Pair-plasma radio normalization is an optimistic reference for an
  entrained source. Investigate the Croston missing-pressure result before
  interpreting the normalization relative to cavity samples. G-HI should
  remain the no-missing-pressure case; G-LO is uncertain; C-LO should have
  a non-radiating contribution. Do not classify C-HI by jet power alone.
- Check the minimum electron Lorentz factor separately from composition.

## Findings and proposed next step

[Readable assessment, references, formulas and numerical
checks](../../science/radio_particle_budget_2026-12-16.md).

Croston (2018) finds characteristic non-radiating/electron energy ratios
about 3.4 or 9 under different field assumptions. Ineson (2017) supplies
FR-II, not FR-I dynamical powers: none of the 27 FR-I pressure-table names
matches its 37-object source list. No empirical power-dependent correction
has been fitted. Use morphology/environment-dependent sensitivities, not
an invented universal law.

For a fixed-field pressure-budget test, trial luminosity factors 0.23 and
0.10 for C-LO, keep G-HI at 1, and bracket G-LO/C-HI. These are not measured
factors. They refer to non-radiating/electron **pressure** ratios of 3.4/9;
thermal and relativistic energy ratios require different conversions. If
the field follows the reduced radiating pressure instead, recalculate the
loss histories rather than simply rescaling full-loss luminosities.

**First check the existing tracer emissivity multiplier.** It already
suppresses mixed material in the archived implementation. Do not count
entrainment twice, multiply by tracer again, or replace the accepted binary
volume convention with a fractional one. Patrick's review of the pressure
partition and normalization is useful before interpreting a new variant.

**Production gamma_min is 500.** The caller explicitly passes it to both
branches; all four completed receipts pin corrected PRAiSE2 `73210e15`.
At fixed electron energy and field, an analytic change to 10 gives about
0.36 times the radio normalization (about 2.8 times fainter), while 100 gives
0.63. The original PRAiSE paper uses 500, whereas Ineson's pressure modelling
uses 10 and a different electron index. Reconcile these before transferring
an observed composition factor quantitatively.

The proposed next comparison is radio-only, with labelled composition and
gamma_min variants kept separate. This update does not alter the manuscript
or archived luminosities, submit PBS work, or reintroduce spectral ageing.
Nine new tests pass. GitLab raw source was inaccessible (HTTP 403); exact
caller settings, source receipts and analytic sensitivities are verified,
not a fresh execution or source-level audit of PRAiSE internals.
