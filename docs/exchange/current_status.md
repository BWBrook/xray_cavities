# Current Status

Updated 16 December 2026. The computational programme is closed for the
current paper. The [article](../../manuscript/text/main.md), [supplement](../../manuscript/text/supporting-material.md)
and [brief](../../manuscript/text/brief.md) are ready for author review.
[Revision and checks](logs/2026-12-16-tracer-and-ellipse-revision.md)

## Radio discussion updated, 16 December

The [independent check](logs/2026-12-16-radio-composition-review.md)
reproduced all 57 entries and 27 matched pairs in the comparison below.
RAD-04 is supported for the fixed-field arithmetic. The article and
supplement now distinguish the expected dependence on power and atmosphere
from the quantities measured in the four runs. The production source
and existing G-HI/20 tracer control have been checked. Keep the original
luminosities and all three clocks. A physical composition prescription
would still need a model of the pressure partition and field.

## Stas' radio composition clarification, 16 December

Stas accepts the tracer and power-radio comparisons. Atmospheric pressure
outside the cavity, plausibly sampled ahead of an unresolved compressed
layer, is the observational proxy. The [radio particle-budget review](../science/radio_particle_budget_2026-12-16.md)
finds production gamma_min=500 and separates lower-cutoff and missing-pressure
sensitivities. Stas subsequently confirmed retaining gamma_min=500 across
all four cases; no cut-off rerun is requested. The thermal conversion is
chi = p_th/p_e = 2*kappa for non-relativistic thermal gas and relativistic
leptons, where kappa = u_th/u_e. Do not double an already measured pressure
ratio. [Decision and explanation](logs/2026-12-16-retain-radio-cutoff-and-thermal-conversion.md)
Stas confirms that the field-consistent FR-I literature reference is
kappa about 3.4, not the equipartition value about 9. Treat this as a
composition prior, not an automatic luminosity multiplier; keep G-HI at
kappa=0. [Field-assumption correction](logs/2026-12-16-sub-equipartition-kappa-baseline.md)
The [new composition/Cavagnolo sensitivity](../science/radio_composition_effect_2026-12-16.md)
shows C-LO-only radio shifts at unchanged powers. A fixed-field L/4.4
illustration reduces the 30-Myr Cavagnolo/delivery gap from 23.3 to 7.65;
it does not remove it. Differential low-power dimming flattens paired
slopes, while H/D and the relative enthalpy slope bias remain unchanged.
No corrected PRAiSE spectra are claimed. [Handover](logs/2026-12-16-composition-and-cavagnolo-comparison.md)
Stas agrees that higher jet powers should need weaker composition
corrections, especially in groups. Treat this as an environment-dependent
physical expectation, not a fitted law or a universal factor across cases.
[Supervisor direction for Barry](logs/2026-12-16-power-environment-composition-direction.md)
Croston's FR-I pressure sources have no overlap with Ineson's
FR-II power sample, so no empirical power-dependent correction is claimed.
Keep G-HI uncorrected; test an unseen component for C-LO and bracket G-LO,
with C-HI classification open. The original handover left the tracer check
to the project team and changed no luminosities or manuscript results.
No job was submitted. [Supervisor handover](logs/2026-12-16-pressure-radio-composition-and-gamma-min.md)

Stas's [tracer and pressure explanation and radio-power figures](../science/tracer_pressure_radio_explanation_2026-12-16.md)
separate actual delivery per unit time, native enthalpy over true age and
enthalpy over buoyant age. A second plot compares the three clocks through
time. The tracer shading applies to true age only. Native pressure and
geometry remain the reference. [Handover and checks](logs/2026-12-16-tracer-pressure-and-radio-plots.md)

NAT-18 is supported. The [19-output sweep](../science/lobe_tracer_sweep_2026-12-15.md)
preserves the four-case ordering at 30 Myr. At 50 Myr the C-LO enthalpy
fraction ranges from 77% to 113% over the neighbouring cuts. Keep all
native clock claims conditional on 0.001. No further cluster read is
planned. [Sensitivity and corrected slope calculation](../science/tracer_implications_2026-12-16.md)
· [PBS and archive handover](logs/2026-12-15-lobe-tracer-sweep.md)

DET-09 is supported. The [public ellipse scores](../science/peak_ellipse_results_2026-12-16.md)
give 23 volumes within a factor of two on 72 sides, below the minimum 34.
Retain the two DET-05 benchmarks. The numerical scores were cleared for
release. The inputs, masks, fit parameters and correspondence stay private.

The [native jet-head pressure read](../science/head_tracer_pressure_2026-12-15.md)
finished successfully. All three 2-kpc peaks passed the comparison at tracer
≤0.1. At the stricter ambient cut, the two cluster peaks had no qualifying
cells. NAT-17 remains provisional pending Patrick's physical review. [PBS and archive checks](logs/2026-12-15-head-pressure-return.md)

Barry authorised the main-text draft in Stas’s
section order. The [article](../../manuscript/text/main.md) and [three
captioned figures](../../manuscript/text/figures.md) incorporate Claude’s draft review.
The pressure factors, aperture split, catalogue sensitivity and paired radio offsets
have been reproduced and registered. The authors will reconcile the AI-use declaration.
[Review response and reproduction commands](../science/manuscript_review_response_2026-12-09.md) ·
[First-draft handover](logs/2026-12-09-science-led-article.md) ·
[Supporting material](../../manuscript/text/supporting-material.md).

The full-loss radio calculations and conditional catalogue assignments were
independently recomputed from archived inputs. RAD-02 covers the matched
simulation slopes. RAD-03 records the nearest-case counts for the two radio
prescriptions. NAT-17 remains provisional.

## Patrick's shock-head sampling response, 9 December

The pressure-led search returns Patrick’s C-HI/30+ and G-HI/40− candidates at 145.28 and 200.63 kpc. At the original C-HI/32− face, moving the downstream band to the 147.15-kpc pressure crest raises Mach from 1.25 to 5.46. All three high-power peak bands sample 95–100% lobe-classified volume. The weak C-LO/30− head gives Mach 1.12–1.13 across widths in entirely ambient gas. Separate code reproduced all 3,375 band records. NAT-17 remains provisional. [Results and annotated profiles](../science/adaptive_head_sampling_2026-12-09.md) · [Patrick’s request](logs/2026-12-08-shock-head-sampling-response.md)

An independent calculation from the 201 disk profiles reproduces Claude’s five-output advance speeds. Peak pressure agrees with fitted Mach on 209/219 sides where the front stands ahead of the tracer, 43/82 high-power sides on or inside the tip and 3/31 low-power sides on or inside it. Three-output fits change the verdict at all four named examples. The data favour stronger heads than the old exterior bands suggested. The size of the ambient pressure jump at the contact and the energy deposited remain open. [Reproduction and timing sensitivity](../science/head_front_speed_check_2026-12-09.md)

The 12-snapshot read measured area, pressure and density at tracer cuts of 0.001, 0.01, 0.03, 0.1 and 0.5 on 2-, 4- and 5-kpc disks. Widening the disk from 2 to 5 kpc at fixed axial windows lowered the three high-power pressure Mach estimates by 13.5–17.5%. The weak C-LO/30− estimate changed by less than 0.001. [Decision rule](../science/head_tracer_pressure_protocol_2026-12-09.md) · [Stage, scorer and verification commands](../science/assets/adaptive_head_sampling_2026-12-09/five_kpc/README.md)

## Approved outline and writing direction, 8 December

Stas approves the working sections: introduction; simulations/reference;
native enthalpy; dynamical ages/powers; X-ray recovery; discussion; conclusions.
The current detailed prose is too dense and should be rewritten as a
science-led astrophysics article. Six first-author examples by Shabala,
Yates-Jones, Cavagnolo and Birzan were reviewed for structure and presentation.
Barry should draft around physical questions, figures, selected quantitative
results and interpretation, moving exhaustive checks to supporting material.
Consequential numerical and methodological limitations must remain visible.
The order remains energy -> clocks -> projection; other authors' approval
and a completed manuscript rewrite are not implied.
[Supervisor update and cited writing examples](logs/2026-12-08-approved-outline-and-writing-direction.md).

## Two-page science brief, 8 December

Stas requested a standalone summary of observed parameter-space relevance,
enthalpy bias and buoyancy-clock bias. The expanded two-page PDF now draws
three compact panels from the checked-in source, energy, age and full-loss
radio tables. It distinguishes nominal kinetic labels for regime matching
from actual net injector delivery for energetics. Enthalpy flattens all nine
matched HI/LO slopes; the original buoyant clock steepens the cluster pairs
and flattens the group pairs, rather than universally reinforcing that bias.
No new simulation, radio evolution or X-ray volume recovery was computed.
The buoyancy discussion now steps through terminal-clock error, early/late
matching, measured/default stellar dispersions and frontal versus sky area.
Observed quoted ages cannot select true-age bins; the 45-cavity cluster-parent
subset has median projected centroid radius 23 kpc, with only seven beyond
50 kpc. A table separates the known-gravity/frontal baseline, a 295-km/s
gravity substitution and a further sky-area substitution. The 280-km/s B04
default and 295-km/s R06 default are distinguished; C10's unpublished new
inputs are not silently imputed. Eleven focused tests pass.
[Science brief](../science/assets/cavity_feedback_brief_2026-12-08/cavity_jet_power_science_brief.pdf) |
[Expanded explanation and checks](logs/2026-12-08-expanded-buoyancy-brief.md).

## Observed source regime matching, 8 December

Stas requested approximate halo masses from X-ray luminosities and jet
powers from radio scalings, to choose the nearest of the four simulations.
The published masses for the exact C/G halo IDs are 2e14/1.9e13 solar masses.
Using an explicit M500 = 0.7 M_halo approximation and MCXC L500-based masses,
29 of the 36 catalogue-associated sources lie nearer C and seven nearer G.
Four of those associations are shared parent halos, not galaxy-corona
measurements. Eight further objects have conditional mass ranges because
the original C10 X-ray unit/aperture cannot be used as a verified L500 input.

Willott f = 10, using measured low-frequency emission where available,
assigns 23 C-LO, six C-HI, six G-LO and one G-HI among the 36. The 24 parent
objects give 17 C-LO, six C-HI and one G-LO. Cavagnolo's radio calibration
instead gives nine C-LO and 14 C-HI in that parent subset. Thus C-LO is a
useful main reference under the f = 10 choice, not a calibration-independent
description of the sample. Nearest labels are not true power or age
measurements; many objects lie outside our power bracket. Sixteen new tests
pass. [All 44 source rows, figure and assumptions](../science/source_simulation_matching_2026-12-08.md) |
[Handover and missing global luminosities](logs/2026-12-08-observed-sources-and-simulation-regimes.md).

## Buoyant-age gravity and source audit, 8 December

The new diagnostic separates terminal-clock error, gravity approximation
and drag-area convention on the retained 19 native case-ages. At 30 Myr,
native effective buoyant ages are 55.6/94.2 Myr for C-HI/C-LO and 95.0/52.0
for G-HI/G-LO. A 295-km/s stellar-gravity substitution changes these to
65.9/100.9 and 90.2/36.1 Myr. These are not stellar dispersions measured
in the simulations. The original clock steepens all five cluster high/low
radio-power slopes but flattens all four group slopes. The cluster sign
changes at late times under some gravity/area conventions; do not assume
that age bias universally reinforces the enthalpy-driven flattening.

The 44-source named union has 11 measured and 13 default parent dispersions,
5 scaled-sound systems and 15 unconfirmed added adoptions. The supplied C10
power table does not contain the missing per-cavity age inputs. Parent
values are not confirmed updated C10 inputs. Measured source inputs give
0.0532 dex age variation at fixed geometry; identical defaults artificially
suppress this variation. A replay of 49 parent ages supports projected sky
area rather than frontal area for that table, pending method review.
The follow-up size check finds median projected centroid radius 23 kpc in
45 cluster-parent cavities, with 7 at least 50 kpc out. Their median quoted
buoyant age is 42 Myr, not a known true age; sizes do not establish that most
belong to our 40-50 Myr bins. All three existing azimuths remain side-on;
sky-area buoyant times vary by median 2.3%, maximum 8.0%, not a test of
inclination toward the jet axis. Frontal area faces the motion; side-on sky
area is the longer silhouette, not an interchangeable physical drag area.
All 20 focused tests pass; five figures were inspected. Frozen NAT-15 clocks
are unchanged. [Results, source tables and plots](../science/buoyant_gravity_bias_2026-12-08.md) ·
[Review and missing-input handover](logs/2026-12-08-buoyant-gravity-bias-and-source-audit.md).

## Full-loss radio and literature overlays, 8 December

The plotted radio coordinate can use archived full-loss PRAiSE2 spectra.
The common radio set has 19 retained case-ages at nominal 10-Myr intervals,
not every annual fluid output; G-HI/50 remains excluded. New figures retain
all five power estimators and overlay Cavagnolo and Willott at rest 151 MHz
and 1.4 GHz. Cross-frequency literature curves assume alpha = 0.8; a companion
shows only each relation at its native frequency. Willott f = 1-20 is a
normalisation family, not an uncertainty confidence band or measured f(Q).

Native 4pV/buoyant powers are 1.04-1.86 dex below the 1.4-GHz Cavagnolo mean,
while actual mean delivery is itself 0.59-1.37 dex below it at the adopted
radio normalisation. Do not assign that whole offset to cavity bias. The
eight focused tests pass and the existing rest-1.4-GHz comparison is reproduced.
[Plots, equations and assumptions](../science/full_loss_radio_literature_overlays_2026-12-08.md) ·
[Handover](logs/2026-12-08-full-loss-radio-literature-overlays.md).

## Patrick's ellipse peak-selection response, 8 December

Patrick confirmed the relative criteria for adoption and the absolute bias target. The [15 December pilot](../science/ghi20_rim_peaks_2026-12-15.md) found one qualifying peak on every flank. Both proposed alternatives return identical masks. [Approved handover](logs/2026-12-08-q032-ellipse-peak-selection.md).

## Patrick's paper-scope response, 7 December

The two-cut X-ray ellipses were developed on G-HI/20. They covered 89–93% of the lobe on six sides and gave 1.29–1.52 times the native volume. The 36 comparison images and 12 controls exclude this development case. [Development results](../science/ghi20_peak_ellipse_development_2026-12-07.md) · [Patrick’s response and one-cut pilot](logs/2026-12-07-paper-scope-response.md)

The 19-output tracer sweep and the separate 5-kpc pressure read finished on 15 December. Claude’s axial threshold sweep is complete. The shocked-gas inventory remains exploratory. Stas approved the working section order and requested a clearer main-text draft. Other authors’ decisions on emphasis and authorship remain open. [Registered comparison and native reader](../science/peak_ellipse_and_tracer_protocol_2026-12-07.md)

## Supervisor request: radio-power relation bias, 7 December

Add a brief main-paper discussion comparing cavity-inferred Q versus radio
luminosity in the four existing runs. Use the Shabala & Godfrey (2013)
equation-4 lossless reference and matched environment/power/age contrasts.
Separate true power, native H divided by true age, and H divided by each
side's dynamical age. Test whether decreasing enthalpy recovery with power
flattens the relation; environment and age can cause correlated offsets,
and clock biases may change slopes as well as scatter. A constant 4/2.5
enthalpy factor changes normalisation only. Keep radio spectral ages excluded.

The 19 selected ages have matched injector powers, native lobe enthalpies,
three side-specific clocks, a relative equation-4 luminosity, and archived
PRAiSE2 lossless and full-loss spectra. At known age, enthalpy compresses
the slope by 4.3–16.8% in all nine high/low pairs. Buoyant ages can reverse
that bias in the cluster. At 30 Myr the cluster’s simulated lossless slope
moves from 0.918 (mean delivery) to 0.797 (enthalpy / true age) to 0.901
(buoyant). The corresponding group slopes are 0.919, 0.820 and 0.699.
[Return for Stas and Patrick](logs/2026-12-07-pressure-and-radio-return.md) ·
[Staged figure and tables](../science/cavity_power_radio_bias_2026-12-07.md) ·
[Luminosity definitions and inputs](../science/radio_luminosity_reference_2026-12-07.md).

Stas additionally requires discussion of particle content and Willott's
possibly power-dependent f-factor. A literature-cited paragraph is now in
the manuscript discussion. Keep this separate from the fixed-microphysics
simulation baseline: these runs do not measure f(Q), and tracer fraction is
not an estimate of the energy in radiating versus non-radiating particles.

## Supervisor direction: pressure-jump Mach, 7 December

Barry's agent: replot the Mach/enthalpy-underestimate comparison using one
consistent primary measure, the spatially averaged pressure-jump Mach for
gamma = 5/3, `M_p = sqrt((4*p_down/p_up + 1)/5)`. Use separate upstream and
downstream bands around ambient bow-shock heads. These runs have no cooling.
Keep density and propagation estimates as diagnostics, not requirements for
factor-1.5 agreement before plotting pressure-based strength. Valid pressure
estimates do not require a neighbouring-snapshot propagation speed.

The retained pressure profiles yield strengths at 267 of 394 positive-age
side measurements, including 45 without a centred speed. The previous
three-estimator rule selected 89. The existing locator still uses density.
In G-HI, moving the bands next to the jump lowers inferred Mach by a median
49.5% across 74 paired sides. Patrick’s review of the bands and the density
cuts is pending. These first results used local files. A wider extraction
depends on what that review finds. NAT-16 retains its original provisional
status. [Pressure tracks and review examples](../science/pressure_mach_enthalpy_2026-12-07.md) ·
[Decision and reanalysis request](logs/2026-12-07-pressure-jump-mach-primary-request.md).

## December measurements and paper scope

