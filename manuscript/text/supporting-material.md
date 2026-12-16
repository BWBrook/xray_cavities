# Supporting material for *How well do X-ray cavities measure the energy and power of radio jets?*

## Simulations and delivered energy

The production calculations contain 201 fluid snapshots saved about 1 Myr apart. The paper compares 19 epochs with measured native lobe geometry and radio emission. The initial atmospheres, finite-volume scheme, actual output times and six-face measurements are documented with the [energy partition](../../docs/science/four_case_energy_partition_2026-11-26.md). The [injector history](../../docs/science/production_injector_histories_2026-11-21.md) separates the fluxes through the jet cones and the rest of the maintained sphere, signed towards freely evolving gas. The [delivery comparison](../../docs/science/native_delivery_restatement_2026-11-21.md) gives the primary reconstruction, the alternative spatial and time rules, and the denominator for each native enthalpy.

Subtracting the initial energy in the same cells gives thermal, kinetic and gravitational changes that add across regions. The shell between the two speed-defined radii in the low-power cluster retains 27.4% of delivery at 50 Myr. The associated crossing estimates vary with which radius is held fixed through an output interval. The fixed-volume stocks give the article's shell result. The [transport and mass tables](../../docs/science/four_case_aperture_transport_2026-11-26.md) include both choices and the potential convention. The [outer atmosphere comparison](../../docs/science/matched_region_drift_2026-12-01.md) measures the change from all causes in its sampled regions. Restricting this test to radii beyond twice the lobe radius excludes the central gas where most of the no-jet controls’ own change occurs.

## Lobe edge and numerical energy changes

The [tracer sweep](../../docs/science/lobe_tracer_sweep_2026-12-15.md) uses eleven strict thresholds from 0.000001 to 0.1. A separate 0.005 cut checks earlier measurements only. The projected area of a side can stay nearly constant while its volume falls because a single selected cell keeps a sightline in the footprint. No tenfold interval retains 95% of volume. Relaxing that requirement and all three area requirements to 90% after scoring admits 183 of the 342 intervals. The tolerance affects the verdict. <!-- claims: NAT-18 -->

Table S1. Enthalpy as a percentage of cumulative net energy supplied. The central column gives the working jet mass threshold. At each age the same energy supply enters all three columns.

| Lobe pair | Above 0.01% | Above 0.1% | Above 1% |
|---|---:|---:|---:|
| C-HI, 30 Myr | 52.5 | 47.1 | 40.1 |
| C-LO, 30 Myr | 98.7 | 87.1 | 71.7 |
| G-HI, 30 Myr | 46.6 | 40.4 | 33.1 |
| G-LO, 30 Myr | 73.2 | 66.7 | 58.8 |
| C-LO, 50 Myr | 112.7 | 98.6 | 76.5 |

In C-LO at 50 Myr, lowering the threshold one decade increases the volume by 13.0% and mean pressure by 1.1%. Raising it one decade reduces volume by 20.1% and pressure by 3.0%. Over 40–50 Myr alone the enthalpy increment is 141%, 121% or 85% of the energy supplied during the interval, in order of increasing threshold. The [complete table](../../docs/science/assets/lobe_tracer_sweep_2026-12-15/bipolar.csv) includes all four cases at 10–40 Myr and three at 50 Myr. <!-- claims: NAT-01 NAT-18 -->

The [ambient thermal-energy tables](../../docs/science/assets/aperture_partition_followup_2026-11-27/native_thermal_partition.csv) compare two full-cell assignments with weighting by tracer fraction. Only the latter shares the thermal change of a mixed cell between its two components. Neither construction separates their temperatures. <!-- claims: NAT-14 -->

