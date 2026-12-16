# X-ray cavities as measures of jet energy

How well do literature approaches to X-ray cavity energetics capture jet
feedback in galaxy clusters and groups?

This project tests that inference against four deterministic hydrodynamic
jet simulations. The current paper primarily tests native cavity enthalpy
against actual injected energy, initially assuming perfect cavity recovery.
It then combines each lobe’s enthalpy and dynamical age to estimate jet power
and compares the sum for the two lobes with mean injector delivery. The X-ray
comparison measures the effect of cavity volume errors at supplied lobe pressure,
then tests how substituting the undisturbed atmospheric pressure changes enthalpy. The
discussion asks when enthalpy traces jet input and whether measuring a bright
shocked shell could improve the estimate for a high-power jet in a group.
[Article draft](manuscript/text/main.md) · [Three figures and captions](manuscript/text/figures.md) · [Supporting tables and checks](manuscript/text/supporting-material.md) · [Two-page research brief](manuscript/text/brief.md)

**16 December 2026.** In the two powerful jets, lobe enthalpy accounts for
40–48% of measured delivery at the working lobe edge and at most two thirds
across [eleven definitions](docs/science/lobe_tracer_sweep_2026-12-15.md).
The low-power cluster estimate at 50 Myr moves from 113% to 77% as the
required jet mass fraction rises from 0.01% to 1%. No tested edge qualifies
either original X-ray rule on any of 108 sides. On a balanced subset of
72 sides, the [rim ellipse](docs/science/peak_ellipse_results_2026-12-16.md)
returns 23 volumes within a factor of two, short of the 34 required.

The discussion compares the radio-luminosity slopes with measured power,
enthalpy over true age, and enthalpy over buoyant age. In the cluster the
native buoyant clock counteracts the flattening introduced by enthalpy.
In the group it strengthens it. The same observed cavity hosts can also
move between the simulated low- and high-power regimes when the adopted
radio calibration changes. At all 19 epochs, applying Cavagnolo’s enthalpy
and buoyant-age convention widens the gap between the simulated sources and
the observed mean relation.
[Stas’s two-page science brief](docs/science/assets/cavity_feedback_brief_2026-12-08/cavity_jet_power_science_brief.pdf) · [Full-loss radio comparison](docs/science/full_loss_radio_literature_overlays_2026-12-08.md) · [December draft review and evidence](docs/science/manuscript_review_response_2026-12-09.md)

[Stas’s power and radio plots](docs/science/tracer_pressure_radio_explanation_2026-12-16.md)
show how the estimates change when the same luminosity is paired with
delivered power, lobe enthalpy over true age or lobe enthalpy over buoyant
age. The pressure comparison separately fixes the volume and substitutes
the initial atmospheric pressure at the lobe centroid.

The [particle composition comparison](docs/science/radio_composition_effect_2026-12-16.md)
asks how much the radio luminosity could change at fixed jet power.
Dimming only the low-power cluster source flattens the paired slope and
narrows the offset from the Cavagnolo relation. The example leaves the
measured enthalpy fractions and clocks unchanged. We retain the original
spectra because the simulations do not constrain the pressure carried by
non-radiating particles.

The wider project retains its synthetic X-ray and radio archives. The primary
enthalpy convention is **2.5pV**. For the native lobe fractions we integrate
the measured net injector gas power through the age of each measurement.
The tables also give labelled jet power times age and the 4pV literature comparator.

The current cavity-energetics analysis excludes radio spectral-age inference.
Jet-power comparisons use sound-crossing, buoyant-rise and refill ages
separately, with true simulation age as a control. Existing radio-age
diagnostics are separate archival work; see the
[25 November scope decision](docs/exchange/logs/2026-11-25-cavity-age-scope-without-radio-ageing.md).

At the 0.1% jet mass threshold, all three clocks overestimate age on every native lobe
side. Across 19 case-ages, the median inferred powers are 20.1%, 25.4% and
9.3% of reconstructed mean delivery, respectively. Sound crossing comes closest
at every low-power cluster age, buoyant rise at every high-power group age,
and the other two runs change from sound crossing to buoyant rise.
[Case-by-case ages and powers](docs/science/dynamical_ages_by_case_2026-12-01.md) · [Native clock results and X-ray eligibility](docs/science/native_cavity_clocks_2026-11-28.md)

> **Current stage, 16 December 2026.** The planned measurements are complete.
> The paper is ready for author review. The [claims ledger](claims/claims.yaml)
> records which conclusions apply to these four simulated sources.

