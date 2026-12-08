# How much jet feedback does cavity enthalpy measure?

Revised 3 December 2026 for Barry’s discussion with Stas and Patrick. Stas’s latest comments, relayed by Barry, connect the native energy and age measurements through jet power, put the energetic cost of incomplete X-ray recovery in section 5, and ask which physical conditions make enthalpy a useful proxy in section 6. The abstract draws on supported measurements. The axial shock comparison remains in the proposed supplement pending Patrick’s assessment. [Stas’s original direction](2026-11-30-energetics-first-paper-scope.md) · [Claude’s 28 November draft](2026-11-28-reviewed-abstract-and-scope.md) · [Claims ledger](../../../claims/claims.yaml)

## Abstract

How much energy and power can we infer from the cavities a radio jet inflates? In four hydrodynamic simulations of bipolar jets in cluster and group atmospheres, we compare lobe enthalpy with the net energy delivered by the injector. We divide each lobe’s enthalpy by its estimated age and compare the sum with mean power delivered over the true age. We examine 19 case-ages spanning 10–50 Myr, with the high-power group sampled through 40 Myr.

Our single-fluid simulations have adiabatic index 5/3. We integrate 2.5 times pressure over the volume of cells containing more than 0.1% jet material by mass. Lobe enthalpy accounts for 45–48% of delivery in the high-power cluster and 40–43% in the high-power group. The low-power fractions span 58–99% and 54–68%, respectively. The literature convention of four times pressure times volume raises every estimate by 60%. Near agreement in the low-power cluster depends on the lobe edge. At 50 Myr, tightening the tracer cut to 1% lowers its fraction from 99% to 77% by excluding mixed gas near its original pressure.

At 30 Myr, thermal gains outside the lobe edge and inside the sphere enclosing gas moving at least 100 km/s amount to 31–91% of delivery across cases. These gains compare the same cells before and after jet activity, while the enthalpy integral measures the current lobe. Paired restarts isolate a numerical entropy update that affects the energy budget at 10–12 Myr. Its effect on later lobe enthalpies remains unmeasured.

Sound-crossing, buoyant-rise and refill prescriptions overestimate the source age on every lobe side. For the first two, each centroid's mean outward speed exceeded the clock's assumed speed. Sound crossing comes closest throughout the low-power cluster, buoyant rise throughout the high-power group; the remaining runs switch from one to the other. The closest clock overestimates age 1.3–5.5-fold. Its power, 8–72% of mean delivery, rises with age.

In one viewing direction, restricting emission to within 10 kpc of the midplane raises the median fraction of lobe area dimmed by more than 5% from 42% to 91% in 18 case-ages. Across 108 held-out sides, the two image-only rules give median inferred-to-native volume ratios of 0.16 and 0.51. Using each side’s true mean pressure gives the same median enthalpy ratios. Neither rule meets the coverage requirement for estimating power on any side. Measuring density and temperature across bright rims could constrain the energy transferred to shocked gas by high-power group jets.

## Section outline for scope agreement

