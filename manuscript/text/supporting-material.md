# Supporting material for *How well do X-ray cavities measure the energy and power of radio jets?*

## Simulations and delivered energy

The production calculations contain 201 fluid snapshots saved about 1 Myr apart. The paper compares 19 epochs with measured native lobe geometry and radio emission. The initial atmospheres, finite-volume scheme, actual output times and six-face measurements are documented with the [energy partition](../../docs/science/four_case_energy_partition_2026-11-26.md). The [injector history](../../docs/science/production_injector_histories_2026-11-21.md) separates the fluxes through the jet cones and the rest of the maintained sphere, signed towards freely evolving gas. The [delivery comparison](../../docs/science/native_delivery_restatement_2026-11-21.md) gives the primary reconstruction, the alternative spatial and time rules, and the denominator for each native enthalpy.

Subtracting the initial energy in the same cells gives thermal, kinetic and gravitational changes that add across regions. The shell between the two speed-defined radii in the low-power cluster retains 27.4% of delivery at 50 Myr. The associated crossing estimates vary with which radius is held fixed through an output interval. The fixed-volume stocks give the article's shell result. The [transport and mass tables](../../docs/science/four_case_aperture_transport_2026-11-26.md) include both choices and the potential convention. The [outer atmosphere comparison](../../docs/science/matched_region_drift_2026-12-01.md) measures the change from all causes in its sampled regions. Restricting this test to radii beyond twice the lobe radius excludes the central gas where most of the no-jet controls’ own change occurs.

## Lobe edge and numerical energy changes

The [enthalpies at three lobe edges](../../docs/science/assets/native_delivery_review_2026-11-21/threshold_and_lobe_state.csv) show where the nominal enthalpy fraction depends strongly on mixed gas, especially in the low-power cluster. The [ambient thermal-energy tables](../../docs/science/assets/aperture_partition_followup_2026-11-27/native_thermal_partition.csv) compare two full-cell assignments with weighting by tracer fraction. Only the latter shares the thermal change of a mixed cell between its two components. Neither construction separates their temperatures.

The [high-power](../../docs/science/entropy_restart_result_2026-11-22.md) and [low-power paired restarts](../../docs/science/low_power_entropy_result_2026-11-23.md) give the switch-on reproduction controls, solver counters and energy balances at 0.1-Myr intervals. The [high-power lobe comparisons](../../docs/science/entropy_restart_lobes_2026-11-23.md) distinguish the enthalpy gained over the two intervention Myr from the cumulative enthalpy of lobes that share ten earlier Myr. Later exterior balances measure the net change from storage and transport. They do not give later switch-off lobe pressures.

## Ages and powers

The [individual lobe measurements](../../docs/science/assets/native_clocks_2026-11-28/side_clocks.csv) give the volume centroid, ambient gravity and sound speed, two drag-area definitions, pressure integral and three ages. The [57 bipolar powers](../../docs/science/assets/native_clocks_2026-11-28/bipolar_powers.csv) sum the two side powers. The [case-age comparisons](../../docs/science/dynamical_ages_by_case_2026-12-01.md) use the known elapsed time to rank the clocks.

The [gravity and geometry comparison](../../docs/science/buoyant_gravity_bias_2026-12-08.md) distinguishes assumed from measured central dispersions and the frontal area from the area seen sideways. It also reconstructs the published parent-cavity ages and compares their physical sizes with the native lobes. The measured and default dispersions and areas for every member of the later extended sample are not all published. The three synthetic azimuths keep the jet in the plane of the sky.

## X-ray projection and cavity volumes

Figure 3d pairs each inferred outline volume with its own native lobe side. Of the 108 test sides, 78 have the entire native footprint inside 120 kpc and 30 extend past it. These groups differ in age and jet power. The pressure sensitivity uses the undisturbed atmosphere at the centroid. A second diagnostic averages the initial pressure over the entire later lobe mask. Only the former represents the pressure one would assign at a single radius. The tables give both measures and preserve nondetections in the volume comparison. [Side volumes and aperture groups](../../docs/science/assets/draft_revision_2026-12-09/volume/side_volume_ratios.csv) · [Pressure references and derivation](../../docs/science/manuscript_review_response_2026-12-09.md)

The [frozen protocol](../../docs/science/background_refit_blind_protocol_2026-11-11.md) records both backgrounds, thresholds, aperture and scoring rules before the test. The [side scores](../../docs/science/assets/heldout_xray_2026-11-24/scores.csv.gz) include empty outlines. The [held-out analysis](../../docs/science/heldout_xray_results_2026-11-24.md) distinguishes the volume inferred by revolving the outlines from the actual lobe volume behind the selected pixels. Only the former gives the enthalpy ratio in Figure 3 when pressure is supplied. A registered full-depth pass requires sufficient coverage and purity and no aperture contact. Neither image-only method qualified. The separate [G-HI/20 ellipse pilot](../../docs/science/ghi20_peak_ellipse_development_2026-12-07.md) measures performance on development images.