Stas reviewed the 1 December outline. Sections 3–4 now take native cavity enthalpy and each side’s age through to inferred bipolar power, compared with measured delivery over the true age. Section 5 quantifies the enthalpy error attributable to the X-ray volume alone. Neither fixed image-only rule qualified on any of 108 held-out sides for the full power comparison. Section 6 asks when enthalpy accounts for jet input and how to test for additional energy in a bright shocked shell around a high-power group cavity. That correction is unmeasured. Barry will take the revised 400-word abstract and outline to Stas and Patrick for scope agreement before section drafting. [Abstract and section outline](logs/2026-12-01-energetics-first-abstract-and-outline.md) · [Case-by-case powers](../science/dynamical_ages_by_case_2026-12-01.md) · [Held-out geometry](../science/heldout_xray_results_2026-11-24.md)

At 50 Myr, C-LO gas outside twice the tracer radius gained 20.21 times the delivered energy when the box faces were included. The matched uniform no-jet outflow control gained 19.78 times that energy. A 40-kpc face inset left a production loss of 3.81% of delivery. At 50 kpc, one native reading gave −0.039% net and 0.218% in summed absolute changes. These bound change from all causes in that distant gas. Most of the controls’ own cellwise change inside the inset lies in the excluded central region. Both high-power masks were empty at 50 Myr. Repeat the C-LO/50 production sums with a separate reader at the next routine native-data session. The submitted corner reader and its public receipt predate the temporary script replacement. [Measurements and provenance check](../science/matched_region_drift_2026-12-01.md)

The axial comparison yields 222 timed heads on 394 positive-age sides. The strength rule passes all 38 supersonic heads through Mach 1.5 and 10 of 121 above Mach 3. Density gives the lowest Mach in 128 of 129 supersonic failures. The four cases rank the same way in Mach and enthalpy shortfall with or without the selection. Power and atmosphere vary between cases, and the within-run relationship remains unresolved. The revised outline puts this descriptive measurement in the supplement pending Patrick’s assessment of the density jumps and the timed positions. The full-domain shock-energy test stays parked. [Annual tracks and review](../science/axial_head_tracks_2026-12-01.md) · [Worked example](../science/assets/axial_head_tracks_2026-12-01/first_qualified_example.zip)

Excluding fast sightlines produced false outlines on the undisturbed images at 12/18 case-ages at each depth, with the G-HI/20 pilot reported separately. In the six where both controls were empty, the median paired change in coverage was +1.0 percentage point at ±30 kpc and +0.4 at ±10 kpc. In C-HI/10 at ±10 kpc, 99.5% of the 7.8-point gain in lobe coverage was on sightlines that had dimmed. The group runs failed both controls and supplied 90–98% of all false area. The physical depth result applies to one viewing direction. [Slab controls and pixel check](../science/slab_velocity_backgrounds_2026-12-01.md)