1. **Introduction.** Ask how much jet energy and mean power observers can infer from a pair of cavities. Start with known lobe pressures, volumes and source age. Then introduce the dynamical clock and X-ray outline as quantities observers must estimate.
2. **Simulations and energy reference.** Define the injector delivery, tracer edge, pressure integral and gravitational potential. Establish the boundary contribution from whole-grid storage and face transport. The 10–12 Myr switch experiments isolate a numerical energy change. The outer-region comparison measures change from all causes beyond twice the tracer radius. In C-LO at 50 Myr, moving 40 kpc inside the faces still leaves a 3.81% loss relative to delivery. At 50 kpc the small values have one native reading. The excluded central region contains most of the no-jet controls’ own change. Put the numerical comparison and its outstanding repeat in the supplement. [Outer-region measurements](../../science/matched_region_drift_2026-12-01.md) · [Delivery and limits](../../science/native_delivery_restatement_2026-11-21.md) · [Switch experiments](../../science/low_power_entropy_result_2026-11-23.md)
3. **How much delivered energy does native lobe enthalpy recover?** Compare the two lobes’ combined enthalpy $H$ with cumulative net injector delivery $D(t)$ in all four runs. Use $2.5pV$ first and $4pV$ as the literature comparison. With the true age on both sides of the comparison, $H/D(t)$ is also the recovered fraction of mean jet power. Figure 1 pairs those trajectories with ambient thermal gains at a stated tracer cut. Explain the low-power cluster’s dependence on the lobe edge. Use signed thermal, kinetic and gravitational changes to locate energy, including in its outer shell. Quote the G-HI ambient–lobe ordering only at the two measured cuts. [Native fractions and tracer cuts](../../science/native_delivery_restatement_2026-11-21.md) · [Partition](../../science/four_case_energy_partition_2026-11-26.md) · [Transport and aperture stocks](../../science/four_case_aperture_transport_2026-11-26.md)
4. **How much jet power do enthalpy and a dynamical clock recover together?** At each of the 19 case-ages, sum the powers of the two lobe sides, $H_+/t_+ + H_-/t_-$, and compare with measured mean jet power $D(t)/t$ over the true age $t$. Tabulate all 57 estimates for sound crossing, buoyant rise and refill. Identify the closest clock by its agreement with true age and explain the ordering by case and stage. In the high-power group at 30 Myr, native enthalpy is 40.4% of delivery. Even the closest clock, buoyant rise, gives an effective age of 95 Myr for the pair and a power of 12.8% of mean delivery. In the low-power cluster at 50 Myr, enthalpy reaches 98.6% at the primary tracer cut, yet the closest clock yields 72.1% of mean delivery. [Case-by-case ages and powers](../../science/dynamical_ages_by_case_2026-12-01.md) · [Side clocks and bipolar calculation](../../science/native_cavity_clocks_2026-11-28.md)
5. **How does X-ray cavity recovery affect inferred enthalpy and power?** In a follow-up calculation on all 108 held-out sides, including empty outlines, the median inferred-to-native volume ratios are 0.164 for seed/grow and 0.508 for the radial outline. Giving both volumes the same mean pressure on each side yields the same median enthalpy ratios. Holding the side’s age fixed carries its volume error through to power. Explain how line-of-sight light hides genuine cavity volume and how false exterior area can make a revolved volume too large. The slab comparison isolates the depth effect in one viewing direction. An observer would also need a pressure estimate and a clock derived from the outline. Neither image-only rule qualified on any side under DET-05, so the end-to-end X-ray enthalpy and power entries are unmeasured. [Held-out volume and area results](../../science/heldout_xray_results_2026-11-24.md) · [Physical dimming](../../science/four_case_midplane_slab_results_2026-11-26.md)

   Put the detector details in the supplement. In the six case-ages where both initial controls were empty, the median coverage gains were 1.0 and 0.4 percentage points for the two slab depths. C-HI/10 gained 7.8 points in the thin slab. The other 12 case-ages had false initial outlines. [Slab controls](../../science/slab_velocity_backgrounds_2026-12-01.md)