The [high-power](../../docs/science/entropy_restart_result_2026-11-22.md) and [low-power paired restarts](../../docs/science/low_power_entropy_result_2026-11-23.md) give the switch-on reproduction controls, solver counters and energy balances at 0.1-Myr intervals. The [high-power lobe comparisons](../../docs/science/entropy_restart_lobes_2026-11-23.md) distinguish the enthalpy gained over the two intervention Myr from the cumulative enthalpy of lobes that share ten earlier Myr. Later exterior balances measure the net change from storage and transport. They do not give later switch-off lobe pressures.

## Ages and powers

The [individual lobe measurements](../../docs/science/assets/native_clocks_2026-11-28/side_clocks.csv) give the volume centroid, ambient gravity and sound speed, two drag-area definitions, pressure integral and three ages. The [57 bipolar powers](../../docs/science/assets/native_clocks_2026-11-28/bipolar_powers.csv) sum the two side powers. The [case-age comparisons](../../docs/science/dynamical_ages_by_case_2026-12-01.md) use the known elapsed time to rank the clocks.

The [gravity and geometry comparison](../../docs/science/buoyant_gravity_bias_2026-12-08.md) distinguishes assumed from measured central dispersions and the frontal area from the area seen sideways. It also reconstructs the published parent-cavity ages and compares their physical sizes with the native lobes. The measured and default dispersions and areas for every member of the later extended sample are not all published. The three synthetic azimuths keep the jet in the plane of the sky.

The native clocks use the 0.1% jet mass threshold. To gauge sensitivity we fixed the centroid and gravity and used the area in the 0° projection in the buoyant prescription. Since age then scales as $\sqrt{A/V}$, the [measured areas and volumes](../../docs/science/assets/tracer_sweep_review_2026-12-15/buoyant_clock_bound.csv) give ages 1.7–3.7% shorter at 0.01% and 3.5–5.9% longer at 1%. The corresponding changes in power are larger because the pressure integral also changes. The [sensitivity analysis](../../docs/science/tracer_implications_2026-12-16.md) illustrates how small differences between two sources can depend on the geometry adopted. Neither the volume centroid nor the frontal area is available at these alternative cuts. <!-- claims: NAT-15 NAT-18 -->

## X-ray projection and cavity volumes

Figure 3d pairs each inferred outline volume with its own native lobe side. Of the 108 test sides, 78 have the entire native footprint inside 120 kpc and 30 extend past it. These groups differ in age and jet power. The pressure sensitivity uses the undisturbed atmosphere at the centroid. A second diagnostic averages the initial pressure over the entire later lobe mask. Only the former represents the pressure one would assign at a single radius. The tables give both measures and preserve nondetections in the volume comparison. [Side volumes and aperture groups](../../docs/science/assets/draft_revision_2026-12-09/volume/side_volume_ratios.csv) · [Pressure references and derivation](../../docs/science/manuscript_review_response_2026-12-09.md)

The [frozen protocol](../../docs/science/background_refit_blind_protocol_2026-11-11.md) records both backgrounds, thresholds, aperture and scoring rules before the test. The [side scores](../../docs/science/assets/heldout_xray_2026-11-24/scores.csv.gz) include empty outlines. The [held-out analysis](../../docs/science/heldout_xray_results_2026-11-24.md) distinguishes the volume inferred by revolving the outlines from the actual lobe volume behind the selected pixels. Only the former gives the enthalpy ratio in Figure 3 when pressure is supplied. A registered full-depth pass requires sufficient coverage and purity and no aperture contact. Neither image-only method qualified. The separate [G-HI/20 ellipse pilot](../../docs/science/ghi20_peak_ellipse_development_2026-12-07.md) measures performance on development images.

Keeping both sets of image outlines fixed, we varied the definition of the native target. The [five selections reaching 75% coverage](../../docs/science/assets/tracer_sweep_review_2026-12-15/detector_coverage_reached.csv) comprise three low-purity selections on two C-LO sides at 50 Myr and two measurements of the same negative G-HI side at 30 Myr, seen at 90°, with aperture contact. The [volume distributions](../../docs/science/assets/tracer_implications_2026-12-16/volume_distributions.csv) include nondetections. At the 10% jet mass threshold the middle 68% of radial volume ratios spans 0.14–3.22. <!-- claims: DET-05 -->