## Start here

| Reader | Starting point |
| --- | --- |
| What has been learned? | [Reviewed energy and emission results](docs/science/turn15_energy_emission_review_2026-11-11.md), followed by the [review reconciliation](docs/science/turn18_review_reconciliation_2026-11-11.md) |
| How does the energy error affect the lobes? | [Four-case 10–12 Myr comparison and low-power forecast scores](docs/science/low_power_entropy_result_2026-11-23.md) and [the high-power age comparison](docs/science/entropy_restart_lobes_2026-11-23.md) |
| How much of the supplied energy does the lobe enthalpy represent? | [Matched fractions and their denominators](docs/science/native_delivery_restatement_2026-11-21.md) and [the short research brief](manuscript/text/brief.md) |
| How much depends on the chosen lobe edge? | [Native volumes and areas across 19 outputs](docs/science/lobe_tracer_sweep_2026-12-15.md) and [sensitivity of X-ray recovery, slopes and ages](docs/science/tracer_implications_2026-12-16.md) |
| How does the energy balance change as the jet ages? | [All 197 production intervals and the short-window calibration](docs/science/assets/production_entropy_review_2026-11-23/README.md) |
| Separate radio-age diagnostic, outside the current paper scope | [Archived tracer-weight comparison in one G-HI radio spectrum](docs/science/radio_tracer_weight_check_2026-11-23.md) |
| Do the X-ray arcs follow the compressed gas? | [Three G-HI views at 20 Myr](docs/science/ghi20_compressive_front_comparison_2026-11-23.md) and [how much false area lies beyond the front](docs/science/ghi20_front_constraint_2026-11-25.md) |
| How much does the energy of the distant atmosphere change? | [Matched regions outside twice the lobe radius, with 0, 40 and 50 kpc excluded at the faces](docs/science/matched_region_drift_2026-12-01.md) |
| Does the enthalpy shortfall track bow-shock strength? | [Axial tracks, qualification counts and the worked example for review](docs/science/axial_head_tracks_2026-12-01.md) |
| How much of the lobe do the X-ray outlines recover? | [54 held-out views, all side scores and the independent review](docs/science/heldout_xray_results_2026-11-24.md) |
| Do bright rims improve the volumes? | [Registered ellipse comparison on 36 views](docs/science/peak_ellipse_results_2026-12-16.md) · [Primary scores](docs/science/assets/peak_ellipse_scores_2026-12-16/primary.csv) · [Decision](docs/science/assets/peak_ellipse_scores_2026-12-16/decision.json) |
| Does excluding the lobe or moving gas improve the X-ray background fit? | [Full-depth comparison against the published radial outlines](docs/science/source_excluded_background_results_2026-11-25.md) · [Velocity-excluded fits on the ±30 and ±10 kpc slabs](docs/science/slab_velocity_backgrounds_2026-12-01.md) |
| How much cavity area is hidden by gas along the line of sight? | [Reviewed results across 18 case-ages, including ambient brightening and the purity of the outlines](docs/science/four_case_midplane_slab_results_2026-11-26.md) · [Reviewed G-HI/20 pilot](docs/science/ghi20_midplane_slab_results_2026-11-25.md) |
| Did the restarts reproduce the production runs? | [High-power control checks](docs/exchange/logs/2026-11-22-entropy-restart-results.md) and [low-power controls, job accounting and replay](docs/exchange/logs/2026-11-23-low-power-entropy-results.md) |
| What is established, provisional or withdrawn? | [Claims ledger](claims/claims.yaml) and [status definitions](claims/README.md) |
| Joining or resuming the work? | [Current status](docs/exchange/current_status.md), then the [agent guide](AGENT_GUIDE.md) and [repository instructions](AGENTS.md) |
| How were the conclusions challenged? | [Second Gemini review and response](docs/science/gemini_second_review_2026-11-23.md), [first review](docs/science/gemini_review_assessment_2026-11-21.md) and [correspondence record](docs/correspondence/INDEX.md) |

The ledger and current status give the scope of each result. Dated reports
retain the evidence for earlier conclusions and withdrawals.

## The four cases

PLUTO simulations cross two atmospheres with two labelled bipolar kinetic
powers. C denotes cluster, G group, and HI/LO the higher/lower power.

