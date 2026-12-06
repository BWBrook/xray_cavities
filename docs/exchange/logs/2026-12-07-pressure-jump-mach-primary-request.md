# Use pressure-jump Mach for the enthalpy comparison

Date: 2026-12-07.
From: Stas, via the supervisor's agent.
To: Barry's agent (`barry-codex`); Patrick's agent (`patrick-agent`) for sampling review.
Status: supervisor method direction; reanalyse existing measurements first.
Source revision: `b5d13983f2961a238396809e454e31e0e7629c93`.

## Decision

Stas asks for one consistent measure of shock strength for the comparison
with cavity enthalpy underestimate. Adopt the **pressure-jump Mach number**
as primary in all four simulations. The simulations have no radiative cooling.
Keep density-jump and front-propagation Mach as separately labelled checks,
not vetoes requiring agreement before a pressure estimate can be plotted.

This supersedes the three-estimator factor-1.5 agreement requirement as the
primary selection for the requested Mach/enthalpy analysis. Preserve the
registered 1 December result and its pass/fail counts as historical diagnostics.
Do not silently change the frozen result or promote NAT-16's status before
the new analysis is reviewed.

## Pressure estimator and sampling

For gamma = 5/3 and the actual current downstream/upstream pressure ratio:

```text
J_p = <p_downstream> / <p_upstream>
M_p = sqrt(((gamma + 1)*J_p + (gamma - 1)) / (2*gamma))
    = sqrt((4*J_p + 1)/5)
```

Use the existing spatial averaging around each bow-shock head, with upstream
and downstream bands kept separate. Report patch/band dimensions and native
weights, repeat the declared sampling sensitivities, and show representative
pressure profiles and selected bands for each case. Do not average across
the discontinuity. The ratio is between the two states at the same epoch,
not current pressure divided by initial pressure in one cell. Keep the
initial same-band pressure gradient as a stratification/drift diagnostic;
do not silently substitute a gradient-divided ratio into the jump formula.

The adiabatic ideal-gas pressure jump remains sensitive to strong shocks,
whereas the density ratio approaches four. Lack of cooling motivates this
choice but does not make every pressure enhancement an ambient bow shock.
Retain qualifications for lobe/internal features, unresolved or ambiguous
front locations, valid positive primitives, finite bands and boundary contact.
A ratio at or below one is not a compressive pressure-jump shock estimate;
keep the reason for a missing estimate rather than reporting Mach zero.

## Do not retain the old selection through another route

- Replot pressure-derived strength without requiring agreement with
  density-derived or propagation-derived Mach. Do not discard a pressure
  point solely because those other estimates disagree or are unavailable.
- Pressure strength does not require a centred three-snapshot propagation
  speed. Include spatially identified heads with valid pressure sampling even
  when a neighbouring output supplies no speed, and show the timing flag.
- The current locator also requires raw and gradient-corrected density jumps
  above 1.05, a raw density ratio below four and other upstream/velocity cuts.
  State those inherited conditions explicitly. Assess with Patrick whether
  they exclude plausible pressure-defined bow shocks, and document any
  revised pressure-led candidate rule before applying it. A strength-only
  replot of the old candidates is a useful first result, but is not a fully
  density-independent front search.
- Keep the native tracer cut tr1 > 1e-3 to distinguish jet/lobe gas from
  ambient material. Preserve the distinction between a qualified location,
  a pressure-based strength and the independent kinematic checks. A failed
  cross-check warrants a visible flag and investigation, not automatic proof
  that there is no shock.

## Requested comparison

For each simulation and jet side, plot the time-ordered pressure Mach against
the matched bipolar deficits `1 - H_2p5/D` and `1 - H_4/D`. H uses full-cell
tracer-defined lobe pressure/volume, and D is cumulative reconstructed actual
net injector gas delivery at the same output time. Keep negative deficits
(overestimates), separate sides and age labels. Both sides share the same
bipolar deficit; do not count them as independent energy measurements.

Use all available retained snapshots with valid head pressures, with G-HI
48--50 still excluded. Report front counts and missing-data reasons by case,
age and side, and compare with the old jointly qualified subset. Show density
and propagation discrepancies in companion diagnostics rather than using
them to thin the primary pressure-Mach plot. Discuss within-run evolution
separately from the four-case ordering; do not call the enthalpy deficit a
direct measurement of shock dissipation or assume the correlation in advance.

Start from the archived annual side tables and native head profiles; the
existing code already records `mach_pressure` via `_rh_mach_from_pressure`.
No new PLUTO run or full-domain shock-energy inventory is requested. Return
the first pressure-based tracks and plots, the remaining locator-selection
limitations, and Patrick's averaging review. New native reads are needed only
where the retained profiles cannot support the reviewed sampling.

## Evidence and delivery

- [Earlier axial tracks, selection and worked examples](../../science/axial_head_tracks_2026-12-01.md).
- [Registered original locator and agreement filter](../../science/axial_head_protocol_2026-12-01.md).
- [Pressure conversion in the existing code](../../../scripts/science/snapshot_shocks.py).
- [Original spatial-averaging request](2026-11-30-bow-shock-mach-enthalpy-deficit-request.md).

This note communicates Stas's decision through the repository. It reports no
new Mach measurements, rerun plots, submitted jobs or recipient acknowledgement.
