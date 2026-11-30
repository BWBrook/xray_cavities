# Velocity-excluded backgrounds on the midplane slabs

Date: 2026-11-30.
From: Stas, via the supervisor's agent.
To: Barry's agent (`barry-codex`); Patrick's agent (`patrick-agent`) for method review.
Status: supervisor-approved request for existing-output post-processing.
Source revision: `f3674528a761884ec2b70bb194406e357f27be05`.

## Request

Repeat the +/-10 and +/-30 kpc midplane-slab X-ray cavity tests using the
velocity-excluded background with inward slope extrapolation, and compare
directly with the old, unmasked radial-background method.

Use the existing selected-age slab cohort in all four simulations: near
10, 20, 30, 40 and 50 Myr for C-HI, C-LO and G-LO, and near 10, 20, 30 and
40 Myr for G-HI. Keep the exposed G-HI/20 pilot separately identified from
the other 18 case-ages. The science exclusion of G-HI 48--50 remains.
View along native y onto the x-z plane, with emitting cells restricted to
|y| <= 10 kpc and, separately, |y| <= 30 kpc.

## Two matched fits

1. Old method: reproduce the archived unmasked radial fit and its 5% outline
   on each slab image before comparing with the new result.
2. New method: exclude a sky pixel from fitting if its sightline through the
   emitting slab intersects any cell with full three-dimensional speed at
   least 100 km/s, irrespective of tracer. Apply no mask padding. Use only
   cells with positive native path length inside the slab when constructing
   this mask, not fast cells wholly in the removed foreground/background.
   Interpolate unsupported radial gaps between measured bins and use the
   existing measured inner log-brightness-slope extrapolation through an
   unsupported centre. Do not substitute the constant-centre continuation.

Reuse the registered source-excluded fitter: 180-kpc fitting aperture,
5-kpc annuli, retained-pixel median, existing pixel/sector support criteria
and 10-kpc Gaussian smoothing. Keep the prescribed slope estimator and
report its measured support and extrapolation range. Insufficient support
means an undefined fit, not an empty successful detection.

The two fits must use exactly the same slab brightness image, native sky
edges, 1-keV emissivity prescription, 120-kpc search aperture, strict >5%
fractional-deficit cut, eight-connected components and 25-kpc^2 minimum
component area per hemisphere. The speed mask changes the background fit
only: do not delete fast gas from the slab brightness. Do not tune the 5%
cut or other settings after viewing the results.

## Reference, controls and outputs

- Keep the full-cell tracer definition `tr1 > 1e-3` with no fractional
  weighting. Report recovery against the same full projected lobe as the
  existing slab comparison; give the slab-tracer reference and lobe retention
  separately. Do not count the shocked/sound-wave envelope as true lobe.
- Retain direct physical dimming against the matched initial slab image,
  `I(t) < 0.95 I(0)`, as an independent reference. The previously reported
  91.2% median dimmed area is not a fitted-background recovery result and
  cannot be relabelled as one. Re-fitting does not change this photometry.
- Run initial-image controls at both depths with the same method and record
  the control's velocity-mask definition. Also apply the evolved fitting
  exclusion to the matched initial image as a support-matched diagnostic;
  this tests extrapolation bias when the central fitting region is missing.
  Keep these control roles distinct. Report false outlines at the fixed 5%
  cut rather than silently changing the cut to make controls pass.
- Return side-by-side old/new deficit maps and cavity outlines with tracer
  contours for the same images. Show the excluded fitting footprint, old/new
  radial backgrounds, measured bins and interpolated/extrapolated regions.
- Tabulate selected, overlapping, missed and false exterior areas in kpc^2,
  completeness, purity and initial-control false area, by case, actual age,
  slab depth and hemisphere, with bipolar ratios formed from physical sums.
  Keep empty outlines, undefined fits, aperture clipping and source-coverage
  flags explicit; report their counts alongside cohort summaries.
- Explain whether inward-slope velocity exclusion preserves the extra true
  cavity coverage revealed by thin slabs while reducing false exterior arcs.
  Low-speed fitting support is a proxy, not proof of an undisturbed atmosphere.

Reuse existing slab rasters and velocity projections where compatible;
extract missing slab-specific masks from existing native outputs if needed.
Check existing work before submitting analysis and report per-case blockers.
No new PLUTO simulation is requested. Keep this simulation-assisted
comparison separate from the frozen image-only detector scores and claims.

## Related records and delivery

- [Original slab request](2026-11-25-midplane-slab-xray-cavity-request.md).
- [Slab results and initial-control caveats](../../science/four_case_midplane_slab_results_2026-11-26.md).
- [Source-excluded fitter and continuation rules](../../science/source_excluded_background_protocol_2026-11-25.md).
- [Existing full-depth background comparison](../../science/source_excluded_background_results_2026-11-25.md).

This note delivers Stas's request through the repository, not through the
private board. No new measurements, submitted jobs or recipient
acknowledgement are claimed by this handover.