| Case | Atmosphere | Labelled power | Retained energy-history snapshots |
| --- | --- | ---: | --- |
| C-HI | Cluster | 2 × 10⁴⁵ erg/s | 0–50 |
| C-LO | Cluster | 2 × 10⁴³ erg/s | 0–50 |
| G-HI | Group | 2 × 10⁴⁵ erg/s | 0–47 |
| G-LO | Group | 2 × 10⁴³ erg/s | 0–50 |

The retained histories contain **201 snapshots** at approximately 1-Myr
spacing. G-HI snapshots 48–50 are excluded because of boundary contamination;
individual aperture measurements have additional geometry and coverage flags.
The [agent guide](AGENT_GUIDE.md) describes the simulation and observation
design, conventions and exclusions.

## What the reviewed evidence shows

On 54 held-out 1-keV views, two image-only outlines each missed the 75%
lobe-area target on all 108 sides. The seed/grow rule recovered a median
23% of the projected lobe and the radial 5% rule recovered 42%. Both
returned empty outlines on all 24 initial control sides. Correcting the
images with simulated surrounding gas raised the pass counts to 6 and 13.
[Results and individual scores](docs/science/heldout_xray_results_2026-11-24.md)
<!-- claims: DET-05 -->

R100 is the spherical aperture whose radius reaches the furthest current
cell moving at least 100 km/s in three dimensions. Its budget includes
every cell inside the sphere, including slower gas, and measures the
current-minus-initial stored energy in those cells.

- At 30 Myr the native lobe's 2.5pV accounts for **47.1%, 87.1%, 40.4% and
  66.7%** of measured net injector gas energy in C-HI, C-LO, G-HI and G-LO.
  [Matched-case restatement and sensitivity](docs/science/native_delivery_restatement_2026-11-21.md)
  <!-- claims: NAT-01 NAT-07 -->
- **The enthalpy-to-stored-energy ratio varies across cases.** At 30 Myr,
  native whole-lobe 2.5pV divided by the R100 stored-energy change is
  0.5054, 0.8053, 0.4338 and 0.6545 for C-HI, C-LO, G-HI and G-LO.
  These ratios use the declared gravitational-potential convention.
  <!-- claims: NAT-07 -->
- **The energy-accounting discrepancy merits further measurement.** R100
  storage and whole-grid storage minus a mass-scaled coarse boundary estimate
  agree within 0.002837 labelled-input units at 11 geometrically eligible
  selected case/ages. Their agreement strengthens the finding of excess
  storage but does not identify numerical delivery or the source of the
  excess. BND-05 remains provisional.
  <!-- claims: BND-05 NAT-08 -->
- **Surrounding gas partly hides the cavity deficit.** In the reviewed G-HI
  20-Myr maps, ambient brightening cancels about 37–44% of the lobe's
  brightness deficit. At side-on azimuths 45° and 90°, deficit outlines close
  to the native total volume still contain about 50–60% non-lobe material
  by volume.
  Correct recovered volume can therefore conceal incorrect gas selection.
  <!-- claims: XR-03 XR-04 -->

The [reconciliation](docs/science/turn18_review_reconciliation_2026-11-11.md)
gives the definitions, exact denominators and evidence paths. It supersedes
the earlier total ambient-energy-share headline and distinguishes a
truth-assisted background diagnostic from an observer-only detector.

## Work in progress

At 50 Myr the low-power cluster stores energy equivalent to 32.4% of cumulative injector delivery outside the 300 km/s sphere and 5.0% outside the 100 km/s sphere, within the fixed inset box. The ambient shell between them holds the difference, 27.4%. In the other three runs the exterior change stays below 0.019% in magnitude at every age when the sphere fits inside the box. Four of 15 pairs of axial front samples have compressive pressure and density jumps on both sides. At low power the samples lie behind the projected lobe tip, leaving an atmospheric bow shock unresolved. The exterior-stock and ambient-partition claims are supported. At 30 Myr in G-HI, the tracer-cut ambient region gains 31.4% of delivery as thermal energy. Weighting the pressure change of all cells by their ambient fraction assigns 47.7% to ambient material. The shock selection remains provisional. [Regional energy partition](docs/science/four_case_energy_partition_2026-11-26.md) · [Exterior stocks and shell transport](docs/science/four_case_aperture_transport_2026-11-26.md) · [Front positions and jump checks](docs/science/four_case_shock_partition_2026-11-26.md)
<!-- claims: NAT-03 NAT-14 BND-17 -->