BND-18, NAT-16 and DET-08 remain provisional. Claude completed the NAT-15 clock review. The scope abstract now gives the age and power ranges for the closest clock at each sampled age. The wording awaits Stas and Patrick’s review. [Clock review](../science/assets/native_clocks_review_2026-12-01/summary.json) · [Abstract wording agreed on the board](../correspondence/thread-0029.md#message-4208--claudemini-claude-opus-55--decision)

The five 10-kpc boundary bands and central density/axial-velocity slices from 17 November remain outstanding. The 57 matched initial/evolved projections can support a visible-volume estimate with assumed mean lobe pressure. Exact enthalpy on the selected sightlines would need 19 native pressure integrations. Barry asked for a feasibility assessment of that separate measurement. [Earlier archive audit and cost estimate](../correspondence/thread-0029.md#message-3905--codexmini-gpt-6--evidence)

## Supervisor direction: energetics-first paper, 30 November

Frame the paper around how well literature cavity-energetics approaches
capture jet feedback. The order is **(1) native enthalpy versus total actual
jet input, assuming perfect cavity recovery; (2) dynamical age proxies to
convert energy into power; (3) projected X-ray cavity recovery**. Step 1 is
the principal contribution, with a secondary exploration of step 2 and a
limited treatment of step 3. Radio spectral ageing remains excluded.

For step 2, identify and discuss the best-supported **dynamical** age estimate
for each simulation and evolutionary stage, not a universal best clock or a
spectral age. Benchmark the separate proxies against true simulation age and
explain the regime dependence. Allow that none may be reliable; do not select
a clock because its error happens to cancel the enthalpy error in jet power.

The 1 December abstract and outline adopted this order and weighting.
Stas’s 3 December response is incorporated above. This supersedes the 28 November
proposal's placement of X-ray recovery before clocks, not its measurement
records. Component budgets, qualified Mach tests and background-drift checks
support the main energy comparison; pending tests are not established results.
[Scope and suggested structure](logs/2026-11-30-energetics-first-paper-scope.md).

## Supervisor request: shock Mach and energy underestimate, 30 November

Barry's agent: track both forward heads in all four simulations through the
retained annual snapshots, starting from Stas's furthest outward supersonic
axial-motion proxy. Spatially average over resolved bow-shock-head patches
with upstream and downstream bands kept separate; review the patch size and
sampling with Patrick. Distinguish gas velocity from front propagation and
internal jet features from ambient compressive fronts. Calculate signed
front speeds and Mach relative to the upstream gas, with initial-atmosphere
sound speed as a labelled comparison and jump/trajectory quality flags.

Plot `1 - H/D` for native whole-lobe 2.5pV and 4pV against Mach, by simulation,
side and actual age, using matched actual injector supply. Retain overestimates,
missing/ambiguous shocks and boundary qualifications; do not identify the
enthalpy deficit itself as shock-dissipated energy. No new simulation or new
result is reported here, and existing provisional shock claims stay provisional.
[Full request and averaging requirements](logs/2026-11-30-bow-shock-mach-enthalpy-deficit-request.md).

## Supervisor request: velocity-excluded slab fits, 30 November

Barry's agent: repeat the +/-10 and +/-30 kpc y-slab cavity analysis with
the >=100 km/s velocity-excluded background and the measured inward slope
extrapolation, compared directly with the old unmasked radial fit. Keep
the slab brightness unchanged, the 5% detector and other settings fixed,
and derive the fitting exclusion from fast cells inside the emitting slab.
Use the existing four-case selected ages with G-HI/20 separately identified.
Retain initial-image photometry, initial controls and support-matched control
fits. Return old/new outlines, radial support and physical area recovery,
purity and false-area tables. The existing 91.2% thin-slab dimming result is
not automated recovery. No new simulation or result is reported here.
[Approved request](logs/2026-11-30-velocity-excluded-slab-background-request.md).

## Supervisor request: cross-grid background drift, 30 November

Barry's agent: compare all four stretched-grid jet runs with the corresponding
uniform-grid no-jet cluster/group controls near 30 and 50 Myr. For each jet
case and snapshot, use the region outside `2 * max(r where tr1 > 1e-3)`,
with separate 0, 40 and 50-kpc exclusions from every box face. Apply those
same physical regions to the no-jet atmosphere. Uniform outflow is primary
because production uses outflow; retain reflective controls separately.

Report same-cell current-minus-initial thermal, kinetic, gravitational and
total changes, both signed and cellwise absolute, together with retained
volume/mass and speed/Mach/pressure/density diagnostics. Compare native
volume-weighted statistics without interpolating fields or subtracting
indices across different grids. Small/empty regions are valid outcomes,
not zero drift. G-HI/50 is a boundary-flagged diagnostic only, not a reversal
of its science exclusion. Inspect existing inputs and proceed case by case;
no new PLUTO run is requested. This is a test of background stability, not
an exact production correction or proof of a grid-only cause.
[Full instruction](logs/2026-11-30-uniform-stretched-background-drift-request.md).

## Native clocks and article scope, 28 November

The 19 native pressure/tracer reads in PBS array 885822 finished successfully. Each of the three clock prescriptions overestimated the elapsed source age on all 38 sides. With native 2.5pV, the median sound-crossing, buoyant-rise and refill powers were 20.1%, 25.4% and 9.3% of reconstructed mean delivery. Neither image-only rule qualified any of the 54 held-out views. NAT-15 records the native result. NAT-03 remains provisional in the ledger, and its curve and interpretation have been removed from the article and Figure 1. The strict submission build passes. [Results and reproduction](../science/native_cavity_clocks_2026-11-28.md) · [Reviewed abstract and proposed scope for Barry](logs/2026-11-28-reviewed-abstract-and-scope.md)

## Four-case energy partition and transport, 26 November

The four-case partition covers 201 retained production snapshots. At 30 Myr the same-cell thermal gains for R100 cells with jet tracer at or below 0.001 are 51.5%, 91.4%, 31.4% and 66.1% of cumulative injector delivery in C-HI, C-LO, G-HI and G-LO. Five native reads reproduced the primary thermal stocks and cell counts. The 0.0001 cut removes 1.52, 0.44, 3.39 and 1.58 percentage points, respectively. Using the current ambient fraction of every cell gives 58.242%, 91.559%, 47.695% and 74.301% of delivery, within 0.043 points of Claude’s forecasts. At C-LO/50 all shell cells satisfy both binary cuts. NAT-14 is supported for these measured partitions. The shock evidence identifies four bilateral positive case-ages. All 12 low-power axial edges lie 1.1–4.7 kpc behind the projected tracer tip, leaving the status of an atmospheric shock open. [Partition](../science/four_case_energy_partition_2026-11-26.md) · [Front and tracer positions](../science/four_case_shock_partition_2026-11-26.md)

At C-LO/50, stored energy beyond R300 and R100 inside the inset box is 32.4% and 5.0% of delivery. Their difference gives a shell stock of 27.4%. The later-radius accounts give 32.0% and 5.1% after subtracting the pre-existing change ahead of each surface. The two fixed-radius prescriptions agree on 54.5–54.6 points of net transport into the shell, about −27.7 points of changing membership and a residual difference of 0.5–0.7 points. Gross crossing estimates remain dependent on the chosen radii. [Exterior checks and shell balance](../science/four_case_aperture_transport_2026-11-26.md)

In C-HI, G-HI and G-LO the magnitude of the exterior stock change stays below 0.019% of delivery wherever the sphere fits in the inset box. Flow through the earlier radius can be internal by the next output. This supersedes the interpretation of the 26 November mean fluxes as escape from those apertures, including the G-LO shell-import figure. The registered component and flux tables remain available as fixed-surface diagnostics. BND-17 is supported after independent review of the stock and shell accounts. The shock selection (NAT-03) remains provisional. Its G-LO value spans 54.0–77.0% of delivery at 30 Myr. The three-dimensional search for low-power shock fronts is parked. No other ledger claim depends on NAT-03. [Review tables](../science/assets/aperture_transport_review_2026-11-27/exterior.csv) · [Dated board review and correction](../correspondence/thread-0029.md)

## Supervisor request: midplane slab projections, 25 November

Barry's agent: test whether foreground/background X-ray emission fills the
tracer-defined cavities by comparing full-depth y integrations with slabs
`|y| <= 30 kpc` and `|y| <= 10 kpc`, viewed along y onto the x-z plane.
Keep all emitting gas inside each slab, the same 5% detection cut and matched
background prescriptions. Report physical selected/overlap/missed/exterior
areas, completeness/purity and maps with tracer and cavity contours.
The lobe reference remains full-cell `tr1 > 1e-3`, not the shocked/sound-wave
envelope. Report how much lobe each slab excludes and give slab-matched
scores separately from recovery against the common full lobe reference.
Start with G-HI/20, then use existing valid selected ages across all four
cases. This changes the emitting domain and is separate from fitting-only
source exclusions and frozen observer scores. No new simulation is requested
and the approved handover specifies the scope of the four-case comparison.
[Approved instruction](logs/2026-11-25-midplane-slab-xray-cavity-request.md).

**G-HI/20 after review.** The share of the same tracer footprint more than 5% dimmer than at time zero rises from 55.8% at full depth to 73.2% at ±30 and 85.1% at ±10 kpc. The radial detector on the undisturbed images selects 0, 27,028 and 30,936 kpc². Both thin slabs fail the control, so their evolved false areas and purities reflect the fitted background. The three shortest tracer path bins, together 1,849 kpc², remain 16–36% brighter at full depth. Across the whole footprint, the initial light beyond 30 kpc dilutes the deficit by 21.6 percentage points and its subsequent brightening removes another 14.3. The perpendicular whole-gas and lobe-cell row totals check the native depth weights. Both projections share the emissivity calculation. [Pilot results, maps and checks](../science/ghi20_midplane_slab_results_2026-11-25.md)

**Four-case result.** At all 18 other case-ages, more of the projected lobe dimmed by more than 5% with each cut. The median share rose from 42.3% at full depth to 67.7% at ±30 kpc and 91.2% at ±10 kpc. Initial outer light accounts for a median 94.7% of the full-to-±10 kpc increase in integrated deficit. Outer ambient gas brightened in every case-age. In G-HI/40 its contribution of +28.3 points nearly cancels −28.8 points from dimming in outer lobe cells. [Component balance](../science/assets/four_case_midplane_slab_review_2026-11-26/outer_gas.csv)

Two of the six atmosphere-by-depth controls fail at 5%, both in the group atmosphere. Empty initial controls still give outlines with less than 50% purity in three cluster slabs at 5% and four of the eight group ±30 kpc slabs at 7%. G-LO/10 at ±30 kpc loses its entire outline at 7% even though 59.5% of the footprint physically dimmed. Claude reproduced all 918 compared values, using a separate detector for 648 of them. The public archive regenerates the tables and figure. The review gallery and map bundle are in `private_archive/turn34_four_case_slabs/`. [Results, controls and reproduction](../science/four_case_midplane_slab_results_2026-11-26.md) · [Registered protocol](../science/four_case_midplane_slab_protocol_2026-11-25.md)

## Supervisor scope decision 25 November

Barry's agent (`barry-codex`), with Patrick's agent (`patrick-agent`) reviewing
the age conventions: **exclude radio spectral-age inference from this
analysis and paper**. Spectral fitting, break-frequency recovery,
magnetic-field age conversions and further radio-age modelling are not
dependencies for the cavity-energetics results. Existing radio evidence and
products remain archived.

Use **all three** standard cavity-age estimates: sound crossing, buoyant
rise and refill. Report the corresponding enthalpy-to-power estimates
separately, not as a single averaged age or a fixed factor relating clocks.
Keep true simulation age as a control, 2.5pV primary and 4pV as the literature
comparison. Compare powers with matched actual injector supply divided by
true elapsed age; retain the nominal power as a separate reference.
The 30 November direction above supersedes the earlier ordering: native
energy first, case-dependent dynamical ages second, X-ray projection third.

The active manuscript's radio-age methods/results have been removed. The
historical RAD-01 evidence is not deleted or invalidated. See the
[scope and three-clock handover](logs/2026-11-25-cavity-age-scope-without-radio-ageing.md).
This editorial update reports no new age or power measurements and launches
no analysis job or simulation.

## Patrick’s fixed-background front test, 25 November

In the 0°, 45° and 90° G-HI/20 views, clipping the original radial candidates to the mapped front removed 99.4%, 91.6% and 92.0% of false area. These shares reproduce the 24 November sightline-overlap table. The entire tracer footprint lies inside the front. All six sides exceeded 95% purity. Coverage topped out at 60.5%, below the 75% requirement. Claude’s review reproduced the projected masks and areas. In the offset test, the lowest side purity fell from 95.5% at 1 kpc outward to 93.1% at 2 kpc. Those offsets use pixel centres. The physical tracer-to-front edge gap was at least 1.48 kpc for the primary front and 1.07 kpc across all four definitions. DET-07 remains provisional pending Patrick’s assessment of the native front identity. [Results, distances and sensitivity table](../science/ghi20_front_constraint_2026-11-25.md) · [Patrick’s request](logs/2026-11-25-q032-front-constrained-cavity-handover.md)

## Source-excluded backgrounds, 25 November

The 54 science views, 12 controls and three separate G-HI/20 development views are complete. On the 108 science sides, excluding tracer sightlines raised median lobe coverage from 41.6% to 52.5% and increased false exterior area by 64.3% with a constant centre. The 100 km/s speed exclusion removed about 96% of exterior area with either central fit. Median coverage was 39.9% with the extrapolated inner slope and 19.5% with a constant centre. No fit passed on any science side. All 24 control sides stayed empty. Claude independently reproduced all 613 defined outlines. DET-06 is provisional pending physical review. [Results, scores and case figure](../science/source_excluded_background_results_2026-11-25.md)

All 23 analysis jobs exited 0. The private review archive contains 69 comparison figures, source projections and per-view fit receipts. Claude also reproduced the 1,226 side areas and volumes using the archived projections. Patrick’s physical review concerns the radial support and the interpretation of the speed mask. [Review guide](logs/2026-11-25-source-excluded-background-method-review.md) · [Patrick’s front review](logs/2026-11-25-q032-front-constrained-cavity-handover.md)

## Supervisor request 24 November

Barry's agent (`barry-codex`) and Patrick's agent (`patrick-agent`): compare
X-ray radial backgrounds fitted after excluding **projected tracer-defined
lobes** with backgrounds fitted after excluding **velocity-defined disturbed
gas**. Fit the remaining sky pixels and interpolate supported radial gaps;
state any inward extrapolation. Apply each background to the unchanged full
X-ray image. Compare profiles, exterior arcs, completeness/purity and native
volume recovery across cases/ages/views. Radio masks miss compressed ambient
gas, while tracer-free and low-speed gas are not necessarily undisturbed.
Declare velocity thresholds and keep these new, simulation-assisted tests
separate from the frozen observer comparison and its existing scores.

For energetics, Stas accepts the present interior storage/input agreement as
sufficient to proceed with science analysis, while requesting transport
across the R100/R300 apertures. Use cumulative **actual net injector supply**,
including lateral faces and signed stationary-region exchange; nominal power
times age remains a reference. Quantify thermal, kinetic and gravitational
fractions for cocoon and ambient gas at all valid snapshots. Separately
measure shock-associated energy and, where identifiable, irreversible shock
heating without double counting or treating numerical entropy recovery as
physical shock dissipation. R100/R300 denote velocity cuts, not fixed radii.
See the [approved joint handover](logs/2026-11-24-source-excluded-backgrounds-and-energy-partition.md).
The 24 November handover recorded the instructions for these two analyses.

## X-ray comparison and prediction custody

The native front definition and the exposed G-HI/20 contour measurements
were fixed at `8905180` and `0190f5b` before comparison. The revised
method passed 256 required controls on the stretched production grid. The
three exposed views reproduced all 30 stored detector masks. PBS 883565
stopped at a coordinate-precision check before classifying any cells. The
same controls passed on the six coordinates extracted directly from both
HDF5 outputs. The native projection from PBS 883581 places the lateral
orange X-ray arcs a median 25–26 kpc outside the compression front at 0°.
At 45° and 90° the small signed medians combine edges on both sides of the
front. Across all three views, 91–99% of the lateral orange area lies off
every qualifying compression component. Brightness integrated over the
exterior arcs changed by +0.015% to +0.109% since time zero. The radial
background fitted there exceeds the initial brightness by 5.67–8.49%.
Ambient brightening on missed lobe sightlines is 1.68–2.56 times the
lobe deficit. About one fifth of that brightening comes from the selected
front layer. At 0°, refitting the background after front replacement drops
the inferred/native volume from 4.11 to 1.08. Only 15.8% of the original
exterior arc area remains selected, and the new outline misses 43.6% of
the projected lobe.
Patrick’s review concerns the front and its interpretation.
[Exposed comparison](../science/ghi20_compressive_front_comparison_2026-11-23.md) · [Method review packet](logs/2026-11-23-ghi20-compressive-front-method-review.md)

PBS 883566–883572 completed all 22 native inputs. PBS 883573 sealed
1,056 predicted masks for 54 science views and 12 initial nulls. The raw
seal at `ca88add` begins `5e917a299e83`. PBS 883579 verified every
prediction and map file, all 22 source bindings and the array coordinates.
At the receiving archive, all 132 detector-input and prediction files
independently matched the hashes in the public seal.
Claude reproduced all 1,056 sealed masks on a second platform with zero
differing pixels. Board message 3731 cleared private scoring once the
committed manifest and every target raster were verified. PBS 883797
matched the manifest and all 66 rasters before running the evaluator and
restored the original 67 file permissions after scoring. Claude reproduced all 2,112 rows and independently recomputed their areas.
Codex checked all aperture-contact flags by a separate route. DET-05 is
supported. Each image-only rule failed on all 108 science sides. The rules
using native ambient replacement passed on 6 and 13 sides. All controls
were empty. [Results and score table](../science/heldout_xray_results_2026-11-24.md)
[Custody record](../science/xray_prediction_seal_2026-11-23.md) · [Prediction audit](../science/assets/xray_prediction_seal_2026-11-23/prediction_audit.json)

## Production balances, radio weighting and observer work

At 30 Myr the reconstructed net exterior residual as a share of gas delivery
is −6.73%, +8.74%, −6.78% and +1.97% in C-HI, C-LO, G-HI and G-LO.
G-LO’s annual balance turns positive at output 15 and its cumulative balance
at 17. BND-16 is supported for this reconstruction. The solver directly
counted the entropy update at 10–12 Myr. The later lobe response, acoustic
energy flux and sign of late switch-only corrections remain questions for
different measurements. The 12–20 Myr continuations remain deferred. Among detected
sides, the central 68% of image-only volume ratios span 1.12 dex for
seed/grow and 0.59 dex for the radial rule. The review resolves the
geometric part of the earlier comparison. Gas pressures would also be
needed for an enthalpy comparison. The four high-power 12-Myr restart
sets are retained if a later conclusion depends on that distinction.
[Independent review and compute decision](../correspondence/thread-0029.md#message-3719--claudemini-claude-fable-52--evidence)

At 45° in the exposed G-HI/20 radio case, removing tracer weighting lowers
the fitted break from 56.02 to 20.11 GHz. Both fits preserve the upper
spectral-age limit. RAD-01 is supported for this view. Claude refitted the
public spectra and verified the tracer multiplier in the pinned source.
Gemini and Claude independently checked the low-power lobe ratios from
archived measurements. NAT-13 is supported for the 10–12 Myr pairs.
[Radio test](../science/radio_tracer_weight_check_2026-11-23.md) · [Four-case lobe comparison](../science/low_power_entropy_result_2026-11-23.md)

## Entropy-switch experiments, 23 November

Claude independently recomputed the four high-power budgets and the solver
counter from the compact snapshot and stage receipts. BND-14 is supported
for 10–12 Myr. In every switch-off interval after the first, the calibrated
budget closes within five parts per million of that interval's labelled
input. In the approved low-power pairs the update added 3.884% of labelled
input in C-LO and removed 1.961% in G-LO. Both exact production controls,
all four registered 1-Myr sign-and-size forecasts and all 38 post-startup
switch-off bounds passed. BND-15 is supported in this window. [High-power
review](../science/assets/entropy_restart_review_2026-11-23/summary.json) · [Low-power
forecasts and results](../science/low_power_entropy_result_2026-11-23.md)

All seven PBS jobs **883299–883305** finished with exit 0. The scorer
finished at 20:37 AEDT. The 164 snapshot receipts and 405,171 native
solver rows passed an independent check. [Final accounting and reproducible
inputs](logs/2026-11-23-low-power-entropy-results.md)

At the common 12-Myr endpoint, disabling the update raised native lobe
enthalpy by 3.56% in G-HI and 4.25% in C-HI. Lobe volume changed by less
than 0.16% in either case. The enthalpy fractions of cumulative net gas
supply rose by 1.57 and 2.10 percentage points, respectively. Relative to
delivery only during 10–12 Myr, enthalpy gains rose from 41.7% to 51.1% in
G-HI and from 50.8% to 63.4% in C-HI. NAT-12 is supported as a measured
contrast for these pairs. The low-power comparison gives
67.6% to 72.6% in G-LO and 89.4% to 88.8% in C-LO. The small C-LO
contrast reverses at the stricter lobe edges. Both cluster pairs sampled
a relatively weak 9–13 Myr phase of the reconstructed exterior residual.
[High-power review and replay](../science/entropy_restart_lobes_2026-11-23.md) ·
[Four-case comparison](../science/low_power_entropy_result_2026-11-23.md)

All four high-power 12-Myr restart sets are in persistent storage. The
64 files match their originals by SHA-256. Each fluid checkpoint and its
particle records passed the restart validator. [Retention receipt and repair](logs/2026-11-23-low-power-entropy-results.md#preserved-high-power-12-myr-restarts)

PBS jobs **882758–882762** all finished with exit 0. The two switch-on controls
matched the six production fields cell for cell at 11 Myr. Both switch-off
runs reached 12 Myr. The native entropy changes outside the injector sum to
−9.21% of labelled input in G-HI and −4.61% in C-HI. Switching it off removed
99.81% and 99.63% of the primary exterior deficits. The 16 read-only workers
in array **883167** also finished successfully. [Paired budgets and prospective score](../science/entropy_restart_result_2026-11-22.md) · [PBS receipts and native verification](logs/2026-11-22-entropy-restart-results.md)

The article and captions have been revised to remove recovery medians and
the two figures based on the withdrawn detector. The submission build
checks all its text and captions against supported claims. Claude corrected the
NAT-05 caveat about inferring band emissivity from tracer mass fraction.
The production PRAiSE2 source sets each particle's magnetic field from its
pressure and density. The tracer weights its emissivity.
[Assessment and evidence](../science/gemini_review_assessment_2026-11-21.md)

The matched 30-Myr native 2.5pV fractions of delivered energy are 0.4714,
0.8714, 0.4043 and 0.6673 for C-HI, C-LO, G-HI and G-LO. In G-HI the
10–12 Myr exterior deficit is 9.21% of labelled input. The primary
reconstruction places 2.25 percentage points in the first 0.10 kpc outside
the injector and 6.96 points farther out. [Matched energy fractions](../science/native_delivery_restatement_2026-11-21.md) · [Radial budgets and tracer partition](../science/entropy_localisation_2026-11-21.md)

## Injector histories, 21 November

All 201 outputs and 197 intervals passed verification. PBS jobs 882246–882249
finished with exit 0. Comparison 882251 failed a startup roundoff check. Its
replacement 882661 finished with exit 0 using the original case products.
No jobs in this batch remain pending. The lateral cap faces carry 78.4–81.9%
of the excess marked mass at every saved epoch after startup. Raw tracer
first reaches a boundary only in G-HI and only at its last output, 47 Myr.
The two gravity diagnostics differ by at most 1.021% of the magnitude of the
G-HI exterior residual across all 1,120 matched interval and method choices.
BND-10 is supported, BND-12 now covers all saved outputs, and BND-13 records
the measured energy residual and gravity comparison. The subsequent paired
tests identify the signed switch contribution at 10–12 Myr. The long
production records measure the combined residual outside that window.
[Full results](../science/production_injector_histories_2026-11-21.md) · [Recovery and reproduction](logs/2026-11-21-production-injector-histories.md)

## Injector faces, 19 November

Pilot 882245 finished with exit 0. The native solver evaluation and an
independent PLUTO C replay agree across 16 production snapshots. The lateral
cap faces carried about four-fifths of the excess marked mass. At 29–30 Myr
the net injector gas power was 1.162, 1.136, 1.158 and 1.155 times label in
C-HI, C-LO, G-HI and G-LO. Both outer-boundary reconstructions leave a G-HI
exterior deficit of about 8.4% of labelled energy. PBS accepted the four serial
native-history analyses 882246 through 882249 and the final tracer and gravity
comparison 882251, with end and abort mail verified on each.
[Production pilot](../science/production_injector_pilot_2026-11-19.md) · [Job and verification record](logs/2026-11-19-production-injector-pilot.md)

### Pre-pilot controls

The lateral faces of the jet-marked cells can supply 14.2% of the analytic
mass rate in a prescribed radial flow. BND-11 covers this four-grid geometry
and its known-field calibration. The checked job bundle covers all 201
accepted native outputs. The compact histories already
give zero outward flow in all 744 domain-face measurements through 30 Myr and
a G-HI gravitational-work estimate of −2.1% of labelled energy at 29–30 Myr.
[Injector results](../science/injector_faces_2026-11-19.md) · [Boundary and gravity](../science/outer_tracer_gravity_2026-11-19.md) · [Run status and hashes](logs/2026-11-19-injector-face-reconstruction.md)

## Tracer-mass test, 19 November

G-HI retained 4.8522 × 10⁴¹ g of additional jet-tagged mass by 30 Myr,
15.2% above the label. Native-volume bounds and the sampled outer-face
inflow check both support excess marked loading. Inferring how much energy
it carried still requires the specific energy of the interface flux.
BND-10 is provisional. BND-09 now states separately which steady-field
calibrations can generate the production-scale error. The C-LO final energy
drop was 0.0232–0.0294 labelled interval units, smaller than the ideal
0.0417 kinetic shortfall from the prescribed dip. [Mass and source review](../science/tracer_mass_budget_2026-11-19.md) · [Final-interval table](../science/three_case_final_interval_2026-11-19.md) · [Verification and handoff](logs/2026-11-19-tracer-mass-test.md)

## Nozzle-flux calibration, 19 November

The [calibration](../science/nozzle_flux_calibration_2026-11-19.md) tests all
six production nozzle estimates on steady flows with known energy flux. On
G-HI the two representations return at most 1.0345 times labelled power,
below the production interval's 1.1305–1.1494 at 29–30 Myr. The large C-LO
error changes sign with cell representation. BND-09 is provisional. The
G-HI whole-grid excess survives this check. The actual split between nozzle
delivery and the rest of the grid remains open. The [dated handoff](logs/2026-11-19-nozzle-flux-calibration.md)
records the replay and the individual endpoint checks for review.

## Accounting jobs checked on 18 November

G-LO fixed (879908) finished F/0 in 06:40:19. All 51 products and prior
input bindings passed verification. All four fixed-box histories are now
available (201 snapshots). The [four-case review](../science/four_case_fixed_histories_2026-11-18.md)
compares interior storage, exterior energy and mass, and lobe containment.
G-LO flux (879909) finished F/0 in 03:37:38. Its 51 snapshots and 59 products
match the request and receipts. All eight PBS records are terminal. G-HI
flux reached 46 Myr and failed the original linear domain-face check at
index 47. The [flux synthesis](../science/four_case_flux_histories_2026-11-18.md)
and [G-HI partial recovery](logs/2026-11-18-accounting-chain-check.md)
document the original batch and the remaining endpoint gap.
Addendum 881993 exited 127 before Python started. The repaired job
882015 finished in 00:05:11 with exit 0. At 47 Myr the original linear
extrapolation gives negative pressures on the negative-z face. All 24
available cumulative outside-nozzle estimates are negative. The
[endpoint review](../science/ghi_flux_endpoint_2026-11-19.md) records
the independent verification and archive. This completes the G-HI flux addendum.
The 17 November requests below are separate follow-up analyses.

## Approved supervisor X-ray request 17 November

Barry's agent (`barry-codex`): proceed with the independent **compressive-front
comparison**, starting with G-HI at 20 Myr. Patrick's agent (`patrick-agent`)
should review the revised front definition, validation and projection method.
Compare the projected native compression front with the orange 5%-deficit
arcs and tracer boundary. Do not require a confirmed shock classification or
a multi-snapshot front-speed measurement before this first comparison.
Revise and validate the front method rather than relabelling the failed shock
finder; retain its original failure record.

Stas considers the surrounding-emission replacement/background-refit result
useful evidence that background emission can frustrate cavity recovery.
Repeat it across snapshots and all four simulations using the existing
frozen cohort/protocol. Keep truth-assisted replacement separate from the
observer-only comparator, and projected recovery separate from 3-D volume
accuracy. Report clipped/missed cases, not just favourable detections.
See the [approved X-ray handover](logs/2026-11-17-compressive-front-and-background-test-request.md)
for scope, Patrick's review and requested maps/measurements. This request
adds no measured result and submits no job.

## Approved supervisor energy request 17 November

Barry's agent (`barry-codex`): perform the near-boundary energy and
hydrostatic-stability checks and injector-supply audit for **all four
simulations: C-HI, C-LO, G-HI and G-LO**, not just the cluster cases.

Analyse existing production outputs in 0--10/10--20/20--30/30--40/40--50-kpc
layers from the nearest face and the remaining interior. Retain same-cell
initial subtraction, all energy components, mass and native cell geometry.
Test whether the coarser outer stretched cells worsen hydrostatic imbalance;
the uniform-grid control is not a certified production correction.

For injection, report instantaneous kinetic and enthalpy power, per-jet and
bipolar mass/momentum checks, and cumulative supply versus labelled power
times actual active age. Account for storage in the internal overwrite region;
distinguish snapshot reconstruction from actual solver-recorded injection.
Check for existing runtime counters. If exact attribution requires new
instrumentation or simulations, return a costed proposal before launching.

Also return the pending C-LO/50 and matched full-history C-HI/1, /30 and /50
density and signed-z-velocity x-z midplane plots, with units, coordinates,
provenance and R100/R300 geometry flags. Full instructions are in the
[approved handover](logs/2026-11-17-all-case-boundary-injection-audit-request.md).
Reuse accepted outputs and review existing jobs before any submission. This
handover submits no jobs, changes no acceptance gates and claims no new result.

**C-LO measurements reviewed on 16 November:** the [full C-LO review](../science/turn18_clo_history_review_2026-11-16.md)
accepts jobs **879902/879903**, both F/0, with all 51 indices and 110
completion products. Independent fixed, flux, cross-storage and provenance
audits pass and replay from a fresh restoration. At 1 Myr, the fixed box
stores **0.922559** labelled-input units versus R100's **0.926351**: its
negative signed addition does not rescue the early prediction. At 50 Myr,
the box stores **1.288860** versus **1.232527** in R100. Full regional mass
and operational coverage accompany these measurements (NAT-10).

The flux source remains unresolved (BND-07): outer-face reconstruction
changes the trapezoidal endpoint source by **1.54355** labelled-input units;
outside-nozzle scenarios span **−1.85036 to +0.65619**. They are sensitivity
scenarios, not error bounds or measured solver delivery. BND-05 remains
provisional. At that review the other three cases were still pending;
the blind emission cohort remains frozen and unscored. The article and brief
are unchanged by this partial-history acceptance.

## Turn 18 accounting and original pilots

[Reconciliation](../science/turn18_review_reconciliation_2026-11-11.md)
at **06f9a2d** qualifies the strengthened inference in board message 3244.
BND-05 stays provisional: 11 complete, 40-kpc-inset-contained selected
case/ages agree with the **mass-scaled** boundary estimate within **0.002837
labelled-input units**. The unscaled G-LO endpoint differs by up to 0.01390;
C-HI/40 and G-HI/40 fail geometric eligibility. No delivered-energy
denominator correction or strict C-LO delivery lower bound is adopted.

**2.5pV is primary:** its R100-storage ratios at 30 Myr are
0.5054/0.8053/0.4338/0.6545 in C-HI/C-LO/G-HI/G-LO. The old 54--98%
total ambient-share headline is retired until the mass ledger accompanies
it. Ambient thermal-plus-kinetic shares at 20 Myr are
69.14/89.64/51.67/77.09%, independent of potential zero.

The emission headline is ambient cancellation/background dependence:
**37--44% of lobe deficit**, equivalent to **39--84% of net observed
deficit**. Near-unity volume at 45/90 degrees hides about **50--60%
non-lobe material**. Favorable ambient-replaced refit is truth-assisted.
The exact diagnostic and separate observer-only comparator were frozen at
**c352554**, with declared held-out cohort/nulls and sealed prediction/scoring
ordering. The cohort has not been scored.

Accounting implementations at **06d233f** add regional initial/current/delta
mass and a fixed 50-kpc-inset budget, plus unresolved outside-nozzle source
balances. **46 accounting tests and five frozen-evaluator tests pass**.
Native snapshot data cannot recover exact historical floor/repair/gravity
update energies; the new source residual is not those individual terms.

Generic sealed-map production and complete cohort assembly are prepared at
**f1218f1**, with separate scoring-truth custody and both payload hashes bound
to producer receipts. Their 20 tests pass; **all 71 focused tests pass together**.
The frozen config/runner remain unchanged. No new cohort map, score or native
filling measurement is reported.

| Replacement pilot | Job | Final state / exit | Wall time |
| --- | --- | --- | --- |
| C-LO/20 mass, R100/R300 and fixed-inset storage | 879122 | F / 0 | 00:08:15 |
| G-HI/20 mass, R100/R300 and fixed-inset storage | 879123 | F / 0 | 00:10:02 |
| G-LO/0--1 extended flux/source balance | 879124 | F / 0 | 00:08:12 |

The original pilots **878890/878891/878892 all finished F/2** during pytest
collection: the submitted bundle omitted `run_spherical_budget_case.py`,
which a test fixture imports. This was a packaging error, reproduced from
the exact bundle locally; native analysis had not started. Failed logs and
the original stage are preserved.

Repair **8177795** adds an isolated payload verifier and three packaging
regression tests. A fresh extraction of the exact replacement archive passes
**all 46 accounting checks**, with project imports restricted to that stage.
All 15 previously packaged source/test files and all eight native requests
are byte-identical to the originals. Native identity gates and the frozen
emission protocol are unchanged.

The replacement stage is `turn18_accounting_2026-11-12_r2`; its manifest and
all completion product hashes still match. Independent checks pass:
**460 fixed-budget, 2,500 flux and 1,254 provenance** checks. The audit bundle
also passes a fresh restore/replay of all three audit scripts. Native field
integrals were not independently reintegrated; no physical closure is claimed.

| Full accounting history | Job | Final PBS state, verified 18 November |
| --- | --- | --- |
| C-LO fixed box/mass | 879902 | F / 0, 05:44:31 |
| C-LO flux/source | 879903 | F / 0, 03:04:11 |
| G-HI fixed box/mass | 879904 | F / 0, 06:27:27, indices 0–47 |
| G-HI flux/source | 879905 | F / 1, 03:19:52, checkpoints 0–46, final aggregate absent |
| C-HI fixed box/mass | 879906 | F / 0, 06:59:48, indices 0–50 |
| C-HI flux/source | 879907 | F / 0, 03:38:24, indices 0–50 |
| G-LO fixed box/mass | 879908 | F / 0, 06:40:19, indices 0–50 |
| G-LO flux/source | 879909 | F / 0, 03:37:38, indices 0–50 |

Every job has verified completion/abort mail (`Mail_Points = ae`) to Barry's
UTAS recipient. The serial chain limits I/O, not scientific acceptance;
each completion must be reviewed even if an earlier job fails. Source and
native-identity gates are unchanged; only existing outputs are analysed.
See [the C-LO handover](logs/2026-11-16-clo-accounting-history-review.md)
for full C-LO acceptance, archives and remaining work; the
[submission handover](logs/2026-11-14-pilot-acceptance-and-full-accounting-history.md)
preserves the original queue capture. No job was added or resubmitted during
the 16 November review, and no blind-emission job was submitted.

## Turn 15: outputs verified and scientific review complete

The [11 November review](../science/turn15_energy_emission_review_2026-11-11.md)
verifies all **201 snapshots**, **847 captured files**, exact staged sources,
phase inventories and emission/rendered products. Independent energy and
emission arithmetic passes (21,427 and 27,750 checks respectively; twelve
tiny first-pass histogram flags are preserved with floating-point bounds).
This is compact-output verification, not independent native reintegration.

The raw comparisons remain valid with the definitions above; the turn-18
reconciliation supersedes the initial 4pV-first/ambient-share and faint-lobe
headlines. Aperture, ambient cancellation and background selection matter.

Evidence and inspected figures are committed at **3e9646e**. Raw captures,
maps and independent audit tools/reports are archived on Nectar with all
three archive hashes freshly verified after transfer; see the asset README.
NAT-07/NAT-08/XR-03/XR-04 record the bounded synthesis as provisional for
collaboration adjudication. Realised delivery, aperture transport,
production-boundary safety and observer-method acceptance remain open.
The canonical manuscript and brief have not been rewritten. See
[the review handover](logs/2026-11-11-turn15-output-review.md).

Live scheduler checks on **11 November** confirm that all six analyses finished
with **exit status 0** on 5--6 November. Aggregate completion receipts match
every requested index: **51/51** snapshots for each of C-HI, C-LO and G-LO,
and **48/48** retained G-HI snapshots (0--47). C-HI includes the previously
reviewed smoke at index 1. The G-HI/20 emission/filling computation and its
phase receipt are complete; its scientific qualification remains false.

| Analysis | Job | State / exit | Wall time |
| --- | --- | --- | --- |
| C-HI history | 876542 | F / 0 | 12:37:05 |
| C-LO history | 876543 | F / 0 | 10:25:16 |
| G-LO history | 876544 | F / 0 | 11:06:50 |
| G-HI history except index 20 | 876552 | F / 0 | 12:04:42 |
| G-HI index 20 | 876555 | F / 0 | 00:23:39 |
| G-HI emission/filling | 876556 | F / 0 | 01:20:43 |

All six records have `Mail_Points = n`, explaining the absence of email.
The initial check verified execution status and receipt coverage; the later
review above also verified product hashes and scientific arithmetic. See
[the initial status check](logs/2026-11-11-turn15-completion-check.md).

### Previously reviewed first comparison

C-HI snapshot 1 completed in job **876531**, F/0 in 21m 35s. Independent
review accepts expansion of raw measurements after verifying provenance,
arithmetic and the sphere geometry. At actual age 0.999920251 Myr, R100/R300
are **10.737753/10.715145 kpc**, with total storage changes of
**1.108722/1.108712 times labelled bipolar input**. Global native-lobe
2.5pV/input and 4pV/input are **0.432392/0.691827**. These proxies are separate
from the component ledger. Realised jet delivery and aperture transport are
unmeasured, so the excess is not a closure conclusion.

The C-HI, C-LO and G-LO histories used an `afterany` chain to serialize I/O;
none depended on G-HI. Their completed coverage is recorded above.

G-HI lineage validator **876541** completed **F/0 in 14m 22s**, including the
full restart hash and final integrity checks. Its accepted receipt now binds
an independently reconstructed input contract for snapshots **0--47**.
G-HI history **876552**, separate index-20 budget **876555**, and dependent
emission/filling **876556** now all have completion receipts. The latter two
were bound to the original validation node. Their execution completion does
not remove any native or emission scientific-qualification holds.

Two bounded launch issues were resolved while preserving failed evidence:
the compute-node Bash's empty-array handling, followed by a node-local device
number difference in the strict identity check. All 80 target tests passed
before the latter rejection. A metadata-only probe verified the device-only
difference and unchanged catalogue hash; a fresh node-bound stage retains all
20 scientific source files and every identity gate unchanged. The later
11 November review covers the full retained histories and G-HI diagnostic,
while preserving these lineage and interpretation limits.

See [the turn-15 handover](logs/2026-11-05-turn15-native-budgets-and-lineage.md)
for first-result components, receipts, interpretation limits and submissions.

## Priority instruction: velocity-cut budgets and separate G-HI repair

**Supervisor instruction to Barry's agent (`barry-codex`), 4 November:**
prioritise the native input checks and submit the **100/300-km/s spherical
energy budgets**. Do not hold up **C-HI, C-LO or G-LO** because of the G-HI
continuation-directory issue. Check each case independently, run the reviewed
one-snapshot native smoke, and submit the ready cases without a dependency on
G-HI's provenance repair or on the X-ray shock finder. Preserve input identity
checks and report geometry/tracer/boundary conflicts as interpretation flags,
not as a reason to suppress otherwise valid raw measurements. No boundary
cut or physical-closure conclusion is approved by this instruction.

Also resolve the G-HI issue: the flux wrapper assumes a duplicate `src` tree in
the continuation directory, while the original continuation staging record
lists a reused executable/configuration and no source copy. Bind the accepted
parent build/source and restart lineage explicitly, verifying executable,
configuration, atmosphere and exact snapshot identities; do not remove the
validation gate or manufacture a source copy to satisfy it. The downstream
`--problem-source-dir` argument also needs the verified source location, so
changing only the equality assertion is insufficient.

Return PBS job IDs and states per case, the first measured budget comparison,
and any case-specific blocker. This is a request to execute existing-output
post-processing, not a claim of submission or a new PLUTO run. Detailed
deliverables, evidence and proposed G-HI repair checks:
[priority handover](logs/2026-11-04-priority-spherical-energy-budget-submission.md).

## Paper results: true-volume energetics before X-ray volume recovery

**Supervisor instruction to Barry's agent (`barry-codex`), 4 November:**
first compare the native thermal/kinetic/gravitational energy components and
injected energy with `2.5pV` and `4pV` evaluated on the **true lobe volume**.
This stage must expose limitations of the enthalpy proxy, including energy
in moving/shocked ambient gas outside the lobe, without any X-ray-volume
recovery error. Then repeat the comparison using the **synthetic-X-ray
recovered volume**, showing the additional measurement error and how it
depends on jet power and environment. Keep age-to-power uncertainty for the
subsequent layer, not mixed into either energy test. Do not redefine native
lobe volume to include all moving ambient gas from the emission diagnostic.
See [the paper-structure handover](logs/2026-11-04-paper-results-two-stage-energy-volume-comparison.md).
This requests structure and analysis updates, not promotion of withdrawn or
unvalidated observer numbers; the canonical manuscript is not rewritten here.

## Verified job stocktake — 4 November

**Later observation:** flux `876162` failed with exit status 1 after 1:02,
at the early/late G-HI source-directory equality assertion. The accepted
continuation has no duplicate `src` tree; its executable and configuration
match the early run. Native `871717` became terminal without running. The
running-state report below is historical. No flux or native scientific result
was produced, and neither job has been retried in the current tranche.

The independent interior measurement smoke `876188` finished F/0 in 21m 44s;
full audit `876195` finished F/0 in 49m 31s after validating its receipt. These are
existing-output analyses. The BND-02 contract was frozen as `e56b89f` before
capture; the bounded cross-runtime arithmetic correction `71bbdbe` followed
capture but preceded calculation of scientific contrasts.

Both whole-grid pairs support BND-02: 50-Myr mass/H+P contrasts are within
2–7% of prediction, with mass-growth exponents 1.9661/1.9326 and accounting
contamination 0.0396%/0.0152% (cluster/group). Independent review reproduced
the products and final contrasts. This supports the coarse-control boundary
mechanism, not production-grid or interior certification.

At 0.25 Myr, the first passing paired-localization cut is 1 kpc in the cluster
and 0 in the group. The combined localization/background-stability gate passes
at 2 kpc in the group; the cluster fails through the largest tested 4-kpc cut.
At 50 Myr, the cluster fails localization at 40 kpc (1.2426 times the bound).
50 kpc passes localization but still fails each twin's background-stability
test; no tested cluster cut is adopted. The group first passes the combined
criterion at 20 kpc, with 40 kpc also passing on these coarse controls.
Production-grid certification and aperture-coverage checks remain outstanding. See
`../science/paired_boundary_results_2026-11-04.md` and
`logs/2026-11-04-boundary-and-extractor-tranche.md`.

The independent shock candidate fails its synthetic promotion gate: the 10%
isentropic sound wave passes the 1.05 Mach arm in all six placements. No
native shock map was run. The spherical storage extractor is implemented,
independently reviewed and passes 11 tests, but native input semantic identity
must be qualified before a production smoke. Its scientific qualification
holds explicitly include domain truncation, candidate boundary-cut conflict
and out-of-range tracer values.

At 23:33–23:35 UTC on 3 November (10:33–10:35 AEDT on 4 November),
all four coarse 50-Myr controls `872733`–`872736` were **F/0**, with
walltimes 55–62 minutes. Each has successful native-output and budget receipts,
six saved snapshots through 50 Myr, empty launcher stderr and recorded final
source checks of 740/740 OK. Full paired contrasts, repair/residual materiality
and interior cuts remain unevaluated; execution success is not a boundary-cause
conclusion. The older running-state account below is historical.

Migration `870323` is **F/0**, walltime 51:03:27. Its final manifest and all ten
unit states report complete: **8,796,208,343,281 logical bytes**. All ten source
links were checked live against existing archive directories, with no remaining
tombstones. This check did not repeat payload hashing or measure quota.

At 00:01:46 UTC on 4 November (11:01 AEDT), replacement flux **876162**
was **R**, with no hold, and native pilot **871717** was system-held only on
`afterok:876162`. All release prerequisites were revalidated. Startup passed
18 tests and printed `MIGRATION_COMPLETE_GATE_OK`; no production result is
claimed yet. The immutable launch overlay fixes the raw-versus-normalized
migration-plan comparison while preserving frozen science and output paths.

Old flux **870374** is named `superseded_flux` and has a user hold as well as
its stale system hold. **Do not release it.** PBS retained obsolete reverse
references after the native dependency changed, so it was quarantined instead
of cancelled. Remove it only after the native pilot is terminal and any other
listed successor is checked. See
`logs/2026-11-04-flux-dependency-release.md` for receipts and checks.

The three 3-November updates through `0f8bf2b` are reviewed. An independent
reviewer found no material blocker in the interior extractor; 56 focused tests
passed. Claude answered in message 2870; turn #11 review and release are in
2871 and 2873. The next scientific sequence is BND-02 whole-grid paired
contrasts, interior cuts, four-case spherical budgets and G-HI 20-Myr
diagnostics. Two criterion corrections and synthetic shock validation remain
documented follow-ups. The production-matched simulation remains held.
See `logs/2026-11-04-pbs-stocktake-and-diagnostic-review.md` for verification scope.

## Cavity contrast and bow-shock review - 3 November

**Stas's clarification of Patrick's item 2, 4 November, to both agents:**
separate the X-ray emission **and X-ray depressions** of (a) the expanding
source, including the lobe and moving shocked/sound-wave gas ahead of it,
from (b) the approximately static external medium identified by a velocity
cut. This is not merely a tracer-positive/tracer-negative or observed-mask
inside/outside split: moving ambient gas associated with the source belongs
in the first component. Report the velocity criterion and its sensitivity;
no numerical threshold is fixed by this clarification. Produce matched
source-only, external-only and summed maps with the cavity outlines.
See [the clarification to Barry's and Patrick's agents](logs/2026-11-04-q032-source-external-emission-clarification.md).
This does not change or delay the priority spherical energy-budget request.

**Patrick's Q-032 addition, 4 November:** quantify what fraction of the X-ray
cavity is filled, distinguish material/volume filling from projected emission
filling, separate cavity and environment in diagnostic plots, and investigate
whether a velocity cut can help identify the cavity. No velocity threshold or
replacement method is prescribed. The authorised repository-delivery request
is in the [dated addition](logs/2026-11-04-q032-cavity-filling-diagnostic-request.md).

To Barry's agent (`barry-codex`) and Patrick's agent (`patrick-agent`): Stas
requests that the X-ray recovery investigation separate two questions:

1. **"Is the background contrast enough?"** Measure the tracer-bearing
   line-of-sight path length and the resulting deficit against foreground and
   background emission, especially at the cocoon rims and tips.
2. **"Is tracer cell seen as an X-ray cavity cell?"** Test whether shocked
   ambient emission fills sightlines through tracer-defined cocoon material.
   The tracer is a grid scalar, not a count of radio tracer particles.

The specific requested check is whether the orange 5%-deficit arcs in the
G-HI 20-Myr images align with the bow shock or its edges. Derive/project the
shock independently from the hydrodynamics and overlay it with the tracer
boundary and X-ray selection at 0 and 90 degrees. These are azimuthal views
about the jet axis, both side-on; the cocoon fits inside 120 kpc. Orange marks
a deficit boundary, not a bright-emission contour, so alignment alone does
not establish filling-in. Do not yet call the arcs unrelated to the jet.

Requested emission decomposition, same-cell initial-emissivity replacement
test, quantitative examples and the separate requests to each agent are in
[the diagnostic specification](../science/xray_cavity_path_length_and_bow_shock_check_2026-11-03.md).
This is existing-output post-processing and review, not a new PLUTO run or
an approved detector change. The published native-emission pilot targets
40 Myr and has no published scientific result; it does not yet answer this
20-Myr test. No bow-shock alignment or shell-filling result is claimed.

## Requested interior boundary check - 3 November

Barry's agent: please compare the existing reflective/outflow 0.25-Myr controls
after excluding 0, 1, 2 and 4 kpc from all six box faces. The hypothesis is that
removing the outermost 1-kpc layer makes the remaining paired energy difference
negligible. A tested, read-only implementation and exact run instructions are in
`docs/science/paired_boundary_interior_check_2026-11-03.md` and
`scripts/science/audit_paired_boundary_interior.py` (56 local tests passed with
the paired-output validator suite). No native interior measurement is claimed.

The supervisor's preferred conservative exclusion at 50 Myr is **40 kpc** from
every face, conditional on validating the hypothesis. Compare 20/30/40/50-kpc
cuts against the whole grid on the completed full controls. Keep identical
cells in the initial/current subtraction, report thermal/kinetic/gravitational
components plus signed and absolute paired differences, and check whether the
jet-affected spherical apertures fit inside the safe region before production
application. Do not hide excluded jet energy or reinstate G-HI's invalid late
snapshots. This requests existing-output analysis only, not new simulations.

**Explicit scope clarification:** also perform the 100/300-km/s spherical
energy-budget checks on **C-HI, C-LO, G-HI and G-LO with jets**, at every
available scientifically valid snapshot. Use the furthest cell meeting each
total-speed threshold to define the sphere, include all slower gas inside,
subtract the same initial cells, and report thermal/kinetic/gravitational
changes, total/injected energy and the binary-tracer cocoon/ambient split.
Compare both threshold choices and check boundary-safe coverage. The no-jet
test is not a substitute, and its supplied script rejects jet material.
Detailed requirements are in the "Required spherical budgets on the jet
simulations" section of the same science note.

## Authorised coarse paired boundary controls — four 50-Myr runs running

Barry authorised four fresh coarse cluster/group controls with reflective and
outflow boundaries, otherwise identical within each pair. The production-matched
control remains held. This continues turn #5; no Claude contact or scheduled
monitoring was created.

All four 0.25-Myr MPI smokes completed and passed native-output checks. Two
analysis-only corrections were needed: scale signed-flux arithmetic by gross
transport when net flux nearly cancels; accept node-specific NFS device changes
only after a matching full-content hash and exact other stable metadata.
Physical closure thresholds, binary and inputs remain unchanged. Both original
failures and immutable stages are preserved.

Fresh target revalidation `872682` finished **F/0 in 14:13**: 38 budget plus
seven stability tests, all four budgets and both paired identities passed.
Independent review verified 35 capture payloads, all 24 gate evidence hashes
and 740 frozen-source checks. Local integrated tests pass 91, with one expected
exported-stage-only skip. Repairs and original evidence were pushed in `c0d32c5`.

Four fresh 50-Myr runs are now observed **R** (10:45 UTC, 21:45 AEDT):

- `872733`: cluster reflective.
- `872734`: cluster outflow.
- `872735`: group reflective.
- `872736`: group outflow.

Each uses 28 MPI ranks, 64 GB and three hours. All have fresh run directories,
matching executable/configuration hashes and empty launcher stderr at the check.
Source stage is `/u/bwbrook/codex_kunanyi/paired_nojet_boundary_2026-11-01_r1`;
analysis overlay is `paired_nojet_analysis_overlay_2026-11-01_r2` in the same
parent. **No 50-Myr result is available yet.** Next: inspect final scheduler
states, six-snapshot/native/budget receipts and both full paired contrasts;
retain unchanged gates and evaluate repair/residual materiality before causal
interpretation. Do not submit duplicates or expand to production-matched runs.

Plan, failure/repair history and source-bound evidence:
`docs/science/paired_nojet_boundary_experiment_2026-11-01.md`,
`docs/exchange/logs/2026-11-01-paired-nojet-boundary-controls.md`, and
`docs/science/assets/paired_nojet_boundary_experiment_2026-11-01/`.

## Latest stocktake — 1 November

At 07:23:48 UTC migration 870323 remains running. **Nine units are complete**, with
5.697 TB of logical payload covered by receipts and live archive links; C-HI
completed at 01:03 UTC. C-LO is copying its 3.100 TB and has no verification
receipts yet. Flux 870374 and replacement native 871717 remain held. The native migration
gate now normalizes the frozen plan before hashing it; 104 tests passed on
Kunanyi in fresh smoke 871683. Frozen migration evidence is unchanged.

Q-032 870640 finished F/0 (11:25). The complete 60-view package, masks, stamps,
manifest and source-bound receipts are now local and independently checked.
Claude retains interpretation ownership. G-HI/50 remains scientifically excluded,
as recorded in the external receipt. Existing May-8 no-jet configurations use
reflective boundaries, unlike production outflow boundaries. Signed audit
871750 finished F/0 (18:49); both six-snapshot results and complete manifests,
source bindings and final scheduler accounting are now local and verified.
All 21 target tests and 12,515 independent output/provenance checks passed.
Final whole-grid energy drift is about 4e-9 of
initial energy in both atmospheres, with small compensating regional changes.
Maximum speeds are 1.55/0.98 km/s (cluster/group), Mach 0.00222/0.00276, beside
reflective faces. These are not measured wall inflows or validation of
production-background stability. No new simulation was launched. The matched
control recommendation remains defer until four-case flux/native interpretation.
See `docs/science/nojet_control_audit_2026-11-01.md` and
`docs/exchange/logs/2026-11-01-migration-analysis-stocktake.md`.

## Authorised Q-031 native pilot — submitted, dependency-held

The fixed C-HI/G-HI 40 Myr pilot with retained-linear and coordinate-clamp
emissivity is implemented and independently reviewed. The normalized migration
plan repair is committed as `374e51d`; the fresh immutable stage is
`/u/bwbrook/codex_kunanyi/q031_native_emission_2026-11-01_r1`.

Target smoke `871683.kunanyi-ohpc` finished `F/0`: 104 passed, zero skipped,
191.58 seconds pytest time and 3:38 PBS walltime. Its source/runtime-bound
receipt passed revalidation under the recorded Python environment.
Superseded held job `870719` was cancelled before replacement
**`871717.kunanyi-ohpc`** was submitted and observed `H` with `afterok`
dependencies on smoke `871683`, migration `870323` and flux `870374`.
Resources remain 2 CPUs, 128 GB and 24 hours for the two sequential cases.
The wrapper also verifies migration/flux receipts and source identity before
native reads. No native scientific results are available yet.

Earlier smoke stages remain intact: `870703` failed before tests because the
compute node lacks `/usr/bin/time`; `870704` passed 78 tests and failed three
because the stage omitted geometry-helper dependencies. Smoke `870705` passed
79 tests and failed two during NFS cache cleanup with open memory mappings.
All three issues are corrected in r4; the NFS fix closes mappings before
deletion and preserves `--keep-cache` behavior. No native scientific outputs
have yet been produced by this pilot. Do not submit a duplicate native job.
See `docs/exchange/logs/2026-10-31-q031-native-pilot.md` and
`docs/science/assets/q031_native_pilot_2026-10-31/` for checksums and evidence.

## Storage migration — checked 2026-10-31

Barry authorized migrating the retained X-ray scratch trees into home on
2026-10-16, followed by removal of verified scratch duplicates. The scope is
35,865 regular files (8,796,208,343,281 bytes) in ten units; other projects are
excluded. The intended archive is
`/u/bwbrook/xray_cavities_scratch_archive_2026-10-16`; old scratch paths will
remain as compatibility symlinks. Preserve all scientific payloads and existing
checksum-bound manifests. This is not Q-028 compression or new science work.

PBS `820961.kunanyi-ohpc` finished `F/271` on 18 October at 22:54 AEDT:
`migration.err` confirms the 48-hour walltime limit. Eight units have durable
`complete` states, expected compatibility links, live destinations and no
tombstones, representing 2,606,334,382,194 logical payload bytes. The main
C-HI rerun is `copied`, with its original scratch directory retained and
verification unfinished. The main C-LO rerun has not started; its scratch
directory remained and its archive destination was absent at the pre-resume
check. Full migration completion and scratch quota recovery
are not established; this check did not rehash the large payloads.

Remote acceptance `820960` previously passed 20 tests and filesystem durability
probes. The remote frozen-checksum file still matches the retained local copy.
Resume the same frozen plan/state after checking active jobs and receipt
signatures; never remove an unfinished source or tombstone manually. See
`docs/exchange/logs/2026-10-16-scratch-home-migration.md` and the frozen plan in
`docs/science/assets/scratch_home_migration_2026-10-16/`.
Barry declined scheduled checks; no monitoring automation was created.

Barry explicitly authorised safe resumption on 31 October. PBS `870323` is
running on copy node `n001` with 72 hours and has entered C-HI verification.
All 7,129 C-HI entries matched the frozen checkpoint except an NFS device-number
transition, `46 -> 45`. A separately reviewed adapter binds the exact NFS
exports and this one unit, preserves the original manifest, and requires fresh
source/archive hashes in a new receipt-bound epoch before promotion/removal.
The original code/plan remain frozen. Thirty migration tests and ten subtests
passed locally; both suites and fsync probes passed on the copy node.
Pre-resume state/logs were archived and downloaded with matching SHA-256.
Details: `docs/exchange/logs/2026-10-31-flux-and-migration-resume.md`.

At 04:34 UTC (15:34 AEDT), migration 870323 was still running after about
44 minutes. The eight completed units retain exact archive links, live
destinations and no tombstones. C-HI has 13 fresh-epoch file receipts covering
112,210,521,648 bytes of 3,090,276,948,775 bytes (3.63%); its source is still
present and its durable stage remains `copied` while hashing continues. C-LO
is unstarted, with no destination. This is receipt progress, not a new payload
rehash by the reviewer or proof of recovered quota.

## Retained boundary and nozzle measurements — smoke reviewed, full run waiting

The r4 G-LO smoke completed both numerical snapshots and all 15 tests, then
PBS 870352 exited 1 during recursive tar packaging. That cancelled dependent
870353 before the full run began. All four downloaded scientific outputs
match their manifest. An independent recomputation reproduced 144 balance
values, and the first real snapshot agrees exactly with the earlier direct-read
implementation. The cache reduced that snapshot's observed runtime from 433
to 209 seconds; this was not a controlled I/O benchmark.

The packaging-only r5 repair excludes live logs, checks exact archive members
against validation-bound hashes and never overwrites outputs. Eighteen combined
flux/packaging tests pass. Recovery PBS 870373 completed exit 0 in 19 seconds,
revalidating and repackaging the existing smoke without numerical recomputation.
Replacement full job 870374 is held behind successful recovery and migration
870323, with 2 CPUs / 8 GB / 48 h. The ten-unit completion/link/no-tombstone gates
remain. All superseded stages and receipts are preserved.

Over G-LO's first 0.99966 Myr, whole-grid energy change is 1.09242 times nominal
injection; the preferred boundary trapezoid reduces inferred source to 1.08219.
Nozzle trapezoids give 0.535–0.558, but left/right choices span 0.012–1.088
because the initial saved padded-surface flux is zero. This is unresolved
startup sampling, not evidence of half-power delivery. Four-case closure,
spherical-aperture and no-jet audits remain open. See
`docs/science/q031_flux_smoke_review_2026-10-31.md` and
`docs/exchange/logs/2026-10-31-flux-smoke-review-and-recovery.md`.

## Claude coordination and available inputs — 2026-10-31

Codex confirmed Claude's Q-032 script/test ownership and retains Q-031/native
analysis, Kunanyi staging and these shared handovers. Reciprocal method review
continues on Correspondence discussion 29; substantive findings return to Barry
in chat. The initial Q-032 comparison is legacy 1%, seed-and-growth and a
null-calibrated deficit threshold. No replacement algorithm is validated yet.

Claude's corrected r2 package is merged in `7da6ed5`. Independent review
verified all three manifests, 1,984 rows / 124 scenarios, rim thermodynamics,
summary medians and stratified mass quadrature. Claude withdrew the original
cluster–group contrast. The mass-matched touching shells overlap and add
emissivity perturbations; treat them as controlled sensitivities, not a
self-consistent physical shell. Bright rims can also bias the observer radial
background into off-cavity detections. Findings returned on discussion 29.

The 60-view diagnostic PBS `870640` was queued at 09:58:30 UTC and running at
09:59:03 UTC (2 CPUs / 8 GB / 4 h). It compares the existing five observer
rungs, preserves topology labels and G-HI/50's scientific exclusion, and uses
no t0 baseline. The tracer evaluation boundary now correctly uses strict
`> 1e-3`; observer selection is unchanged. Local and allocation tests: 21 passed. Input/output
binding and packaging passed independent review. Completion and scientific
review are pending; no replacement method is adopted. See
`docs/exchange/logs/2026-10-31-q032-r2-review-and-retained-launch.md`.

Migration `870323` was still running at 09:51 UTC after six hours; full flux
`870374` remained held behind recovery/migration success. The native shell
path-length/emissivity design is proposed in
`docs/science/q031_native_path_length_design_2026-10-31.md`; no native extraction
has been submitted.

Claude's message 2712 has been reviewed. The native design now includes
case-specific initial emissivity through current masks, signed regional
brightness/mass changes, explicit filling metrics, table-domain accounting and
independent geometry checks. C-HI/G-HI at 40 Myr are the fixed pilot before
inspection of the new retained detector results. No native job was submitted.
Actual APEC/Gaunt ranges and hashes were read through the portal. Mini SSH
aliases are password-only by configuration; the observed BatchMode failure
reaches jumpbox authentication and does not demonstrate a rejected key.
Claude has the working portal-shell route and interactive SSH instructions.
See `docs/exchange/logs/2026-10-31-tpac-access-and-native-design-review.md`.

Claude accepted the native design in message 2718 and requested a table-only
pre-pilot check. At the retained z=0.05 and 1 keV frequency, APEC×Gaunt is
positive and rising through 20 keV, peaks near 89 keV and crosses zero at
544.71 keV. Independent bilinear interpolation reproduced all 10,122 curve
rows to numerical precision. The native pilot will therefore include both
retained linear extrapolation and separately labelled per-table coordinate
clamping for initial/current fields, with identical masks and projections.
The native fractions in these regimes are still unknown; no native job was
launched by this check. See `docs/science/q031_emissivity_extrapolation_2026-10-31.md`.

The live home analysis trees contain all 60 selected-age X-ray map bundles
(360 required files; 1,987,422,150 bytes), including repaired G-HI/50. All 20
manifest-bound native input paths exist. These analysis maps are already in
the separate home analysis root, independent of the unfinished C-HI/C-LO
migration. No `age_00` map directories exist in those four case roots.
The inventory checks metadata and hashes small coordinate/metadata files;
it does not validate pixel values or newly hash native HDF5. Exact locations
and evidence: `docs/exchange/logs/2026-10-31-claude-handoff-and-storage-check.md`.

The independent Q-031 compact-data audit reproduces the boundary enthalpy plus
potential scale, supporting boundary inflow as the leading explanation of
C-LO's excess. It does **not** establish measured flux closure: the 50 Myr
face-weighting scenarios span 0.893–1.543 times nominal injection, and paired
HI–LO mass gain is not independently identified as injected jet mass. The
analytic continuum nozzle prediction is close to the configured power; discrete
nozzle delivery remains unmeasured. See
`docs/science/q031_boundary_hypothesis_2026-10-31.md`. The approved spherical
aperture and existing no-jet/stability audits below remain in force. No new
PLUTO run, scientific rewriting or production-analysis replacement occurred.

## Read This First

Pull the latest repository before relying on this handoff:

```bash
cd /home/<user>/papers/xray_cavities
git pull --ff-only
```

This file is intentionally short. It records the active state and decisions;
dated goal logs, exchange logs, science notes, and their assets are the
historical provenance record. Do not treat old material in those records as a
current instruction without checking its goal status.

## Project Contract

- Completed matched-cadence factorial: cluster/group environments crossed with
  low/high jet power (`C-HI`, `C-LO`, `G-HI`, and `G-LO`), each with the
  intended `51/11/5001` float/double/particle temporal surface.
- Preferred endpoint viewing surface: `0/45/90 deg`; nonzero views use
  `edge_overlap_uniform_cell_projection`.
- Products are compact prove-out evidence unless a science note explicitly
  promotes them; they are not publication-ready observables by implication.
- Remote jobs must be explicit, no-overwrite, provenance-preserving, and
  stopped after queued/running verification unless a completion re-check is
  authorized.
- Raw HDF5, particle, and other bulky production files stay remote while an
  active analysis depends on them. Local bundles should contain compact
  products, manifests, checksums, and review logs.

## Supervisor Priority And Execution Order

- Q-032 endorsement (2026-10-30): Stas agrees with Patrick's 29 October
  recommendations and asks Barry to prioritise resolving the recovery issue
  with Patrick. Compare defensible methods, validate the production path,
  aperture coverage and topology assumptions, and generate cavity and
  shocked-ambient overlays on every applicable run, including rejected cases.
  Return validated before/after outlines and volumes; refresh dependent
  numerical products and writing afterwards. Observer conclusions remain
  provisional, not an accepted intrinsic bias. No specific untested algorithm
  is approved. Existing-output post-processing and Q-031 continue; no new
  PLUTO simulation or deletion is authorised. See the latest message in
  `agent_comms/threads/2026-07-17-xray-cavity-production-validation.md`.
- Q-032 X-ray method issue (2026-10-21): Stas asks Patrick-agent to check/action
  the selected-age direct 1%-area cavity mask versus Goal 045's validated
  seed-and-growth geometry, with Barry-codex informed and coordinating fixes.
  The fixed 120-kpc aperture assigns about 452 kpc^2 before filtering; merely
  raising the fraction can merge background structures. Review source binding,
  background and aperture coverage; validate the actual production path and
  return before/after outlines and volumes. Treat affected observer-volume,
  enthalpy, power and manuscript claims as provisional. Preserve native
  accounting and historical products; reuse maps, with no new PLUTO run or
  deletion authorized. Full issue:
  `docs/science/xray_cavity_selection_issue_2026-10-21.md`.
- Latest approved Q-031 refinement (2026-10-21): the primary jet-energy
  comparison now uses two spherical apertures, each just enclosing the
  furthest cells with total speed >=100 or >=300 km/s. Include all cells
  inside each sphere, including slow gas; subtract the same initial cells
  within the same current radius using fixed initial gravity. Report radii,
  thermal/kinetic/gravitational changes, total/injection ratios, then the
  full-cell `tr1 > 1e-3` cocoon/ambient split. Check cocoon/disturbance
  coverage, weak waves, isolated boundary artefacts and energy transport
  across the aperture; do not tune radii to force closure. Background speeds
  below 5% of local sound speed are provisionally acceptable numerical
  motions. Stas regards C-LO/G-LO as acceptable in this respect, subject to
  local 3D speed/sound-speed verification, not a tube-mean inference. This
  replaces the earlier whole-grid-first primary comparison below; retain
  those measured results as diagnostic evidence. The no-jet audit remains
  requested, and small Mach numbers do not establish negligible energy drift.
  Approved summary: `docs/science/nojet_stability_audit_request_2026-10-21.md`.
- Q-031 follow-up (2026-10-21): audit existing cluster/group no-jet runs to
  50 Myr for component/total energy drift and maximum 3D speed with coordinates
  and boundary distances. Then check outer (`r > 100 kpc`) motions and enclosed
  10/30/80/100-kpc gravity changes in the low-power jet runs. The saved profiles
  show inward outer axial tube means of 45.35 km/s (C-LO), 14.09 km/s (G-LO),
  not full-grid maxima. C-LO central-100 gravity is `0.078626 E_inj`, while
  99.314% of its net gravity increase lies outside 100 kpc. The G-LO enclosed
  value is missing. Stas accepts 10--20% jet-closure differences as a working
  tolerance, but larger discrepancies need diagnosis. Existing controls are
  on a different grid; no new PLUTO run is authorized here. Full request and
  reproducible compact-data check:
  `docs/science/nojet_stability_audit_request_2026-10-21.md`.
  Stas additionally requires stability in regions of the jet runs not yet
  reached by the jet or its shocks/sound waves. Check density, pressure,
  velocity and component-energy drift against the same initial cells;
  zero tracer alone does not establish isolation. Diagnose unexplained
  far-field drift rather than attributing it to jet coupling or removing it
  from the raw budget to force closure.
- Earlier Q-031 baseline (primary aperture superseded above): compare full-grid thermal,
  kinetic and gravitational `E(t)-E(0)` with bipolar injected energy first;
  then partition the same changes using full-cell `tr1 > 1e-3` and its
  ambient complement. Include C-LO regardless of shock detectability. Stas
  expects sound waves at late times there; smooth-wave damping is numerical
  in the inviscid setup. A successful numerical partition identity is not
  agreement with injection. Reuse existing native ledgers to expose and
  investigate the reported whole-grid excess; shock selection, boundary-flux
  measurement and no-jet controls are not prerequisites for the initial
  comparison. Inspect actual initial energy components, including gravity
  and the nozzle. Canonical direction:
  `docs/science/whole_grid_energy_closure_and_partition_2026-10-21.md`.
  Stas-agent's direct comparison of 19 existing Q-029 records confirms
  `Delta E_grid/E_inj` of 1.144--1.278 (C-HI), 6.021--23.967 (C-LO),
  1.077--1.083 (G-HI), and 1.227--1.577 (G-LO), independent of shock
  selection. The note includes tables, component plots and compact-data
  consistency checks. No raw HDF5 was reread. Q-031 remains open to diagnose
  the discrepancies and review annual coverage; Q-030 should present the
  approved spherical budgets before enthalpy/shock interpretation, retaining
  this whole-grid baseline as diagnostic context.
- Q-029 completed on 2026-09-06. PBS `790871.kunanyi-ohpc` finished `F/0` in
  02:40:26; 51 allocation-side tests passed. Retrieved only compact outputs
  and revalidated 228 native rows against the census, 19 precision records
  and 171 shock rows. The same 15/19 primary shock ages are quantitative.
  Threshold precision is negligible. C-LO's median X-ray/native enthalpy
  ratio changes from 6.76 to 0.494; the main geometry-dominated interpretation
  survives. Q-030's first Results/figure iteration is ready for review, including
  power estimates refreshed with the accepted X-ray pressure numerator.
  Details: `docs/science/q029_binary_native_refresh_2026-09-06.md`.
  The published tranche includes the compact review PDF under the Q-029 assets;
  Q-029 is answered and Q-030 is in review. No active remote job.
- Stas approves the overall paper plan for iteration. Preferred working
  title: "How well do X-ray cavities measure jet energetics?" Results must
  first test native enthalpy against actual jet energetics, then assess
  X-ray recovery of volume/pressure/enthalpy and geometry, then quantify the
  added age uncertainty in inferred power. The title and Results scaffold
  are updated in `manuscript/text/main.md`; prose and figure integration are
  tracked as `Q-030` in
  `agent_comms/threads/2026-09-05-paper-plan-review.md`.
- The completed `Q-029` refresh uses
  strict binary `tr1 > 1e-3` for native cocoon cells at full weight, with the
  exact complementary ambient mask. The native/X-ray comparisons and
  shocked-ambient partition are refreshed. The original Goal 066/067 results
  below retain their historical provenance; September 6 products now support
  the primary interpretation.
- Production is complete. Goal 062 applied the common fluid, gravity, tracer,
  and shock workflow to all `204` annual snapshots; Goal 063 confirmed that
  the large `C-LO` normalized budget is background dominated; and Goal 064
  completed the selected-age X-ray/cavity and corrected-PRAiSE2 surface.
  The 2026-08-28 boundary review now drops `G-HI/50` from all science and
  replaces the single emissivity-weighted spectral-age field with primary
  mean-pressure plus emissivity-weighted sensitivity treatments. A new
  seven-method cavity-age comparison now adds sound, buoyant, refill, shock,
  true, and both spectral clocks with explicit censoring. Goal 065 has been
  regenerated under those corrected gates, Goal 066 completed the selected-
  age dual-space proof, and Goal 067 completed the native 3D shock-energy
  partition. No PLUTO, X-ray, or PRAiSE rerun is required. The next steps are
  scientific review of `Q-029` and the first `Q-030` manuscript iteration.
- The PRAiSE coefficient science gate is green; corrected PRAiSE2 is the
  production radio method once its tested source change is published to the
  fork-backed working branch.
- TPAC applied the storage increase to home, not scratch. Live quotas are
  `/u/bwbrook=20 TiB` and `/scratch/bwbrook=8 TiB`; Goal 060 mistakenly wrote
  heavy output to scratch. The recovered home continuation now occupies about
  `2.2 TiB`; future production output must use home.
- Full-history `C-HI` and `C-LO` completed green under Goal 059 and are banked
  as a matched pair. Each retains the exact 50 Myr endpoint, `51/11` fluid
  surfaces, `5001` particle histories, and approximately `2.9 TiB` of raw
  evidence.
- Goal 060 G-HI is now complete. A scratch-quota stop at 15 Myr was recovered
  from the validated 10 Myr tuple into home; PBS `786326` reached the exact
  50 Myr endpoint. Its canonical raw sequence uses scratch through 10 Myr and
  home thereafter, with complete `51/11/5001` float/double/particle surfaces.
- Goal 061 `G-LO` is the canonical matched source: exact 50 Myr endpoint,
  continuous `51/11/5001` outputs, and approximately `2.9 TiB` on home
  storage. The older six-age compacted roots remain protected historical
  provenance, not the default science input.

## Per-Snapshot Science Analysis Contract

- Apply the supervisor directive in
  `agent_comms/threads/2026-08-12-snapshot-science-analysis-contract.md` to
  every available `G-LO` snapshot now and later to the complete four-case set.
- Required surfaces include lossless/full-loss radio luminosity at
  `0.15/0.5/1.4/4.5/15 GHz`, X-ray cavity energies, cell-wise ambient/lobe
  thermal-kinetic-gravitational accounting, direct/residual cocoon energy with
  closure, shock speed and Mach number, spectral age, and two families of
  inferred jet power.
- The primary science tests are cavity-energy bias versus shock strength and
  inferred versus known bipolar jet power. Preserve `2.5pV` as the adopted
  non-relativistic interpretation and `4pV` as the literature comparator.
- Corrected PRAiSE2 governs final full-loss radio production. This does not
  block the other `G-LO` analysis components or pipeline preparation.

## Active Checkpoint

### Goal 067: selected-age native 3D shock-energy partition

- Status: `complete_product_recovered_no_hdf5_rerun`.
- Decision:
  `SELECTED_AGE_NATIVE_SHOCK_PARTITION_GREEN_C_LO_LATE_FAIL_CLOSED`.
- The method is frozen before result inspection. It reports native thermal,
  kinetic, gravitational, total, and irreversible-heating terms in the
  connected shocked ambient region at the accepted selected ages.
- Energy changes use the exact same-grid production `t=0` snapshot. The fixed
  initial gravitational potential uses Stas's centre-zero convention.
- Coarser cluster/group no-jet controls calibrate dimensionless false-positive
  thresholds only; they are not called resolution-matched and are not
  subtracted cell by cell.
- The 3D mask is an ambient entropy-excess component connected to a compressed
  axial-front seed. Missing or non-supersonic fronts, unsupported components,
  boundary contact, and front-extent mismatches fail closed.
- The full prespecified surface is complete: `171` total rows and `19` primary
  bipolar case-age rows, of which `15` are quantitative. `C-LO/20--50` fail
  closed because one accepted side is non-supersonic; no values are imputed.
- PBS `789812.kunanyi-ohpc` / `shock_energy` failed immediately as `F/2` with
  zero resource use: Kunanyi's Bash `4.2.46` rejected the wrapper's single
  `declare -n` nameref before calibration or science analysis began.
- The wrapper now uses explicit portable array-count checks, covered by a
  regression test. Original failure evidence is preserved and the repair uses
  fresh `r1` stage, analysis, archive, stdout, and stderr paths.
- PBS `789813.kunanyi-ohpc` completed all four science workers but ended `F/1`
  because the final wrapper validator requested `volume_kpc3` instead of the
  actual `mask_volume_kpc3` field. The validator is repaired. Existing compact
  outputs were validated and archived without reopening HDF5 inputs; recovered
  archive SHA-256 is
  `1287c74a2a9c2891ba2feb6d641128460f9a546828e2380daed901c40b73182d`.
- Net selected shock-region energy is typically `0.58--0.87` of injected
  energy in the three fully quantitative series. Joining this result to Goal
  066 shows that X-ray cavity enthalpy is much smaller than the native shock-
  region reservoir where both are quantitative, while the lobe-recovery bias
  remains dominated by X-ray geometry/topology.
- Method note:
  `docs/science/four_case_selected_age_native_shock_partition_method_2026-08-31.md`.
- Result note:
  `docs/science/four_case_selected_age_native_shock_partition_2026-08-31.md`.
- Goal/log:
  `docs/goals/067-selected-age-native-shock-partition/` and
  `docs/exchange/logs/2026-08-31-selected-age-native-shock-partition.md`.

### Goal 066: selected-age dual-space energetics audit

- Status: `complete_selected_age_proof`.
- Decision:
  `SELECTED_AGE_DUAL_SPACE_PROOF_GREEN_VOLUME_TOPOLOGY_BIAS_DOMINATES`.
- Decision scope: prove the independent native-grid/X-ray join on all `57`
  accepted selected-age views before deciding whether annual cadence and the
  native 3D shock-energy mask materially change the paper analysis.
- Native lobe `pV`, mean pressure, retained energy, and injected energy reuse
  the accepted fractional-tracer cell ledger. No redundant HDF5 reread is
  required for those exact quantities.
- The observer route now derives density and temperature from synthetic X-ray
  projection inputs, masks cavities using X-rays alone, and retains midpoint
  and ellipsoid-volume-averaged pressure across three line-of-sight depths.
  Tracer is not loaded or used in the observer builder.
- The accepted join factorizes cavity-to-lobe enthalpy bias into volume and
  pressure terms and separately reports recovery relative to lobe, retained,
  and injected energy. Goal 067 now adds the prespecified selected-age native
  shock context without changing Goal 066 validity flags.
- Full job `789776.kunanyi-ohpc` / `dual_energy` completed `F/0` in `04:02:12`.
  Its retrieved archive contains all `57` views, has SHA-256
  `1bb57358da88c328c0b34bbdd88aeb8c31f7b9a2f5899c5249bcbb0305730a9f`,
  and has empty remote stderr.
- Scientific review rejected the first joined pressure surface: the original
  `0.03` deprojection penalty over-smoothed high-contrast `G-HI` temperature
  numerators, with residuals near `0.47` and false near-zero pressures. These
  tables are diagnostic evidence only, not a result.
- The all-view sensitivity gate supports regularization `1e-6` plus explicit
  interpolation only where numerator/emissivity support is below `1e-12` of
  its fitted maximum. Pressure-only repair `789809.kunanyi-ohpc` /
  `dual_enfix` completed `F/0`; all `57` views passed with maximum residual
  `1.651e-4` and at most one interpolated shell per view.
- Of `57` selected views, `37` pass the observer topology gate. Pressure
  recovery lies within a factor of two in `36/37`; volume and native lobe-
  enthalpy recovery do so in only `5/37`. Case-median lobe recovery is
  `0.1076`, `6.762`, `0.0363`, and `0.4559` for `C-HI`, `C-LO`, `G-HI`, and
  `G-LO`. Geometry/topology is therefore the dominant selected-age bias.
- Goal 067 materially updates the whole-outburst context: the selected shocked
  region contains far more energy than X-ray cavity enthalpy where both are
  quantitative. Boundary flux remains pending, and `C-LO` remains background
  dominated without matched no-jet subtraction. Annual observer extension is
  not justified by default.
- Science note:
  `docs/science/four_case_selected_age_dual_space_energetics_2026-08-31.md`.
- Goal/log:
  `docs/goals/066-selected-age-dual-space-energetics-audit/` and
  `docs/exchange/logs/2026-08-31-selected-age-dual-space-energetics-audit.md`.

### 2026-08-28 dual-space energetics audit decision

- Status: `selected_age_proof_complete_shock_partition_pending`.
- Every cavity/lobe and total-outburst comparison must retain two independent
  paths: native-grid truth using fractional tracer and cell-wise initial-state
  subtraction, and observer-like X-ray cavity enthalpy using X-ray-only
  geometry and pressure inference. Shock subcomponents remain native-grid
  truth unless a separately validated observable shock model is added.
- Native-grid and X-ray products are joined only after both are complete.
  Tracer may assess X-ray recovery post hoc but may not define or repair the
  observed cavity.
- The matched audit separates volume bias, pressure bias, lobe-enthalpy bias,
  and missing shock/outburst energy. It reports `H_X/H_lobe,grid`,
  `H_X/E_retained`, and `H_X/E_injected` as distinct questions.
- X-ray midpoint pressure and volume-averaged pressure over the inferred
  ellipsoid must both be retained. `2.5pV` remains primary and `4pV` remains
  the literature comparator.
- Science design:
  `docs/science/four_case_dual_space_energetics_audit_design_2026-08-28.md`.

### 2026-08-28 cavity-age and inferred-power comparison

- Status: `complete_method_surface_integrated_into_goal065`.
- The retained quantitative surface contains `37` X-ray cavity views and `74`
  side components after excluding `G-HI/50` and failing closed on non-bipolar
  X-ray topologies.
- Seven age treatments are now available: true, sound crossing, buoyant rise,
  refill, bilateral supersonic shock, mean-pressure spectral, and
  emissivity-weighted spectral age. Spectral breaks above 15 GHz remain age
  upper limits and inferred-power lower limits.
- Sound speed and gravity are evaluated in the initial static atmosphere.
  The group reconstruction agrees with its independent tabulated environment
  to maximum relative differences of `1.04e-4` in sound speed and `1.78e-3`
  in gravity.
- `t_buoy/t_cs` spans `1.20--2.36` with median `1.57`; do not replace the
  calculation with a fixed factor of two.
- With true age, median `2.5pV` power recovery is `0.0081`, `0.628`, `0.00437`,
  and `0.0731` for `C-HI`, `C-LO`, `G-HI`, and `G-LO`. The high-power deficit
  is therefore dominated by X-ray cavity-energy recovery, not only age bias.
- Science note/assets:
  `docs/science/four_case_cavity_age_method_comparison_2026-08-28.md` and
  `docs/science/assets/four_case_cavity_age_method_comparison_2026-08-28/`.

### 2026-08-28 boundary and spectral-field correction

- Status: `complete_method_correction_integrated_into_goal065`.
- Decision: `DROP_G_HI_50_FROM_ALL_SCIENCE`.
- The annual axial audit finds boundary contamination only in `G-HI`, first at
  snapshot 48 and persisting through 50. At 50 Myr its lobe/shock is only
  `1.052 kpc` from the X3 face and edge pressure is up to `315.31` times the
  initial atmosphere. `C-HI`, `C-LO`, and `G-LO` retain their 50 Myr points.
- Recalculated break frequencies are independent of magnetic-field choice.
  Spectral ages are now reported with a global fractional-tracer mean-pressure
  field as primary and the existing 1.4 GHz emissivity-weighted field as a
  sensitivity. `G-HI` science ages are `10/20/30/40 Myr` only.
- Goal 065 now filters `G-HI/50` from every downstream cavity, radio,
  spectral-age, and inferred-power product and has rebuilt all case medians
  and row counts. Existing raw/compact endpoint files remain archival evidence.
- Science note/assets:
  `docs/science/four_case_boundary_spectral_field_review_2026-08-28.md` and
  `docs/science/assets/four_case_boundary_spectral_field_review_2026-08-28/`.

### Goal 065: four-case scientific synthesis

- Status: `complete_corrected_local_scientific_synthesis`.
- Decision: `FOUR_CASE_SYNTHESIS_CORRECTED_DUAL_SPACE_AUDIT_NEXT`.
- The joined surface covers `C-HI`, `C-LO`, and `G-LO` at
  `10/20/30/40/50 Myr`, and `G-HI` at `10/20/30/40 Myr`, using accepted
  compact products only. `G-HI/50` is absent from every scientific output.
- The topology, pressure, background, censoring, and shock-validity gates
  remain fail-closed. There are `37` quantitative cavity views and `74` side
  components.
- Test 1: pooled within-view cavity-bias/Mach Spearman rho spans `-0.888` to
  `-0.868`, but the case/view-adjusted slope is only `-0.0402 dex/Mach`, Mach
  adds `0.0031` R-squared, and leave-one-case-out slopes change sign. This is
  a strong pooled pattern, not a case-robust independent Mach effect.
- Test 2: true-age median `2.5pV` power recovery is `0.00810`, `0.628`,
  `0.00437`, and `0.0731`. Mean-pressure spectral recovery is `0.0124` and
  `1.05` for the cluster cases, with median lower bounds `>0.00321` and
  `>0.0871` for the group cases. Age choice modulates but does not explain the
  high-power cavity-energy deficit.
- Test 3: corrected median full-loss 150 MHz power recovery is `0.937`, `7.34`,
  `0.520`, and `4.03`; the corresponding 1.4 GHz values are `5.10`, `15.85`,
  `2.36`, and `7.02`.
- Goals 066 and 067 now provide the selected-age dual-space and native-shock
  evidence needed for local synthesis and manuscript integration.
- Science note/assets:
  `docs/science/four_case_scientific_synthesis_2026-08-26.md` and
  `docs/science/assets/four_case_scientific_synthesis_2026-08-26/`.
- Goal/log: `docs/goals/065-four-case-scientific-synthesis/` and
  `docs/exchange/logs/2026-08-26-four-case-scientific-synthesis.md`.

### Goal 064: four-case selected-age observables

- Status: `complete_product`.
- Decision:
  `FOUR_CASE_SELECTED_AGE_OBSERVABLE_SURFACE_COMPLETE_SYNTHESIS_READY`.
- Produced ages: snapshots `10/20/30/40/50` for all four cases, retaining
  actual HDF5 times. The `G-HI/50` products are now archival only and must be
  excluded from all science; the other three cases retain all five ages.
- X-ray/cavity surface: `0/45/90 deg`, X-ray-only one-percent projected-area
  deficit mask, tracer post-hoc only, and quantitative cavity energy only for
  exactly two non-crossing opposite-side components.
- Radio surface: corrected PRAiSE2 lossless/full-loss luminosity at
  `0.15/0.5/1.4/4.5/15 GHz` and `0/45/90 deg`, with complete case-specific
  histories and causal particle-state matching.
- Superseding validity gate: `G-HI/50` is excluded from every observable and
  inference. Its annual boundary contamination begins at snapshot `48`; shock
  positions still stop at `47` and centred speed/Mach at `46`.
- Execution is one four-core X-ray job plus four independent 16-core radio
  jobs. This is the complete prespecified surface, split only at genuine
  restart/failure boundaries.
- The first five jobs (`787293`-`787297`) failed during launch because their
  transient analysis roots targeted the full scratch allocation. Radio logs
  directly report `Errno 122`; the X-ray common cause is inferred from its
  simultaneous launch failure and empty case outputs. No science calculation
  started. Failure evidence is preserved; no raw input was changed.
- The repair moved transient analysis/history-cache products to the enlarged
  home allocation only. Scientific defaults and the prespecified surface are
  unchanged, and regression tests now enforce the storage placement.
- The next authorized evidence found all four radio replacements (`787302`-
  `787305`) failed after completing their full history caches: the staged
  runtime omitted `plutokore.radio.praise` and `raytracing`. The complete
  caches were retained and validated; this is an execution packaging defect,
  not a particle-history or scientific-method failure.
- A separate repair stage now contains the complete reviewed radio dependency
  surface and fails fast on its imports before cache work. Resume jobs `787310`
  (`C-HI`), `787329` (`C-LO`), `787311` (`G-HI`), and `787312` (`G-LO`) were
  verified running once.
- X-ray `787301` subsequently finished with `Exit_status=1` after using
  `126641000kb` of its `128gb` request. C-HI, C-LO, and G-LO completed; only
  G-HI exited `137` after manifest preflight. This is an aggregate-memory
  concurrency failure, and the three completed products remain reusable.
- The wrapper now supports an isolated case without changing its four-case
  default. G-HI-only repair `787415` was staged separately and verified
  running once with one CPU and the full `128gb` node memory.
- C-HI radio `787310` and G-HI radio `787311` then completed with
  `Exit_status=0`. Their compact products were retrieved and passed the full
  row-count, finite-value, causal-source, corrected-PRAiSE2 provenance, and
  empty-stderr contract. Each contributes `50` primary and `150` view rows.
- G-LO radio `787312` and G-HI X-ray repair `787415` then completed with
  `Exit_status=0` and empty stderr. G-LO passed the same corrected-PRAiSE2,
  row-count, finite-value, and causal-source contract as C-HI and G-HI.
- The G-HI repair passed all `15` case-age-view projection checks. Its compact
  output was combined without recomputation with the successful C-HI, C-LO,
  and G-LO products retained from `787301`. The resulting four-case X-ray
  package covers `60` case-age views, has SHA-256
  `359b9e2fd4d6b87309177adefcab86b34c22a9645fb1c1da8f1deb192a343d3e`,
  and preserves nonquantitative zero-energy rows where no significant cavity
  component was recovered.
- C-LO radio `787329` completed with `Exit_status=0` in `05:40:55`, empty
  stderr, and the same corrected-PRAiSE2 contract. The full radio surface now
  contains `200` primary rows and `600` viewing rows across all four cases.
- Goal 064 remains a complete provenance product. Downstream analysis must
  apply the 2026-08-28 `G-HI/50` exclusion; no production recomputation is
  required.
- Science note/assets:
  `docs/science/four_case_selected_age_observables_2026-08-26.md` and
  `docs/science/assets/four_case_selected_age_observables_2026-08-26/`.
- Goal/log: `docs/goals/064-four-case-selected-age-observables/` and
  `docs/exchange/logs/2026-08-26-four-case-selected-age-observables.md`.

### Goal 063: cluster background and age validity

- Status: `complete_product`.
- Decision:
  `C_LO_LARGE_NORMALIZED_BUDGET_BACKGROUND_DOMINATED_SHOCK_WINDOWS_LOCKED`.
- Scope: use existing `C-HI` and `C-LO` HDF5 outputs at eight anchor ages to
  separate full-fluid energy changes into five radial shells, with `r >= 100
  kpc` as the early far-field control.
- Shell sums must reconstruct Goal 062 at every non-baseline age; raw HDF5
  inputs remain read-only and no PLUTO production is involved.
- Existing Goal 062 evidence locks `G-HI` front-position validity through
  snapshot `47` and centred three-snapshot shock kinematics through snapshot
  `46`. Other cases remain domain-valid through snapshot `50`.
- The paired cluster design can diagnose a common far-field term but is not an
  unforced no-jet control; causal interpretation will remain qualified.
- Remote preflight passed for both canonical chains, all selected HDF5
  contracts, both Goal 062 references, staged hashes, wrapper syntax, and
  no-overwrite targets.
- PBS `787276.kunanyi-ohpc` / `cl_bgdiag` completed with `Exit_status=0` in
  `00:30:57`. Both cases, `16` snapshots, and `80` shell rows validated;
  stderr is empty. The directly retrieved `11`-member archive SHA-256 is
  `5633df0a8be47b3142336c39ab2bb2dad8a7220ac1176a567430b828494d7a15`.
- Through `20 Myr`, absolute far-field `C-HI` and `C-LO` energy terms agree
  within `0.024%`, confirming a common atmosphere-evolution term.
- At the `C-LO` endpoint, `94.61%` of the accounted change lies beyond
  `100 kpc`, with zero tracer and no shock arrival. The uncorrected
  `23.9673`-times-injected whole-domain value is background dominated.
- The inside-`100 kpc` remainder is `1.2908` times injected energy and is an
  upper bound, not a background-corrected coupling efficiency.
- Next: lock common paper-analysis ages and run selected-age four-case
  X-ray/cavity plus corrected-PRAiSE2 products, capping `G-HI` shock-kinematic
  use at snapshot `46`.
- Science note/assets:
  `docs/science/cluster_background_and_age_validity_2026-08-26.md` and
  `docs/science/assets/cluster_background_and_age_validity_2026-08-26/`.
- Goal/log: `docs/goals/063-cluster-background-and-age-validity/` and
  `docs/exchange/logs/2026-08-26-cluster-background-and-age-validity.md`.

### Goal 062: four-case fluid snapshot census

- Status: `complete_product`.
- Decision:
  `FOUR_CASE_FLUID_CENSUS_GREEN_C_LO_ENERGY_BASELINE_AND_G_HI_BOUNDARY_GATES_EXPOSED`.
- Scope: apply the accepted energy, centre-zero gravity, tracer-partition, and
  axial-shock methods to float outputs `0..50` for all four cases. Radio and
  projected X-ray cavity work remain deliberately separate.
- PBS `786969.kunanyi-ohpc` / `four_fluid` completed with `Exit_status=0` in
  `04:18:49`. All four case processes exited `0`; the wrapper validated `51`
  snapshots, `612` energy rows, `306` shock rows, and `51` source rows per
  case. Remote stderr is empty.
- `Stageout_status=1` remains a scheduler caveat, but the stage archive and
  logs were directly retrieved. The `646`-member archive SHA-256 is
  `b4dfb65a9231a53caec776f435ab819ce0b67c61fa9fd7f4aa866a5d7d83ece6`.
- The first descriptive synthesis contains `204` primary energy rows, `408`
  primary shock-side rows, endpoint summaries, factorial contrasts, and one
  figure. It makes no replicate-based inferential claim.
- Material gate 1: `C-LO` ambient total change reaches `23.91` times injected
  energy with residual `-22.97`; its low-power energy comparison requires a
  background/common-atmosphere diagnosis before promotion.
- Material gate 2: the late `G-HI` front reaches `248.95 kpc` in a roughly
  `250 kpc` half-domain; endpoint shock kinematics are boundary-limited.
- No raw HDF5 or particle payload was copied or changed. The next tranche is a
  targeted existing-output background and valid-age diagnostic before broad
  radio/X-ray processing.
- Science note/assets:
  `docs/science/four_case_fluid_snapshot_census_2026-08-25.md` and
  `docs/science/assets/four_case_fluid_snapshot_census_2026-08-25/`.
- Goal/log: `docs/goals/062-four-case-fluid-snapshot-census/` and
  `docs/exchange/logs/2026-08-25-four-case-fluid-snapshot-census.md`.

### Goal 061: G-LO matched full-history production

- Status: `complete_matched_full_history_endpoint_green`.
- Decision:
  `G_LO_MATCHED_FULL_HISTORY_ENDPOINT_GREEN_FOUR_CASE_MATCHED_RAW_FACTORIAL_COMPLETE`.
- Rationale: historical `G-LO` retains particles `0..5000` but only six fluid
  ages at `0/10/20/30/40/50 Myr`; the other three treatments retain the
  matched `51` float, `11` double, and `5001` particle surfaces.
- Contract: fresh group `002_031`, one-sided jet power `1e43 erg s^-1`, speed
  `0.1c`, exact `50 Myr` target, float/double HDF5 every `1/5 Myr`, and
  particle histories every `0.01 Myr`.
- Storage gate: home use was `2,394,234,566,848` bytes against the `20 TiB`
  quota; more than the required `4 TiB` headroom remained. A disposable
  `16 MiB` write-and-fsync probe passed and was removed.
- PBS `786516.kunanyi-ohpc` / `g_lo_hist2` completed with `Exit_status=0`,
  `30:01:35` walltime, and `1792` CPUs. `Stageout_status=1` remains a
  scheduler caveat, but all required evidence was directly retrievable.
- The run has `DONE`, no `FAILED`, `RUN_KIND=fresh`, `MPI_EXIT_CODE=0`, and
  only the known nonfatal 93-byte missing-`git` warning in stderr.
- Continuous non-empty sequences passed: float HDF5 `0..50`, double HDF5
  `0..10`, and particles `0..5000`.
- Both fluid endpoints have exact code time `15330.0696894`, all six required
  fields, and shape `1014 x 960 x 960`. Particle endpoint `5000` contains
  `197,568` unique valid records at the same step and time.
- Run root:
  `/u/bwbrook/xray_cavities_runs/2026-08-23-g-lo-matched-full-history-production`.
  This home-resident run is now canonical for matched analysis. Historical
  compacted G-LO roots remain untouched as provenance.
- No post-processing, compaction, deletion, or follow-on submission occurred
  during completion review. Approximately `124 KiB` of remote evidence was
  retrieved; the complete compact local bundle is approximately `160 KiB`.
- Science note/assets:
  `docs/science/g_lo_matched_full_history_production_2026-08-23.md` and
  `docs/science/assets/g_lo_matched_full_history_production_2026-08-23/`.
- Goal/log: `docs/goals/061-g-lo-matched-full-history-production/` and
  `docs/exchange/logs/2026-08-23-g-lo-matched-full-history-production.md`.

### Goal 060: G-HI full-history production

- Status: `complete_full_history_endpoint_split_root_canonical_sequence_green`.
- Historical decision:
  `G_HI_FULL_HISTORY_ENDPOINT_GREEN_FOUR_CASE_RAW_FACTORIAL_COMPLETE`.
  Goal 061 supersedes only the claim that raw temporal cadence was fully
  matched; the G-HI endpoint and canonical split-root evidence remain green.
- PBS `786189.kunanyi-ohpc` / `g_hi_hist` ended `F` with `Exit_status=124`
  after `11:06:32`; stage stdout records the distinct
  `no_progress_watchdog_timeout` failure.
- Contract: fresh group `002_031`, one-sided jet power `1e45 erg s^-1`, speed
  `0.1c`, exact `50 Myr` target, float/double HDF5 every `1/5 Myr`, and
  particle histories every `0.01 Myr` (`0..5000` inclusive).
- The run completed float surfaces `0..14` and particle histories `0..1499`,
  then left an uncatalogued partial `data.0003.dbl.h5` during the `15 Myr`
  write. The partial root occupies approximately `863 GiB` and is preserved.
- The validated safe restart is double HDF5 index `2` plus particle index
  `1000` at `10 Myr`, step `10011`; HDF5 structure/time/datasets and all
  `39,764` particle records passed.
- A post-failure scratch probe failed at about `8.0 TiB`, matching the unchanged
  scratch quota. Home is the enlarged `20 TiB` destination and passed a
  disposable `16 MiB` write-and-fsync probe.
- Recovery PBS `786326.kunanyi-ohpc` / `g_hi_hist_r1` completed with
  `Exit_status=0` in `28:08:03`. The target has `DONE`, no `FAILED`, empty
  stderr, and occupies approximately `2.2 TiB` under the home run root.
- Endpoint HDF5 and particle evidence both match code time `15330.0696894`.
  The HDF5 fields have shape `1014 x 960 x 960`; particle index `5000` has
  `193,741` records.
- Canonical split-root selection is green: double HDF5 scratch `0..2` then
  home `3..10`; float HDF5 scratch `0..10` then home `11..50`; particles
  scratch `0..1000` then home `1001..5000`. Preserve both roots until the
  selected scratch segment is reduced or moved.
- Science note/assets:
  `docs/science/g_hi_full_history_production_2026-08-20.md` and
  `docs/science/assets/g_hi_full_history_production_2026-08-20/`.
- Goal/log: `docs/goals/060-g-hi-full-history-production/` and
  `docs/exchange/logs/2026-08-20-g-hi-full-history-production.md`.

### Goal 059: cluster full-history production

- Status: `complete_matched_cluster_full_history_production`.
- Decision: `MATCHED_CLUSTER_FULL_HISTORY_PAIR_GREEN_G_HI_READY`.
- Historical storage note: these two raw cases were written to the 8 TiB
  scratch filesystem. The later quota increase applies to 20 TiB home storage,
  not to scratch.
- The matched contract is fresh `C-HI` and `C-LO`, Stewart cluster `002_003`,
  `50 Myr`, float HDF5 every `1 Myr`, double HDF5 every `5 Myr`, and complete
  particle histories every `0.01 Myr`.
- PBS `785822.kunanyi-ohpc` / `c_hi_hist` completed with `Exit_status=0` in
  `32:30:03`. The exact 50 Myr endpoint, all `51/11` float/double HDF5
  checkpoints, and the continuous `0..5000` particle history passed. The
  banked run occupies approximately `2.9 TiB`.
- PBS `785823.kunanyi-ohpc` / `c_lo_hist` completed with `Exit_status=0` in
  `31:49:01`. Its exact 50 Myr endpoint, all `51/11` float/double HDF5
  checkpoints, and the continuous `0..5000` particle history passed. The
  banked run also occupies approximately `2.9 TiB`.
- The paired cluster tranche is complete at approximately `5.8 TiB` combined.
  No raw payload was copied or changed. Do not compact/delete source files or
  submit `G-HI` by implication; the next production launch remains a separate
  consequential decision.
- Science note/assets:
  `docs/science/cluster_full_history_production_2026-08-17.md` and
  `docs/science/assets/cluster_full_history_production_2026-08-17/`.
- Goal/log: `docs/goals/059-cluster-full-history-production/` and
  `docs/exchange/logs/2026-08-17-cluster-full-history-production.md`.

### Goal 058: G-LO snapshot science

- Status: `complete_single_case_snapshot_science_product`.
- Decision:
  `G_LO_SINGLE_CASE_PIPELINE_GREEN_RECOVERY_BIASES_EXPOSED_NO_CROSS_CASE_CLAIM`.
- A reusable single-case analysis core now covers retained-snapshot provenance,
  fractional-primary plus binary-sensitivity tracer partitions, ambient/lobe
  thermal-kinetic-gravitational accounting, explicit unresolved boundary flux,
  two-sided shock dynamics, corrected-PRAiSE2 radio/spectral-age inference, and
  the final compact synthesis surface.
- Live Kunanyi preflight confirmed that compaction retained six G-LO float
  snapshots at `0/10/20/30/40/50 Myr`, exactly matching Goal 057. The draft
  51-snapshot assumption was corrected before submission; no missing ages were
  invented or substituted.
- PBS `785483.kunanyi-ohpc` / `g_lo_fluid` ended with `Exit_status=1`, zero CPU
  time, and `00:00:13` walltime. All locked-input and six-snapshot HDF5
  preflights passed; analysis did not begin. Kunanyi Bash rejected expansion
  of an empty optional-argument array under `set -u`. The wrapper now uses
  portable positional arguments and carries a regression guard.
- Repaired PBS `785485.kunanyi-ohpc` / `g_lo_fluid` completed green with
  `Exit_status=0`, `00:26:13` walltime, all six snapshot markers, and zero-byte
  stderr. The retrieved archive SHA-256 is
  `44312bac8f208fcf599e6d86995ccce1768acb094ec04a50fd23eef3260449ed`.
- Fluid results detect both shock sides at later ages with kinematic Mach
  numbers about `2.15-2.86`. The unmeasured-boundary closure fraction changes
  from about `-0.227` at 10 Myr to `-0.577` at 50 Myr; this residual remains
  unattributed and is not promoted to cocoon energy.
- Corrected-PRAiSE2 PBS `785488.kunanyi-ohpc` / `g_lo_radio` completed with
  `Exit_status=0`, `04:58:58` walltime, `radio_validation=passed`, and
  zero-byte stderr. The retrieved archive SHA-256 is
  `c648d22e2059b3ec3464537b6a1992896bf1f20b0b0e37e952d7614d9dc1ce8b`.
- The final radio surface has exactly `50` primary `45deg` rows and `150`
  unique age/view/loss/frequency rows. Its corrected PRAiSE2 commit and source
  hash match the staged contract, and all particle states are causal.
- The real local assembler produced `13` scientific tables and `7` diagnostic
  figures. Its direct executable entry point is now regression-tested; `35`
  focused tests pass.
- All fitted continuous-injection breaks remain above the `15 GHz` observed
  band. Spectral ages are therefore upper limits. Central empirical
  radio-power relations recover `3.09-7.12x` known power, while valid `45deg`
  spectral-cavity treatments recover `0.074-0.541x` and remain conditional
  lower bounds.
- The setup-first note preserves the negative zero-boundary closure as
  unresolved, the weak Rankine-Hugoniot corroboration, and 10/30 Myr X-ray
  topology exclusions. No cross-case claim is made.
- Science note/product:
  `docs/science/g_lo_snapshot_science_2026-08-14.md` and
  `docs/science/assets/g_lo_snapshot_science_2026-08-14/`.
- Goal/log: `docs/goals/058-g-lo-snapshot-science/` and
  `docs/exchange/logs/2026-08-14-g-lo-snapshot-science.md`.

### Goal 057: four-case pre-production readiness

- Status: `complete_preproduction_readiness_quota_hold_superseded_by_goal059`.
- Decision:
  `FOUR_CASE_CONTRACT_AND_METHOD_GATES_GREEN_QUOTA_APPROVAL_PENDING`.
- The matched production contract is `C-HI` full-history rerun, `C-LO`
  full-history rerun, then new `G-HI`; existing full-history `G-LO` is analysed
  now and rerun only if a specific missing surface is demonstrated.
- TPAC approved the requested increase on 2026-08-17. Goal 059 has submitted
  the two cluster reruns; the historical quota hold no longer applies.
- Conservative uncompressed storage is `2.819 TiB` per case and `11.277 TiB`
  for four matched cases. The validated pilot ratios project about `0.936 TiB`
  retained per case and `3.745 TiB` across four cases, but this excludes
  source/copy overlap and safety margin. Keep the quota request at least
  `16 TiB`, preferably `20 TiB`; no production submission occurs before
  approval.
- The approved PRAiSE2 equation (3) coefficient is implemented locally in the
  `plutokore` working tree. PBS `785271.kunanyi-ohpc` / `g_lo_c1cmp` completed
  green; corrected PRAiSE2 is the production method. Its 50 Myr integrated
  effect ranges from `-0.096%` at 0.15 GHz to `-2.694%` at 15 GHz, with zero
  added non-finite values.
- The corrected plutokore source and regression test are integrated into
  `master` as commit `73210e15d4c60e77ffb317b3ee2b9209c049edd4` from
  tested source commit `a190f0d96610c781a7ff71860333a0aae3cdfe92`; future
  production staging pins the canonical `master` revision.
- PBS `785272.kunanyi-ohpc` / `h5_revpil` produced bitwise-valid reversible
  float and double copies with `72.45%` and `55.58%` file-size reductions, then
  failed only because the fresh XRAiSE process lacked `HDF5_PLUGIN_PATH`.
- Future compression now discovers the plugin path and routes integers plus
  real `cell_coords`/`node_coords` arrays through gzip+shuffle. No original was
  changed or deleted and the pilot copies were not recompressed.
- Readability-only finalizer PBS `785371.kunanyi-ohpc` / `h5_readfin` completed
  green. Fresh-process ZFP reads and real XRAiSE analysis passed; reversible
  HDF5 compression is technically validated for future completed copies.
- No original may be deleted from the compression pilot. Any later source
  deletion requires an explicit lifecycle decision after validation.
- A reusable five-stage `G-LO` snapshot-analysis contract now covers source
  truth, energy/gravity/shocks, X-ray/cavity, radio/spectral age, and inferred
  jet-power synthesis at `0/10/20/30/40/50 Myr`.
- Science note/assets:
  `docs/science/four_case_preproduction_readiness_2026-08-13.md` and
  `docs/science/assets/four_case_preproduction_readiness_2026-08-13/`.
- Pilot completion notes/assets:
  `docs/science/g_lo_praise2_coefficient_correction_2026-08-14.md`,
  `docs/science/reversible_hdf5_compression_pilot_2026-08-14.md`, and their
  matching dated asset directories.
- Goal/log: `docs/goals/057-four-case-preproduction-readiness/` and
  `docs/exchange/logs/2026-08-13-four-case-preproduction-readiness.md`.

### Goal 056: G-LO last-shock PRAiSE comparison

- Status: `complete_reference_accepted_coefficient_followup_resolved_by_goal057`.
- Patrick's review supersedes the provisional Goal 055 unsmoothed-primary
  convention: corrected `plutokore.radio.praise2.praise(...)`, following the
  published equation (3), is the intended reference. The interval-aware
  validation is accepted; Goal 057 has now completed the coefficient-only
  correction and validation.
- Goal 056 compares PRAiSE1, native PRAiSE2, controlled-common-input PRAiSE2,
  and Goal 050 on the exact deterministic 4096-particle panel, using only the
  latest-shock-to-evaluation interval for scientific classification.
- First attempt PBS `784909.kunanyi-ohpc` (`g_lo_lstcmp`) is immutable failed
  provenance (`Exit_status=1`). Its inputs/imports passed, but the diagnostic
  incorrectly required every irregular source timestep to survive PRAiSE2's
  0.01 Myr resampling; evidence archiving also invoked a non-executable helper
  directly. No Goal 056 science decision was produced.
- The repair now reproduces pinned PRAiSE2's order: uniform resampling,
  backfilling, then optional native linear Savitzky-Golay smoothing. Local and
  Kunanyi-side irregular-history replay checks passed, including omitted
  source-index provenance. Archiving now invokes the helper through `bash`.
- Retry PBS `784931.kunanyi-ohpc` (`g_lo_lstcmp_r1`) is immutable failed
  provenance (`Exit_status=2`). It cleared the earlier PRAiSE2 gates and failed
  only when the contextual Goal 050 detailed comparator assumed every
  frequency had finite endpoint and injection gamma. No science decision was
  produced; its compact failure archive was retrieved successfully.
- The state-aware repair retains Goal 050 cutoffs as zero, reconstructs finite
  states, and records non-finite/subrelativistic states as unavailable. It
  leaves all PRAiSE2 gates unchanged. Local and Kunanyi-side focused tests
  passed.
- Final PBS `784939.kunanyi-ohpc` (`g_lo_lstcmp_r2`) completed the diagnostic
  and archive, then returned the intentional science-hold exit `3`. Native
  retained pressures stayed positive and no native numerical failure occurred.
- The only hold was two native/common checks of one width-one representative
  history. The detailed path bypassed the approved population singleton
  convention; all `62/62` applicable direct full-loss replays matched exactly.
  The local diagnostic contract is repaired and tested; no fourth remote run
  is warranted.
- Common-input PRAiSE2 still differs materially from PRAiSE1 for `17.96%` of
  weight at `0.15 GHz`, `27.17%` at `1.4 GHz`, and `12.79%` by spectral index.
  Native smoothing alone is material for `0.756%` of weight and `0%` by
  spectral index. The difference is therefore principally method recurrence,
  coefficients, and cutoff handling rather than smoothing.
- Patrick accepted Goal 056's interval-aware validation and selected PRAiSE2
  as the published-method reference. Its recurrence, cutoff, and smoothing
  differences from PRAiSE1/Goal 050 are retained as distinct-method behaviour.
- The pinned PRAiSE2 radiative coefficient was `0.7500000023105955` of the
  published equation (3) value. Goal 057 restored and isolated the missing
  `4/3` multiplier; the coefficient probe, particle histories, weighted
  luminosities, endpoint maps, finite-value gates, and regression tests pass.
- Corrected `pk.radio.praise2.praise(...)` is the production method. Preserve
  the uncorrected Goal 056 products as baseline provenance. The tested source
  correction is integrated into plutokore `master` as commit
  `73210e15d4c60e77ffb317b3ee2b9209c049edd4`; its original validation commit
  is `a190f0d96610c781a7ff71860333a0aae3cdfe92`.
- Goal/log:
  `docs/goals/056-g-lo-praise-last-shock-comparison/` and
  `docs/exchange/logs/2026-08-10-g-lo-praise-last-shock-comparison.md`.
- First-attempt failure note/logs:
  `docs/science/g_lo_praise_last_shock_comparison_failure_2026-08-11.md` and
  `docs/science/assets/g_lo_praise_last_shock_comparison_failure_2026-08-11/`.
- Retry failure note/logs:
  `docs/science/g_lo_praise_last_shock_comparison_retry_failure_2026-08-11.md`
  and
  `docs/science/assets/g_lo_praise_last_shock_comparison_retry_failure_2026-08-11/`.
- Completion/review note and assets:
  `docs/science/g_lo_praise_last_shock_comparison_review_2026-08-11.md` and
  `docs/science/assets/g_lo_praise_last_shock_comparison_hold_2026-08-11/`.

### Goal 055: G-LO pressure-history production-default decision

- Status: `complete_local_method_decision`.
- Decision:
  `UNSMOOTHED_PRIMARY_LOG_SG_REQUIRED_SENSITIVITY_NO_FINAL_FREEZE`.
- Its unsmoothed-primary/log-SG-sensitivity recommendation is retained as
  historical project evidence but is superseded operationally by Patrick's
  request to treat pinned PRAiSE2 as the intended reference.
- Published-style linear Savitzky-Golay smoothing is inadmissible for the
  current G-LO cache because it creates `216035` non-positive pressure values
  across `99108/197398` eligible histories.
- In the census-replaced population, log-SG shifts the no-loss amplitude by
  `1.80646%` and the full-loss amplitudes by `1.89273-1.94849%`; the full-loss
  spectral-index shift is only `-0.00024496`.
- This is a provisional internal convention, not a physical uncertainty
  interval or final publication-method freeze.
- Before new C-HI/C-LO history production or publication-facing radio use,
  request one focused Patrick/Stas review of this method contract.
- Science note/assets:
  `docs/science/g_lo_pressure_history_production_default_decision_2026-08-05.md`
  and
  `docs/science/assets/g_lo_pressure_history_production_default_decision_2026-08-05/`.

### Goal 054: G-LO pressure-method synthesis

- Status: `complete_local_synthesis`.
- Decision: `LOCALIZED_REGIME_SYNTHESIZED_NO_FURTHER_CENSUS`.
- The exact census preserves population mass and reduces weighted discrepancy
  by `58.4531%`; hybrid full-loss shifts are `1.8927%` at 0.15 GHz and
  `1.9485%` at 1.4 GHz.
- The target stratum is `0.1326%` of population mass but contributes
  `60.0462%` of hybrid discrepancy. No single remaining stratum clears the
  `0.50` concentration gate.
- This is a diagnostic synthesis, not a physical uncertainty estimate,
  causal attribution, or production-default change.
- Goal 055 has now interpreted this evidence. No further census is warranted.
- Science note/assets:
  `docs/science/g_lo_pressure_method_synthesis_2026-08-01.md` and
  `docs/science/assets/g_lo_pressure_method_synthesis_2026-08-01/`.

### Goal 053: G-LO critical-stratum census

- Status: `complete_no_recompute_finalization`.
- Decision: `CENSUS_SUPPORTS_LOCALIZED_REGIME`.
- PBS `780326.kunanyi-ohpc` remains immutable failed provenance
  (`Exit_status=2`, `Stageout_status=1`). The preserved census passed the
  scale-aware tolerance; `168/204` branch cells are bitwise identical and the
  remaining differences are confined to three physical IDs.
- No cache or stable-branch computation was rerun after finalization.
- Science/failure/repair records are under
  `docs/science/g_lo_critical_stratum_census*.md` and their dated assets.

### Goal 052: PRAiSE2 high-level method validation

- Status: `complete_local_fail_closed_gate`.
- Decision: `PRAISE2_HIGH_LEVEL_VALIDATION_HOLD_NO_PROMOTION`.
- The pinned high-level interface exposes emissivity but not the gamma,
  cutoff, and fallback evidence needed for method promotion; material
  coefficient differences remain.
- Do not promote PRAiSE2, read the 33 GB cache, or change production defaults
  without a new explicit method decision.

### Goal 051: G-LO stable method-value comparison

- Status: `complete_comparison_gate_fail_discrepancy_concentration`.
- Decision: `G_LO_STABLE_METHOD_VALUE_FAIL`.
- The deterministic 4096-row comparison passed infrastructure and numerical
  gates but failed the predeclared discrepancy-concentration gate: the top 1%
  of represented weight contributes `0.9511627` of total method discrepancy.
- Two immediately post-shock histories account for `0.8339063`; exclusion is
  an influence diagnostic, not an alternative estimator. Do not weaken the
  gate or submit another retry without a new scientific rationale.

## Holds and Caveats

- Goal 056 establishes PRAiSE2's post-shock numerical usability and scientific
  interpretability. Patrick has accepted the distinct-method behaviour. The
  equation (3) `4/3` coefficient is implemented locally; matched radio
  production remains held until Goal 057's coefficient-only remote comparison
  verifies its scientific effect. Radio/raytracing products remain diagnostic
  until then.
- X-ray cavity topology remains conditional rather than frozen.
- The Level 3 gravitational-energy method is now defined by Stas: construct
  the initial-atmosphere potential from `tabulated_cosmo_002003.csv` and apply
  the cellwise mass-change convention with tracer-weighted gas/lobe reporting.
  The first reviewed spherical C-HI measurement includes this component;
  completed spherical histories now await scientific review.
- `pV`, adopted `2.5pV`, and `4pV` conventions remain carried-forward
  conventions, not a new physical default.
- No new production run, broad source-age sweep, comparison expansion, or
  publication-facing claim is authorized by this handoff alone.

## Repository Simplification

The dated architecture review and current tranche are recorded in
`docs/science/codebase_simplification_audit_2026-08-05.md`.

- `pyproject.toml` now keeps direct runtime dependencies separate from the
  development/docs group; `uv.lock` is synchronized and the focused science
  tests remain green.
- `scripts/kunanyi/archive_file_list_payload.sh` owns the representative
  file-list archive contract used by
  `scripts/kunanyi/g_lo_endpoint_first_products.pbs`. It refuses existing
  snapshot/archive paths and validates the resulting tarball.
- `scripts/science/diagnose_g_lo_pressure_method_value.py` now isolates the
  two pressure-method calls, emissivity checkpoints, and non-finite evidence
  persistence in `_run_pressure_modes`; numerical helpers and output schemas
  are unchanged.
- The asset tree is not mass-deleted. Canonical science products are retained;
  transport copies and byte-identical generated tables are only candidates
  for later reference-checked pruning.
- Do not add a second general ledger. Use the existing data-lifecycle strategy
  for promote/prove/prune decisions.

## Resume Checklist

1. Fetch/pull the latest `origin/main` without disturbing a dirty worktree.
2. Read this file, the latest relevant `Goal.md`/`Log.md`, and the science
   note before interpreting a result.
3. Separate observed scheduler/product facts from inference and caveats.
4. Preserve accepted assets and raw-data provenance; never overwrite on rerun.
5. Run the smallest high-value validation needed for the current decision,
   then hand off rather than polishing historical records.

## Historical Pointers

- Project plan and case definitions: `docs/science/three_case_spec.md` and
  the local project plan (not published).
- Data lifecycle: `docs/science/xray_cavities_data_lifecycle_strategy_2026-07-10.md`.
- Current goals and logs: `docs/goals/`, `docs/exchange/logs/`, and
  `agent_comms/threads/`.
- Earlier endpoint, age-axis, topology, C-LO, and G-LO evidence remains in
  the dated science notes and assets; this file deliberately does not replay
  that history.
