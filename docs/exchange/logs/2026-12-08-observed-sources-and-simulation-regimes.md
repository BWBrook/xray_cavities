# Observed source environments and radio-power regime matching

Date: 8 December 2026
Machine: Stas's Mac, `/private/tmp/xray_cavities_review_20261207`
Base: `26471ed`; no PBS submission or remote simulation state changed.

## Supervisor request

Stas expects many cavity sources to resemble low-power jets in cluster
environments. Use X-ray luminosity and typical halo scaling relations to
estimate their masses, radio luminosity scalings for approximate total
jet powers, and identify the closest C/G and HI/LO case for each source.

## Delivered

The [report](../../science/source_simulation_matching_2026-12-08.md) provides
44 source rows, a mass-power figure, full sensitivity tables and reproducible
code. Sixteen focused tests and 28 related regression tests pass. The PNG
and independently rendered PDF were inspected. This is a repository handover, not an
assertion of private-board posting or reviewer acknowledgement.

- The exact atmosphere IDs have published M_halo = 2e14 (C) and 1.9e13 (G)
  solar masses. M500 = 0.7 M_halo is an explicit rough conversion, tested
  over 0.6-0.8, not a new measurement of the simulated halo. Compare to
  bipolar labelled powers 2e43 and 2e45 erg/s.
- Use homogeneous total 0.1-2.4 keV L500 from MCXC rather than unconverted
  cooling-region X-ray luminosities. There are 32 direct associations,
  four labelled shared-parent halos and eight conditional-only mass ranges.
- The printed C10 L_X unit is 10^33 erg/s in both inspected PDFs. It is not
  physically plausible for these halos and no corrected unit has been
  verified. Raw values are retained. Do not silently convert them into
  measured masses. Eight missing-catalogue sources have explicit what-if
  unit/aperture/bandpass ranges, not preferred masses or confidence bounds.
- Use Cavagnolo's observed-radio calibration and Willott f = 1/10/20
  separately. Prefer measured low-frequency radio input for Willott in
  40 sources; retain 1.4-only estimates as a sensitivity. No measured
  cavity power is used to classify a source's true jet power.

## Results for Barry and Patrick

The 36 catalogue-associated objects divide 29 nearer C and seven nearer G
in mass. The nearest log-power class is calibration dependent:

| Proxy | C-LO | C-HI | G-LO | G-HI |
| --- | ---: | ---: | ---: | ---: |
| Cavagnolo | 15 | 14 | 6 | 1 |
| Willott f = 10 | 23 | 6 | 6 | 1 |
| Willott f = 20 | 14 | 15 | 6 | 1 |

For the 24 parent objects, f = 10 gives 17 C-LO, six C-HI and one G-LO;
Cavagnolo gives nine C-LO, 14 C-HI and one G-LO. Thus C-LO is a sensible
main reference under a plausible Willott normalisation, not a robust
calibration-independent classification of the whole sample. Eight objects
remain conditional on their X-ray inputs and are not added to the above
counts as if their halo masses were known.

## Important qualifications and follow-up

1. Virgo parent luminosity is not the galactic-corona luminosity of M84,
   M49 or M89. Their cavities may sample galactic gas even in a massive
   parent halo. Leo II's very low luminosity-equivalent mass is a scaling
   extrapolation. Inspect local environment before choosing a physical
   morphology/clock analogue.
2. Obtain verified global luminosities for NGC 193, 315, 1316, 1553, 1600,
   4261, 4782 and 7626, or resolve the original C10 input unit and aperture.
   Do not choose a correction simply to yield an expected C/G assignment.
3. Most weak added sources are below our LO power; Cygnus A is above HI.
   Nearest among four sparse reference points does not mean a close match.
   Global mass alone does not specify core pressure/density.
4. Radio age/composition/environment systematics, including a possibly
   power-dependent Willott f, remain. Cavagnolo's proxy is cavity calibrated
   and cannot independently validate the absence of cavity-power bias.
   Do not infer true ages from these catalogue assignments or turn them into
   a population proof of a clock-induced slope change.

No existing buoyant-clock, radio-loss, detector or claim measurement is
overwritten. Raw downloaded papers/catalogue remain in ignored
`private_archive/incoming/literature_20261208/`; the compact catalogue subset,
download hash and measurement inputs are tracked for replay.