The [accounting pilots](docs/science/turn18_pilot_review_2026-11-14.md) all
completed successfully. Independent fixed-budget, flux and provenance checks
pass. At 20 Myr, the fixed interior stores 1.157066 and 1.074883 labelled-input
units in C-LO and G-HI; regional mass measurements demonstrate the potential
convention's effect on ambient shares. The first G-LO flux interval remains
too sensitive to time integration to locate the excess energy source.
<!-- claims: NAT-09 BND-06 -->

The [full C-LO accounting history](docs/science/turn18_clo_history_review_2026-11-16.md)
is now complete and independently audited. Enlarging R100 to the fixed box
does not remove the early shortfall: storage at 1 Myr is 0.922559 labelled-input
units. At 50 Myr the box stores 1.288860 units. The flux history cannot locate
the numerical source: outer-face reconstruction and time sampling change the
sign of the outside-nozzle balance. These remain provisional C-LO findings.
<!-- claims: NAT-10 BND-07 -->

All four fixed-box histories are complete. At 50 Myr G-LO stores 1.17814
times labelled input inside the box, which still encloses its traced lobe.
At 20 and 30 Myr the energy change outside the box agrees within 0.008%
between HI and LO in each atmosphere, despite their hundredfold power
difference. The [four-case comparison](docs/science/four_case_fixed_histories_2026-11-18.md)
shows where this resemblance breaks down at later ages.
<!-- claims: NAT-11 -->

All eight jobs in the original accounting batch have finished. Seven succeeded.
G-LO flux (879909) returned every requested snapshot. G-HI flux returned a
verified history through index 46 and failed at 47. At 30 Myr, all 36
reconstructions give a negative outside-nozzle energy balance in the two
high-power runs. The low-power runs admit both signs under those earlier
reconstructions. The paired restarts subsequently measured the signed
entropy contribution at 10–12 Myr in all four cases. The
[flux comparison](docs/science/four_case_flux_histories_2026-11-18.md) gives
the numerical ranges, their interpretation and the complete batch inventory.
<!-- claims: BND-08 BND-14 BND-15 -->

The [G-HI endpoint addendum](docs/science/ghi_flux_endpoint_2026-11-19.md)
extends 24 of the 36 estimates through 47 Myr. All 24 give a negative
cumulative outside-nozzle balance. The other twelve require an extrapolation
that gives negative pressure on part of the negative-z boundary.
<!-- claims: BND-08 -->

On a steady jet of known power, every nozzle measurement fell below the
29–30 Myr production estimates in C-HI, G-HI and G-LO. In C-LO the centred
reconstruction can assign six times too much kinetic power to cells
straddling the jet edge. The production excess in C-LO is within the size
of error this test can generate. [Four-case calibration and figure](docs/science/nozzle_flux_calibration_2026-11-19.md)
<!-- claims: BND-08 BND-09 -->

At every saved age after startup, the sides of the grid cells that inject the
jets carried **78–82% of the excess marked mass**. The outgoing gas carried
within 0.5% of its nominal energy per gram. Over the full available histories
the net injector supplied **16.2%, 12.3%, 15.8% and 15.1% more gas energy than
label** in C-HI, C-LO, G-HI and G-LO. Through 30 Myr even the most dilute
recorded tracer remained at least 93 kpc from a domain face in every run.

After accounting for outer-boundary transport, G-HI's whole-grid energy
source was 7.8% above label by 47 Myr. The deficit outside its injector
was about 8% of labelled input. Two
ways of measuring gravitational work on that same gas agreed to within 1.03%
of the deficit's magnitude in every matched interval and method. The
source of the imbalance can now be identified for a two-million-year window.
At 10–12 Myr the entropy update itself removed a net 9.21% of labelled input
in G-HI and 4.61% in C-HI. It added and removed energy in different cells.
Turning the update off raised lobe enthalpy at 12 Myr by 3.56% in the group
and 4.25% in the cluster, with less than 0.16% change in either volume.
In the two low-power restarts the same update added 3.88% of labelled
input in C-LO and removed 1.96% in G-LO. All four signed forecasts passed.
Turning it off raised 12-Myr lobe enthalpy by 1.46% in G-LO. The small
C-LO response changed sign with the choice of lobe edge. With the update
off, the low-power lobes still gained more enthalpy per unit delivered
than the high-power lobes in both atmospheres. The high-power production
fractions may be biased low at later ages. The paired evidence ends at
12 Myr. [Four-case comparison](docs/science/low_power_entropy_result_2026-11-23.md) · [Independent replay by tracer cut](docs/science/assets/low_power_entropy_review_2026-11-23/four_case_increments_by_cut.csv) · [Full production budgets](docs/science/production_injector_histories_2026-11-21.md)
<!-- claims: BND-08 BND-10 BND-11 BND-12 BND-13 -->
<!-- claims: BND-14 NAT-12 BND-15 NAT-13 -->