### A separate test of the rim ellipse

We fixed the [comparison](../../docs/science/peak_ellipse_and_tracer_protocol_2026-12-07.md) before developing the algorithm on G-HI at 20 Myr. The test uses 12 outputs at 10, 30 and 40 Myr. Each physical lobe contributes three azimuths, so the 72 sides represent 24 lobes. We located a tip from a brightness peak beyond an axial deficit and fitted the width at one-third and two-thirds of the inferred length. Every method used the same native side pressure for conversion to enthalpy. <!-- claims: DET-09 -->

Table S2. Results at the 0.1% tracer threshold. The last two columns split the successes according to whether the full lobe footprint fits inside the search aperture.

| Method | Detections / 72 | Volumes within ×2 / 72 | Inside / 48 | Extending beyond / 24 |
|---|---:|---:|---:|---:|
| Seed-and-grow | 50 | 19 | 6 | 13 |
| Radial deficit | 60 | 26 | 6 | 20 |
| Rim ellipse | 23 | 23 | 23 | 0 |

The [paired scores](../../docs/science/peak_ellipse_results_2026-12-16.md) show 21 gains and 24 losses against radial, and 23 gains and 19 losses against seed-and-grow. We required eight additional successes against each benchmark and a positive median paired reduction in absolute volume difference divided by the sum of the volumes. We also required no increase in missing outlines, non-negative median paired changes in coverage and intersection over union, and empty initial controls. Even on the enclosed subset, median error reduction was zero against both benchmarks. All 23 fitted ellipses exceeded the coverage threshold but none reached 95% purity. <!-- claims: DET-09 -->

The [G-HI/20 midplane calculation](../../docs/science/ghi20_midplane_slab_results_2026-11-25.md) supplies the two brightness maps in Figure 3. The [other 18 case-ages](../../docs/science/four_case_midplane_slab_results_2026-11-26.md) supply the dimming curves and the comparison between initial light, brightened ambient gas and excavated lobe outside a slab. Undisturbed slab images also test whether smoothing the background can create a spurious outline. The [velocity-based background fits](../../docs/science/slab_velocity_backgrounds_2026-12-01.md) record those controls and their failures.

## Radio luminosities and observed comparison sources

The [radio-power tracks](../../docs/science/assets/supervisor_radio_power_2026-12-16/power_radio_tracks.pdf) keep each source at the same rest-frame 1.4 GHz luminosity. Moving from measured delivery to enthalpy changes the numerator. Moving from true age to buoyant age changes the denominator for each lobe. The [time comparison](../../docs/science/assets/supervisor_radio_power_2026-12-16/recovered_power_vs_time.pdf) shows the three clocks alongside the true-age estimate. Only the true-age curve carries the tracer range. Both figures use native lobe pressure. The [pressure comparison](../../docs/science/tracer_pressure_radio_explanation_2026-12-16.md) holds the volume fixed and substitutes the initial atmosphere at the centroid. It gives no estimate of pressure in the evolved rim. <!-- claims: NAT-01 NAT-15 NAT-18 RAD-02 -->

The [full-loss tracks and literature overlays](../../docs/science/full_loss_radio_literature_overlays_2026-12-08.md) show the 19 case-ages at rest-frame 151 MHz and 1.4 GHz. The 151-MHz values extrapolate a short distance below the lowest emitted channel. The 1.4-GHz values interpolate the spectrum at the source redshift. Particle spectra include adiabatic, synchrotron and inverse-Compton losses. The [lossless analytical and particle comparisons](../../docs/science/radio_luminosity_reference_2026-12-07.md) use separate assumptions. Slopes compare the two powers at fixed environment and age.