6. **When does enthalpy trace jet input, and what could improve the estimate?** Consider a well-defined cavity inflated slowly against roughly constant ambient pressure. Its enthalpy can approximate jet input when most of the energy supplies the lobe’s internal energy and the work of displacement. In the low-power cluster, apparent agreement depends on how much mixed gas near its original pressure is counted as lobe. Rapid expansion can drive and heat surrounding gas beyond the work needed to displace it slowly. In the high-power group, the lobes account for only 40–43% of delivery as enthalpy even with known geometry. Use the measured thermal, kinetic and gravitational changes to locate energy outside the lobes. The share of ambient heating due to shocks remains open. [Native fractions](../../science/native_delivery_restatement_2026-11-21.md) · [Energy partition](../../science/four_case_energy_partition_2026-11-26.md)

   For a high-power group jet, a bright rim offers a test. Measure density and temperature on both sides to identify a shock and estimate the excess energy of the swept gas relative to its upstream state. Compare cavity internal energy plus inferred shock energy with delivery so that expansion work is counted once. NGC 5813 provides an observational example of this accounting. Whether it improves the estimate in G-HI remains to be measured. Limit conclusions to the four simulated histories and the measured 10–12 Myr intervention. [Randall et al. on cavities and shocks in NGC 5813](https://doi.org/10.1088/0004-637X/805/2/112) · [Restart measurements](../../science/low_power_entropy_result_2026-11-23.md)

**Proposed supplement on axial shock measurements.** Describe the 6-Myr high-power cluster example and show how the strength test samples the heads. It accepts all 38 with propagation Mach above 1 and at most 1.5, and only 10 of 121 above Mach 3. The four-run ordering of Mach and enthalpy shortfall follows power and atmosphere even before applying the test. The within-run relationship remains open. Patrick’s review will address whether the density bands dilute the stronger jumps and whether the positions track the same front. The earlier three-dimensional shock-energy test stays parked. [Head comparison](../../science/axial_head_tracks_2026-12-01.md) · [Worked example for Patrick](../../science/assets/axial_head_tracks_2026-12-01/first_qualified_example.zip)

Barry will take the revised abstract and outline back to Stas and Patrick for scope agreement before section drafting. The proposed shell measurement is a discussion item. Patrick’s assessment of the existing axial sampling remains open. The article will credit the human and AI contributions and link the supporting evidence.

## 7 December addendum: short radio-power comparison

Stas requests a brief main-text discussion in section 6 connecting the energy
and dynamical-age biases to literature Q_jet versus L_radio relations. Use
the four existing runs and different ages, with Shabala & Godfrey (2013)
equation 4 as a lossless reference. Compare true power, native enthalpy over
true age, then enthalpy over each dynamical proxy on the same radio diagram.
Test power-dependent flattening at matched environment/age, environment
offsets at matched power/age and changes along each age track. Distinguish
clock-induced slope changes from scatter; keep spectral-age inference out.
This remains a compact interpretation of the energetics, not a replacement
for the energetics-first structure or a universal four-simulation calibration.
The resulting section 6 discussion paragraph, staged plot and matched table
are ready for scope review. Enthalpy reduces the high/low power contrast at
all nine matched ages and environments, but the clock can reverse the slope
bias. Six pairs also have measurable pressure jumps on matching hemispheres.
The signed energy deficits and the pressure data constrain the comparison;
the fraction of the deficit due to shocks is still unmeasured. Patrick’s
assessment of the density-based head selection and averaging bands remains
open. The 400-word abstract above predates this comparison.
[Discussion paragraph, plot and handover](2026-12-07-pressure-and-radio-return.md) ·
[Radio analysis request](2026-12-07-cavity-power-radio-bias-comparison.md) ·
[Pressure method decision](2026-12-07-pressure-jump-mach-primary-request.md)

**Particle-content clarification, 7 December.** Discuss power-dependent
particle content and Willott's f-factor alongside the enthalpy and age
biases in this short radio-power comparison. Fixed particle content need
not be a universal normalisation: composition/entrainment correlated with
power, atmosphere or age can alter the slope and scatter. Our single-fluid
runs provide no measurement of f(Q); keep this uncertainty separate from
their fixed-emission baseline. A cited paragraph is now in the manuscript
discussion. The [radio-comparison handover](2026-12-07-cavity-power-radio-bias-comparison.md)
records the distinction between the aggregate f-factor, tracer membership
and the non-radiating particle energy fraction.

## 8 December approval and presentation direction

Stas approves the working section order, with a concluding section after
the discussion. He finds the detailed prose too dense for an astrophysics
paper and requests a science-led rewrite, using first-authored papers by
Shabala, Yates-Jones, Cavagnolo and Birzan as structural and presentation
examples. This is approval of the outline, not the existing abstract or
paragraphs. Keep energy -> dynamical clocks -> X-ray recovery, with the
short radio-power comparison in the discussion. The [supervisor handover](2026-12-08-approved-outline-and-writing-direction.md)
records six cited examples, concrete writing guidance and the requested
next draft for Barry. Detailed numerical qualifications remain in force.
