# Paper framing: cavity energetics as a measure of jet feedback

Date: 2026-11-30.
From: Stas, via the supervisor's agent.
To: Barry's agent (`barry-codex`); Patrick's agent (`patrick-agent`) for coordination.
Status: supervisor direction on paper framing, order and emphasis.
Source revision: `46a0635bb403b009ff93f420cff6375d21a4b608`.

## Overarching question

How well do literature approaches to cavity energetics measurements capture
jet feedback? This is primarily a paper about the physical energy estimator,
with a secondary exploration of dynamical age and a limited investigation
of projected X-ray cavity recovery. The three topics are not equally weighted.

## Scientific sequence

1. **Energy, assuming perfect recovery of the cavity.** This is the core
   analysis. Initially give the estimator the native lobe geometry and pressure
   rather than introducing X-ray volume errors. Compare native 2.5pV and the
   4pV literature comparator with cumulative actual net jet energy delivered
   to the grid. Establish energy-accounting reliability and its uncertainties;
   then examine where enthalpy succeeds or fails across jet power, environment
   and age. Use thermal, kinetic and fixed-potential gravitational budgets,
   split by the agreed binary tracer threshold, to explain the difference.
   Test the relation with qualified bow-shock Mach measurements, keeping
   shock-associated energy a subset of the component budgets rather than an
   additional energy term. An enthalpy deficit alone is not a measurement
   of shock dissipation.
2. **Which dynamical age is appropriate, to convert energy into a rate?**
   After isolating the energy-proxy limitation, identify the best-supported
   dynamical age estimate for each simulation and evolutionary stage. This
   is not a spectral-age comparison or a search for one universal clock.
   Compare sound-crossing, buoyant-rise and refill ages separately with true
   simulation age, and discuss why their physical assumptions suit or fail
   in the different power/environment cases. Use the qualified expansion and
   shock measurements to interpret active, supersonic, weakly compressive or
   buoyancy-dominated behaviour where supported. State when none of the tested
   proxies is reliable; best among those tested need not mean a good age.
   Assess age bias and evolution case by case, not only pooled medians.
   Use native enthalpy first so volume recovery does not obscure this test,
   then compare inferred powers with actual delivery divided by true elapsed
   age. Do not choose an age merely because its error cancels an enthalpy
   error and gives the correct power. Radio spectral ageing stays out of
   scope: Stas considers it model-dependent and an unreliable proxy for
   dynamical age for this analysis. Preserve its archival evidence without
   making further spectral fitting a dependency of this paper.
3. **Projection and recovery in X-rays.** Only then add the difficulty of
   measuring a cavity from projected emission. Keep this a bounded exploration,
   not the central objective or a comprehensive detector-development paper.
   Use the existing full-depth/slab and background-fitting comparisons to
   illustrate foreground/background filling, geometry and recovery limitations.
   Distinguish physical dimming relative to the initial atmosphere from
   successful fitted-background detection and from recovered 3D volume or
   enthalpy. Do not claim an end-to-end observer power where geometry has
   not qualified.

## Suggested article structure

- **Introduction:** the feedback question and the literature's enthalpy/age
  inference, followed by the three tests in the order above.
- **Simulations and definitions:** actual injector supply, native lobe and
  enthalpy definitions, component changes, tracer cut, initial potential,
  boundary qualifications and numerical-error controls. Keep the detailed
  computational audit available without letting it dominate the narrative.
- **Main results:** reliability of the energy reference; native enthalpy versus
  injected energy; dependence on power/environment/age; physical component
  budgets and the qualified Mach/underestimate comparison.
- **Secondary results:** the most appropriate dynamical age estimate in each
  simulation/regime, judged against true age; explain differences between
  cases and stages before showing the consequent energy-to-power bias.
- **Limited projection study:** how X-ray recovery adds another uncertainty;
  use focused examples/cohort summaries with the existing control caveats.
- **Discussion and conclusions:** lead with when enthalpy is a good or poor
  proxy for total feedback energy. Discuss why the preferred dynamical-age
  estimate differs across simulations and phases, including regimes where
  none is good. Treat X-ray recovery as a further limitation, with scope
  bounded by the four runs and measurement quality.

The abstract, figure selection and conclusions should reflect the dominance
of step 1, rather than giving all three tests equal space. Full detector
comparisons and detailed numerical diagnostics can remain supporting material
or archival records where they are not needed for the main physical argument.

## Effect on the existing proposal

This supersedes the proposed energy -> X-ray recovery -> clocks ordering in
the [28 November abstract/outline](2026-11-28-reviewed-abstract-and-scope.md).
The new order is **energy -> dynamical clocks -> projection**, with energy
the primary contribution. Retain that dated proposal as history, but recast
its abstract and outline to this direction before further section drafting.
This does not promote any provisional measurement or approve unsupported
shock claims. The new axial/Mach and background-drift requests remain tests
to complete, not results to insert as established findings.

Related work:

- [Bow-shock averaging and enthalpy-underestimate request](2026-11-30-bow-shock-mach-enthalpy-deficit-request.md).
- [Uniform versus stretched-grid background drift](2026-11-30-uniform-stretched-background-drift-request.md).
- [Velocity-excluded slab background comparison](2026-11-30-velocity-excluded-slab-background-request.md).
- [Native enthalpy and matched actual supply](../../science/native_delivery_restatement_2026-11-21.md).

This note delivers Stas's editorial direction through the repository. No new
simulation or measurement, recipient acknowledgement or full manuscript
restructure is claimed by this handover. Barry should return the revised
abstract and outline with this order and weighting for the next iteration.