The [threshold comparison](../../docs/science/assets/tracer_sweep_review_2026-12-15/radio_slopes_by_cut.csv) changes the enthalpy numerator alone. At each of ten thresholds from 0.000001 to 0.0316, the enthalpy-based slope at true age is flatter than the delivered-power slope for all nine matched pairs. Only the 50 Myr cluster pair reverses at 0.1. These 99 entries reuse the same luminosities and nine pairs. <!-- claims: RAD-02 NAT-18 -->

The [source and halo matches](../../docs/science/source_simulation_matching_2026-12-08.md) list all 44 named objects and the assumptions used to associate them with the four simulation cases. Catalogue X-ray luminosity supplies an approximate halo mass. Four of the 36 usable associations refer to a shared parent halo and eight further sources have only conditional masses. Choosing $M_{500}=0.7M_{\rm halo}$ for the simulation anchors, the logarithmic boundaries between nearest cases are $4.315\times10^{13}\,M_\odot$ and $2\times10^{44}$ erg s$^{-1}$. The comparison uses nominal bipolar kinetic powers for the four labels. All energetics within a simulation still use net injector delivery.

| Radio-power prescription | C-HI | C-LO | G-HI | G-LO |
|---|---:|---:|---:|---:|
| Willott, $f=10$ | 6 | 23 | 1 | 6 |
| Cavagnolo, 1.4 GHz | 14 | 15 | 1 | 6 |

Each row contains the same 36 catalogue-associated sources. The 29 cluster-like hosts give 28, 27, 23, 17 and 14 low-power assignments at Willott $f=1,5,10,15,20$. The Cavagnolo and Willott formulae also differ in slope and frequency. Their aggregate counts can coincide while individual source powers differ. The named comparison includes five poorly confined objects that Cavagnolo excluded from the fitted subsample. All 33 distinct catalogue rows match the HEASARC release on every retained field. [Source-by-source comparison](../../docs/science/assets/draft_revision_2026-12-09/radio/sources.csv) · [Catalogue check](../../docs/science/assets/draft_revision_2026-12-09/radio/mcxc_crosscheck.json)

The convention-matched radio comparison sums $4p_sV_s/t_{\mathrm{buoy},s}$ over both sides and evaluates the Cavagnolo relation at the same rest-frame 1.4-GHz luminosity as the measured mean delivery. Its 1.04–1.86 dex range gives vertical offsets from the mean relation. Cavagnolo's published 0.78-dex scatter is measured perpendicular to the relation. [Paired offsets](../../docs/science/assets/draft_revision_2026-12-09/radio/epochs.csv) · [All four gravity and area choices](../../docs/science/assets/draft_revision_2026-12-09/radio/matched_slopes.csv) · [Stas’s science brief](../../docs/science/assets/cavity_feedback_brief_2026-12-08/cavity_jet_power_science_brief.pdf)

### How much could particle content change the comparison?

The [composition figure](../../docs/science/assets/radio_composition_effect_2026-12-16/composition_power_radio.pdf) changes only the luminosity of the low-power cluster source (C-LO). We hold the external calibration, the lobe pressures, the field, the electron loss histories and every mechanical estimate fixed. G-HI serves as the reference with negligible extra dimming. Holding C-HI and G-LO fixed isolates the C-LO effect. Their compositions remain unknown.