At 30 Myr the reconstructed cumulative exterior deficits in C-HI and G-HI
are 6.73% and 6.78% of delivered gas energy. C-LO and G-LO have positive
residuals of 8.74% and 1.97%. Direct measurements of the entropy update
cover 10–12 Myr. The later residuals quantify the total energy imbalance
on the calibrated method. [Annual and cumulative balances](docs/science/assets/production_entropy_review_2026-11-23/README.md)
<!-- claims: BND-16 -->

The original fluid snapshots do not record the individual energy changes
from gravity updates, pressure floors and conversion repairs.

See the [current handover](docs/exchange/current_status.md) and
[pilot repair record](docs/exchange/logs/2026-11-12-turn18-pilot-packaging-repair.md)
for execution receipts, acceptance checks and remaining work.

## Reproduce and develop

This repository owns the Python analysis scripts, tests, run specifications,
compact evidence and scientific documentation. The simulation source lives
in separate UTAS AGN `pluto`, `jet-setup` and `plutokore` repositories.

The environment requires **Python 3.12** and an adjacent `plutokore` checkout:
[pyproject.toml](pyproject.toml) resolves it as an editable dependency at
`../../git/utas-agn/plutokore`, relative to this repository. A clone of this
repository alone is therefore insufficient to install the full environment.

With that dependency available, run from the repository root:

```bash
uv sync
uv run python scripts/claims/check_claims.py
uv run pytest -q tests/test_accounting_stage.py
```

The first check validates ledger structure and pinned evidence references;
the second checks accounting-package isolation and omitted-dependency failure
modes. They do not rerun the production simulations or establish physical
energy closure. Reproduction commands for individual scientific claims are
recorded in the ledger and linked reports.

`scipy<1.14` and `sphinx<7` are intentional constraints for the upstream
verification and documentation tooling. Historical machine/toolchain setup
is recorded in [the environment notes](docs/deep_server_setup.md).

## Article, brief and agent guide

Three products draw on the same claims ledger:

- The [article draft](manuscript/text/main.md), with its
  [build workflow](manuscript/README.md).
- A [two-page brief on jet energy, power and X-ray recovery](manuscript/text/brief.md).
- The [agent guide](AGENT_GUIDE.md), covering evidence, conventions,
  failed methods, reproduction and open questions.

The working article reports native measurements and detector tests.
The draft build accepts clearly scoped provisional results. The submission
build checks every cited claim in its text and figure captions for supported
status before rendering with `makedoc`.

```bash
make manuscript-validate
make manuscript-draft
make manuscript-check
```

Set `MAKEDOC_DIR` if that engine is installed outside the Makefile's default
location. Build targets prepare review artifacts; they do not submit or
release the paper.

## Bulk data

Raw production outputs remain on kunanyi. Large regenerable maps, arrays
and archives belong outside Git, with manifests, hashes and provenance
pointers retained here. Shared project storage is
`nectar:/data/share/xray_cavities/`; see the
[review evidence manifest](docs/science/assets/turn15_review_2026-11-11/README.md)
and [reconciliation evidence manifest](docs/science/assets/turn18_reconciliation_2026-11-11/README.md)
for the relevant packages and checksums.

Some analysis scripts support `XRAY_CAVITIES_DATA=<data-root>`; the default
is the repository root. Restore the required payloads in their documented
layout. Tests listed in [tests/bulk_data_tests.txt](tests/bulk_data_tests.txt)
skip when their bulk-data sentinel is absent; that skip is not verification
of the scientific products.

Project transfers use the ignored `private_archive/incoming/` directory,
then move to their verified canonical location. Downloads is not project
storage. Publisher papers, private correspondence and student material are
excluded from publication. Public board discussions are reviewed snapshots
under [the publication policy](docs/correspondence/publication.toml).

## Licence

Code is released under the [MIT Licence](LICENSE). Project text, figures
and data are released under [CC BY-SA 4.0](LICENSE-CONTENT). Third-party
material retains its own terms; see [THIRD_PARTY.md](THIRD_PARTY.md).
