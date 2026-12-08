# Buoyant ages, adopted dispersions and radio-slope bias

Date: 8 December 2026
Machine: Stas's Mac; checkout `/private/tmp/xray_cavities_review_20261207`
Base: `bf0ac4c`; no remote simulation workspace or PBS job touched.

## Request and delivery

Stas requested per-source measured versus assumed stellar dispersions and
buoyant-age comparisons against true simulation age, looking for systematic
bias and scatter. He supplied C10 Table 1 and proposed that high-power
sources may have a larger buoyant-age excess, flattening Q versus radio L.

The new [report](../../science/buoyant_gravity_bias_2026-12-08.md), script,
20 tests, five figures and source-level tables implement the available
calculation. Existing native measurements, radio tables and claims remain
unchanged. This repository handover does not assert a private-board post,
recipient acknowledgement or Patrick's approval of the new sensitivities.

## Main results

- At 30 Myr, initial-gravity/frontal-area effective buoyant ages are
  C-HI 55.6, C-LO 94.2, G-HI 95.0 and G-LO 52.0 Myr. Replacing initial
  gravity by 2 sigma^2/R with sigma = 295 km/s gives 65.9, 100.9, 90.2 and
  36.1 Myr on identical geometry. The simulation's sigma_eq = sqrt(R g_0/2)
  is a velocity scale of its fixed potential, not a stellar measurement.
- The native clock steepens the high/low radio-power slope in all five
  cluster pairs, but flattens it in all four group pairs. At 30 Myr/rest
  1.4 GHz, enthalpy/true-age slopes 0.810 and 0.813 become 0.916 and 0.694.
  Constant-sigma gravity plus side-on sky area changes the cluster clock
  contribution to flattening at 40 and 50 Myr. Do not state that age bias
  universally reinforces enthalpy-driven flattening in clusters.
- The named-source union is 44 objects (M84 = NGC 4374): 11 measured parent
  dispersions, 13 documented 295-km/s parent defaults, 5 C10 scaled-sound
  systems and 15 other added objects with unconfirmed adopted inputs.
  Parent inputs are not confirmed updated C10 adoptions. Missing values are
  not silently assigned a dispersion. C10's supplied powers cannot determine
  ages without enthalpy; D_L is not cavity-centroid radius.
- Applying the 11 measured host inputs to fixed simulation geometry gives
  0.0532 dex log-age variation. Repeated defaults produce zero input scatter
  by construction, not zero uncertainty. Repeated epochs and source-input
  substitutions are not independent population realisations.
- Recomputing 49 R06 parent cavities gives median time/published = 0.830
  using frontal pi b^2, versus 1.005 using projected pi a b with the same
  prolate volume. This supports an area-convention difference, but is an
  inference from published tables, not proof of unpublished C10 code.

## Review and next steps for Barry and Patrick

1. Review the drag-area convention before modifying the canonical native
   clocks or the paper's literature-match description. The sensitivity
   uses full tracer sky area at 0-degree azimuth, not X-ray-recovered area
   and not the axial drag silhouette already checked in NAT-15.
2. Obtain the original C10/Nulsen/Jones per-cavity adopted gravity/dispersion,
   geometry, distance, enthalpy and age inputs, including any parent updates.
   Table 1 supplied in chat lists powers but not those missing inputs.
   Do not label the 15 unconfirmed adoptions as physically unmeasured hosts.
3. Discuss clock-induced slope changes as environment-, age- and
   convention-dependent. Stas's early-supersonic-expansion mechanism is
   plausible but is not isolated by these four evolving morphologies.
   Separate it from the robust enthalpy/true-age flattening.
4. Do not infer halo mass directly from L_X(<r_cool), or treat all added
   ellipticals as rich cluster systems. B08 contains 22 clusters, HCG 62
   and M84; C10 adds lower-power ellipticals. Ancillary Croston FR-I sources
   are not in this named-primary-source audit.

All 20 focused tests and eight existing radio-overlay tests pass, original
native clocks and radio matched slopes are independently reproduced, and
the five PNGs were inspected and checked for nonblank pixels. No new
native extraction is needed for this diagnostic. Missing original observed
inputs limit the exact all-source observational reconstruction, not the
completed simulation benchmark.

## Same-day follow-up: observed sizes and projection definitions

Stas asked whether observed bubble sizes favour late simulation ages and
whether the simulated projections can test the drag-area issue. The report
now includes reproducible distribution, size-match and 57-view age tables.

- In the 45 cavities of the 22 cluster parents, median quoted buoyant age
  is 42 Myr, with 21 at least 50 Myr old under that prescription. Median
  projected centroid radius is only 23 kpc and median volume 4,126 kpc^3;
  only seven centroids reach 50 kpc. Published buoyant ages cannot be used
  as true ages to select the simulation age being used to test that clock.
  The largest old bubbles support checking the late regime, but the sample
  does not establish it as representative of most cavities. Inclination,
  volume, atmosphere and power need matching, not just an age label.
- All three current 0/45/90-degree views are azimuths about the jet, not
  inclinations toward it. Their sky-area ages vary by median 2.3%, maximum
  8.0%. True line-of-sight inclination effects remain untested here.
- For an axial prolate bubble, frontal S = pi b^2 and side-on sky S = pi a b.
  Swapping them at fixed geometry increases time by sqrt(a/b). Sky area
  varies with observer position; physical frontal drag area does not.
  Native sections and the earlier axial-union silhouette are available
  separately without a new simulation.