[Croston, Ineson & Hardcastle (2018), §2.2](https://doi.org/10.1093/mnras/sty274) inferred a typical energy ratio $\kappa=u_{\rm nr}/u_e\simeq3.4$ for their FR I sources at $B\simeq0.4B_{\rm eq}$. The equipartition estimate of about 9 uses a different field. [PRAiSE](https://doi.org/10.1093/mnras/stac385) adopts a similarly sub-equipartition field. Our [production calculation](../../docs/science/radio_particle_budget_2026-12-16.md) uses $u_B/u_e=0.03$, injection index 2.2 and $\gamma_{\min}=500$ throughout. None of these choices measures $\kappa$ in a simulated lobe.

For a non-radiating to lepton **pressure** ratio $\chi=p_{\rm nr}/p_e$, holding the field and total pressure fixed leaves a fraction $1/(1+\chi)$ of the original lepton pressure. We scale the luminosity by this fraction. A common relativistic equation of state gives $\chi=\kappa$. Assigning the same **energy** ratio to non-relativistic monatomic gas instead gives $\chi=2\kappa$, since $p_{\rm nr}=2u_{\rm nr}/3$ and $p_e=u_e/3$. The latter row tests a different assumption. Inferring $\kappa$ from a given observed pressure deficit under a different equation of state would require solving for it again.

| Cluster pair at 30 Myr | Cavagnolo mean / C-LO delivery power | Cavagnolo mean / C-LO native buoyant power | Slope for $D/t$ | Slope for $H/t$ | Slope for native buoyant power |
|---|---:|---:|---:|---:|---:|
| Original luminosities | 23.3 | 52.4 | 0.933 | 0.810 | 0.916 |
| C-LO luminosity divided by 4.4 | 7.65 | 17.2 | 0.719 | 0.624 | 0.706 |
| C-LO luminosity divided by 7.8 | 4.98 | 11.2 | 0.661 | 0.573 | 0.648 |

Here $H=2.5pV$. Native buoyant power sums $4p_sV_s/t_{{\rm buoy},s}$ over the two sides. Each scenario compares the same pair. The [Cavagnolo mean](https://doi.org/10.1088/0004-637X/720/2/1066) scales as $L_\nu^{0.75}$ at fixed frequency. Dimming both sources by the same factor would preserve their luminosity ratio and all three slopes. Dimming only the weaker member increases the denominator of each slope by the same amount, leaving the ratio of the $H/t$ and $D/t$ slopes unchanged. <!-- claims: RAD-02 RAD-04 -->

The [tracer-weight check](../../docs/science/radio_tracer_weight_check_2026-11-23.md) illustrates a separate effect. In the 45° G-HI view at 20 Myr, replacing the tracer multiplier by unity raises the interpolated rest-frame 1.4 GHz luminosity by a factor of 4.82. This one-view result measures how the emissivity weighting affects the spectrum. It cannot identify a missing pressure fraction. We apply no second tracer weight. Keeping $u_B/u_e$ fixed while reducing $u_e$ would also change the field and would require recalculating the radiative losses. <!-- claims: RAD-01 RAD-04 -->

[Assumptions and figure](../../docs/science/radio_composition_effect_2026-12-16.md) · [All 57 entries](../../docs/science/assets/radio_composition_effect_2026-12-16/illustrative_points.csv) · [All 27 paired slopes](../../docs/science/assets/radio_composition_effect_2026-12-16/paired_slopes.csv) · [Independent reconstruction](../../tests/test_radio_composition_replay.py)

## Figure and table reproduction

The exploratory [jet-head profiles](../../docs/science/head_tracer_pressure_2026-12-15.md) remain under physical review. We draw no estimate of energy in shocked gas from them.

The following checks use the public tracer, clock, cavity and radio tables. The ellipse check rebuilds the adoption decision without requiring private images or fitted outlines.

```sh
uv run --no-sync python scripts/science/check_tracer_implications.py
uv run --no-sync python scripts/science/release_peak_ellipse_scores.py
uv run --no-sync python -m pytest -q tests/test_radio_composition_replay.py
```

From the repository root, the following commands regenerate the three article figures from the public measurements and development maps, then build the review PDF and DOCX.

```sh
.venv/bin/python scripts/science/plot_native_component_comparison.py
.venv/bin/python scripts/science/plot_native_clock_powers.py
.venv/bin/python scripts/science/plot_projection_and_enthalpy.py
make manuscript-draft
```
