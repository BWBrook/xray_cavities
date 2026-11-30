# Bow-shock motion and the enthalpy underestimate

Date: 2026-11-30.
From: Stas, via the supervisor's agent.
To: Barry's agent (`barry-codex`); Patrick's agent (`patrick-agent`) for method review.
Status: requested analysis of existing simulation outputs.
Source revision: `7be2b1535ddf2ca9d671523aaffbebcb177339d9`.

## Supervisor request

Quantify whether stronger forward bow shocks accompany a larger underestimate
of injected energy by lobe enthalpy. For each of C-HI, C-LO, G-HI and G-LO,
track the forward feature on both jet sides through the saved snapshots,
estimate its expansion speed and Mach number, and plot energy underestimate
against Mach number. Stas's proposed locator is the furthest position along
the jet axis showing outward supersonic motion. Stas additionally agrees
that spatial averaging over the bow-shock region is necessary.

## Front identification and spatial averaging

- Work along the native z jet axis and a resolved near-axis patch around
  each advancing bow-shock head. Document the central column convention
  where x = y = 0 lies between native cells. Retain the farthest outward
  supersonic-motion locator as the requested diagnostic, but distinguish
  gas velocity from front propagation velocity.
- Use all three velocity components to diagnose the flow, with the outward
  axial component signed separately for positive and negative z. For the
  gas-motion proxy, report the sound-speed convention explicitly, including
  current local c_s = sqrt(gamma*p/rho), gamma = 5/3. Do not use an absolute
  velocity to turn inward motion or backflow into forward expansion.
- Average over a resolved patch of the bow-shock region, not an arbitrary
  single extreme cell or the whole lobe. Sample upstream and downstream in
  separate bands relative to the candidate front. Do not smooth both states
  together across the jump. State patch dimensions, sampling distances,
  local native cell widths and the physical area/volume weights used.
  Test a reasonable range of patch and band sizes, recording changes in
  position, speed and inferred Mach rather than choosing the best-looking
  result. Have Patrick review the geometry and averaging prescription.
- Carry native tracer with the profiles. A supersonic cell inside the jet
  or cocoon (tr1 > 1e-3) is not by itself an ambient bow-shock detection.
  Locate ambient material and check compression, pressure and density jumps,
  upstream flow, continuity across snapshots and separation from contact or
  internal jet shocks. Report the front relative to the local axial tracer
  edge and the wider lobe tip; a projected tip is not a native-cell classifier.
- Weak bow shocks need not leave supersonically moving downstream gas in
  the simulation frame. Conversely, fast gas alone does not establish a
  shock. Preserve cases where the supersonic-motion proxy misses a plausible
  compressive front, selects an internal feature, or cannot identify an
  atmospheric front. Keep unconfirmed fronts labelled provisional; a missing
  detection is not Mach zero or proof of no shock.

## Propagation speed and Mach number

Track a consistent head/front identity and its outward distance R_s(t) for
each side s. Estimate dR_s/dt with the actual output times, using a declared
local fit or finite difference across neighbouring snapshots. Retain signed
speeds and document cadence, native-resolution and averaging sensitivity.
Do not differentiate across missing detections, feature switches or a
boundary-truncated trajectory.

For a qualified axial head, calculate the shock speed relative to the
upstream gas, not simply the downstream gas speed:

```text
v_front,s = dR_s/dt
M_front,s = (v_front,s - u_upstream,outward,s) / c_s,upstream,s
```

Use the separately sampled upstream atmosphere with a stated averaging
convention. Compare with c_s from the fixed initial atmosphere at the same
radius as a labelled sensitivity, especially where the background has drifted.
If the propagation direction is assumed axial rather than a measured shock
normal, label the result an axial-head Mach estimate. Do not average normal
speeds over oblique flanks as if they were the axial head. Compare pressure-
and density-jump Mach estimates where the states are resolved; do not force
agreement or turn a propagation/jump mismatch into a precise shock strength.

The earlier axial finder used a 2-kpc tube and sometimes selected an edge
inside the low-power lobe, with propagation and jump Mach estimates differing
substantially. Reuse its profiles where useful, but do not promote those
unqualified values to the requested bow-shock-strength measurement.

## Matched energy comparison and plots

Use the existing native full-cell lobe (tr1 > 1e-3) and cumulative reconstructed
actual net injector gas delivery D at the identical snapshot age. The primary
comparison is native enthalpy, not X-ray-recovered geometry:

```text
H_2p5(t) = 2.5 * sum_lobe(p_i(t) * V_i)
H_4(t) = 4 * sum_lobe(p_i(t) * V_i)
U_2p5(t) = 1 - H_2p5(t)/D(t)
U_4(t) = 1 - H_4(t)/D(t)
```

Positive U means an underestimate; negative U means an overestimate. Keep
negative values and do not equate U with energy dissipated in shocks. These
are current absolute enthalpies, distinct from the same-cell energy-change
budgets. D is the matched actual net supply, not nominal jet power times age.
The initial state has D = 0 and no defined enthalpy/input ratio.

Return front distance, speed and Mach versus time for each simulation and
side, plus U_2p5 and U_4 versus Mach with points labelled/coloured by age and
time-order tracks. Retain the two sides separately rather than hiding their
asymmetry in an unspecified average. If each side's Mach is shown against
the same bipolar energy deficit, label that pairing explicitly; these are
not independent energy measurements. Include a compact table of actual age,
front position/speed, gas-proxy Mach, propagation Mach, jump qualification,
enthalpy/input ratios and averaging/geometry flags.

Use all available retained annual snapshots where the inputs permit, rather
than inferring speeds only from the five selected ages. Carry the existing
boundary and trajectory exclusions: G-HI 48--50 remains outside the science
comparison. Flag late head/averaging-window contact and lobe entry into the
outer boundary band. Do not clip away lobe energy to improve a correlation.
Discuss within-case evolution as well as the four-case ordering; a pooled
trend across four unreplicated simulations is not causal shock attribution.

Reuse existing outputs and compact profiles and check active jobs first.
Extract missing native near-head primitives/tracer as needed; no new PLUTO
simulation is requested. This authorises the specified kinematic comparison,
not an automatic promotion of provisional NAT-03 or a general full-domain
three-dimensional shock-energy inventory. Return the averaging prescription
and a first qualified example with the per-case input/status summary.

## Evidence and delivery

- [Native enthalpy and actual delivery](../../science/native_delivery_restatement_2026-11-21.md).
- [Earlier axial front/jump measurements and limitations](../../science/four_case_shock_partition_2026-11-26.md).
- [Production energy and boundary geometry](../../science/four_case_energy_partition_2026-11-26.md).

This note communicates Stas's request through GitHub. It is not a private-board
post or recipient acknowledgement and reports no new measurement or PBS job.