The [G-HI/20 midplane calculation](../../docs/science/ghi20_midplane_slab_results_2026-11-25.md) supplies the two brightness maps in Figure 3. The [other 18 case-ages](../../docs/science/four_case_midplane_slab_results_2026-11-26.md) supply the dimming curves and the comparison between initial light, brightened ambient gas and excavated lobe outside a slab. Undisturbed slab images also test whether smoothing the background can create a spurious outline. The [velocity-based background fits](../../docs/science/slab_velocity_backgrounds_2026-12-01.md) record those controls and their failures.

## Radio luminosities and observed comparison sources

The [full-loss tracks and literature overlays](../../docs/science/full_loss_radio_literature_overlays_2026-12-08.md) show the 19 case-ages at rest-frame 151 MHz and 1.4 GHz. The 151-MHz values extrapolate a short distance below the lowest emitted channel. The 1.4-GHz values interpolate the spectrum at the source redshift. Particle spectra include adiabatic, synchrotron and inverse-Compton losses. The [lossless analytical and particle comparisons](../../docs/science/radio_luminosity_reference_2026-12-07.md) use separate assumptions. Slopes compare the two powers at fixed environment and age.

The [source and halo matches](../../docs/science/source_simulation_matching_2026-12-08.md) list all 44 named objects and the assumptions used to associate them with the four simulation cases. Catalogue X-ray luminosity supplies an approximate halo mass. Four of the 36 usable associations refer to a shared parent halo and eight further sources have only conditional masses. Choosing $M_{500}=0.7M_{\rm halo}$ for the simulation anchors, the logarithmic boundaries between nearest cases are $4.315\times10^{13}\,M_\odot$ and $2\times10^{44}$ erg s$^{-1}$. The comparison uses nominal bipolar kinetic powers for the four labels. All energetics within a simulation still use net injector delivery.

| Radio-power prescription | C-HI | C-LO | G-HI | G-LO |
|---|---:|---:|---:|---:|
| Willott, $f=10$ | 6 | 23 | 1 | 6 |
| Cavagnolo, 1.4 GHz | 14 | 15 | 1 | 6 |

Each row contains the same 36 catalogue-associated sources. The 29 cluster-like hosts give 28, 27, 23, 17 and 14 low-power assignments at Willott $f=1,5,10,15,20$. The Cavagnolo and Willott formulae also differ in slope and frequency. Their aggregate counts can coincide while individual source powers differ. The named comparison includes five poorly confined objects that Cavagnolo excluded from the fitted subsample. All 33 distinct catalogue rows match the HEASARC release on every retained field. [Source-by-source comparison](../../docs/science/assets/draft_revision_2026-12-09/radio/sources.csv) · [Catalogue check](../../docs/science/assets/draft_revision_2026-12-09/radio/mcxc_crosscheck.json)

The convention-matched radio comparison sums $4p_sV_s/t_{\mathrm{buoy},s}$ over both sides and evaluates the Cavagnolo relation at the same rest-frame 1.4-GHz luminosity as the measured mean delivery. Its 1.04–1.86 dex range gives vertical offsets from the mean relation. Cavagnolo's published 0.78-dex scatter is measured perpendicular to the relation. [Paired offsets](../../docs/science/assets/draft_revision_2026-12-09/radio/epochs.csv) · [All four gravity and area choices](../../docs/science/assets/draft_revision_2026-12-09/radio/matched_slopes.csv) · [Stas’s science brief](../../docs/science/assets/cavity_feedback_brief_2026-12-08/cavity_jet_power_science_brief.pdf)

## Shock interpretation and figure reproduction

At the weak low-power cluster head at 30 Myr, the pressure jump gives Mach 1.12–1.13 in ambient gas, close to the five-output estimate of the front’s advance (1.12). At the two selected high-power cluster heads the peak-pressure bands give Mach 4.75 and 5.32, compared with fitted advance Mach of 6.88 and 6.63. The high-power group example gives 14.45 against 16.88. All three bands contain tracer-marked gas. Using three outputs to fit the front speed reverses the pressure-to-speed agreement verdict for each of the four examples.

On the 31 early low-power sides with a fitted speed and a face on or inside the tracer tip, every peak band passes the width test and contains tagged gas. Only three have a pressure-to-speed Mach ratio within 0.80–1.25. The proposed bright-rim test would also require the energy deposited across the front. [Pressure windows and tracer fractions](../../docs/science/adaptive_head_sampling_2026-12-09.md) · [Front-speed fits and timing sensitivity](../../docs/science/head_front_speed_check_2026-12-09.md)

From the repository root, the following commands regenerate the three article figures from the public measurements and development maps, then build the review PDF and DOCX.

```sh
.venv/bin/python scripts/science/plot_native_component_comparison.py
.venv/bin/python scripts/science/plot_native_clock_powers.py
.venv/bin/python scripts/science/plot_projection_and_enthalpy.py
make manuscript-draft
```
