# Background drift on uniform and stretched grids

Date: 2026-11-30.
From: Stas, via the supervisor's agent.
To: Barry's agent (`barry-codex`); Patrick's agent (`patrick-agent`) for review.
Status: supervisor-requested comparison using existing simulation outputs.
Source revision: `b039670a5246bab98ca8daf1f3c1b60233928bf0`.

## Scientific question

Compare the background drift in the uniform-grid no-jet cluster and group
controls with all four stretched-grid jet runs, using regions presumed to be
outside the jet disturbance. Test snapshots near 30 and 50 Myr, separately
excluding 0, 40 and 50 kpc from every computational face. Small or empty
regions in late high-power runs are an expected outcome, not a failed test.

This follows the discussion of C-LO's interior energy excess. A geometric
boundary exclusion alone does not demonstrate stable gas. The earlier
interior-cuts table measures coarse-control drift and is not a matched-grid
measurement of the production atmosphere.

## Fixed region definition

For each production case j and requested snapshot t, define:

```text
R_tracer(j,t) = max sqrt(x_i^2 + y_i^2 + z_i^2) over cells with tr1_i > 1e-3
R_exclude(j,t) = 2 * R_tracer(j,t)
d_face(x,y,z) = min(x-xmin, xmax-x, y-ymin, ymax-y, z-zmin, zmax-z)
Omega(j,t,b) = cells outside R_exclude(j,t), and at least b from every face
b = 0, 40, 50 kpc; requested t = 30, 50 Myr
```

Use the full three-dimensional native tracer extent from the origin, not a
projected length, a centroid distance, or a fractional-tracer-weighted radius.
The tracer threshold and factor 2 are fixed for this comparison. The factor
is Stas's proxy for allowing disturbed/shocked/wave gas ahead of the lobe;
it does not certify the remaining gas is undisturbed. Do not add a speed cut
that would remove the very spurious motions being measured.

For every production case-age, apply its numerical R_exclude and the same
physical box exclusion to the corresponding uniform-grid atmosphere. A
no-jet run has no lobe radius of its own. In particular, C-HI and C-LO may
give different control masks at the same age; likewise G-HI and G-LO.
Do not compare either with an unmatched whole-box control sum.

Use native cell volumes without interpolating the fluid fields between
grids. State the native-cell inclusion convention for both the sphere and
the inset box and report actual retained geometry/volume. Check sensitivity
to edge-cell membership if the region is small; do not mistake a different
retained volume for a grid-dependent drift. Comparisons between grids are
regional integrals/statistics, not cell-index subtractions.

## Runs, times and limitations

- Compare C-HI and C-LO with cluster 002003 no-jet controls, and G-HI and
  G-LO with group 002031 controls. The primary no-jet comparator is the
  outflow member of the uniform-grid pair, matching production boundaries.
  Show the reflective member separately to identify common drift versus a
  boundary-condition-dependent difference.
- Record actual output times, native grid, atmosphere/table identity,
  boundary conditions, solver/entropy settings and available timestep/build
  differences. Use the requested 30- and 50-Myr outputs where available;
  disclose any time mismatch or unavailable input, rather than silently
  substituting an earlier snapshot.
- G-HI/50 is requested here only as a flagged boundary-contaminated
  diagnostic if retained data are available. Its existing science exclusion
  remains in force. Tracer contact makes the measured on-grid extent a
  possible lower bound on the source extent. Do not promote it to a valid
  science state or substitute 47 Myr without labelling a separate comparison.
- Check the geometry before expensive reads. If the radius covers the whole
  retained box, report zero available volume and undefined drift statistics.
  For a small nonempty region give volume, cell count, initial gas mass and
  fraction of the inset box. Sparse coverage limits the conclusion; it must
  not hold up C-LO, C-HI or G-LO.

## Measurements and return

Use the current-snapshot region Omega for both current and initial fields
within each run. Subtract at the same native positions before summing; no
Lagrangian tracking or comparison with a differently selected initial mask.
With gamma = 5/3 and the fixed initial, centre-zero potential Phi_0, compute:

```text
delta E_thermal_i = (p_i(t) - p_i(0)) * V_i / (gamma - 1)
delta E_kinetic_i = (rho_i(t)*|v_i(t)|^2 - rho_i(0)*|v_i(0)|^2) * V_i / 2
delta E_gravity_i = Phi_0_i * (rho_i(t) - rho_i(0)) * V_i
delta E_total_i = sum of these three changes in cell i
```

1. For thermal, kinetic, gravitational and total energy separately, report
   signed sums and sums of absolute cellwise changes in erg. Include initial
   and current regional energies and signed/absolute mass changes. Absolute
   total drift means sum(abs(delta E_total_i)), not a sum of the three
   component absolute drifts. These measure redistribution as well as net
   energy gain; retain their distinction.
2. Provide volume-normalised drift and a clearly labelled common initial
   thermal-energy scale for cross-grid comparison. Also relate drift to the
   matched production case's cumulative actual injector delivery, while
   explicitly stating that the control has no injected jet energy. Do not
   compare percentages using different HI/LO denominators as a grid effect.
3. Report maximum three-dimensional speed and local Mach number with their
   coordinates and nearest-face distances, plus representative speed/Mach
   statistics and pressure/density departures from the initial atmosphere.
   Retain Stas's earlier approximately 0.05 local-Mach tolerance as context,
   not as proof of negligible energy drift in a massive atmosphere.
4. Return concise tables and plots by atmosphere, jet case, age and boundary
   exclusion. Show uniform outflow, uniform reflective and stretched
   production results together, including coverage flags. Explain whether
   increasing the exclusion reduces signed excess, local redistribution,
   motion, or some combination.

Differences are consistent with a grid/setup dependence but do not isolate
grid stretching as the sole cause: the production member contains a jet,
the exclusion is a proxy, and build/timestep differences may matter. This
comparison does not authorise subtracting the coarse-control drift as an
exact correction to production, or treat an open region as a closed energy
budget. It does not replace the existing R100/R300 energetics definitions.

Reuse existing outputs/reductions and check live work before submitting
post-processing. No new PLUTO simulation or new shock-front search is
requested. Barry should report input availability, first results and any
per-case blockers; proceed independently on the cases that are ready.

## Related evidence and delivery

- [Production component budgets and numerical setup](../../science/four_case_energy_partition_2026-11-26.md).
- [Uniform-grid boundary pairs and drift definitions](../../science/paired_boundary_results_2026-11-04.md).
- [Earlier all-case boundary and injection request](2026-11-17-all-case-boundary-injection-audit-request.md).

This publishes Stas's analysis request through the repository. It is not a
private-board post, recipient acknowledgement or a report of a submitted
job. No new drift measurements are claimed by this handover.
