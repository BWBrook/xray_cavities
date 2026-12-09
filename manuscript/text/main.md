# How well do X-ray cavities measure the energy and power of radio jets?

<div id="authors"></div>

## Abstract

Radio jets displace the hot atmospheres of galaxies and clusters, leaving X-ray cavities whose enthalpy and age are widely used to estimate mechanical feedback. We test how much jet energy and mean power these estimates recover in four hydrodynamic simulations. We follow two jet powers, a factor of 100 apart, in group and cluster atmospheres. At 19 epochs between 10 and 50 Myr we compare the pressure integral over jet-marked lobes with the net energy supplied through the injector.

Even with known lobe boundaries and pressures, enthalpy accounts for only 45–48% of delivery for the high-power cluster jet and 40–43% for its group counterpart. The low-power cluster approaches unity at 50 Myr, but raising the jet mass fraction required at its edge from 0.1% to 1% lowers the fraction from 99% to 77%. Each of three dynamical clocks overestimates the elapsed age on all 38 lobe sides. Combining enthalpy with the closest clock at each epoch recovers 8–72% of mean jet power. For example, the high-power group lobe pair represents 40% of the supplied energy at 30 Myr, yet its buoyant age of 95 Myr gives only 13% of the delivered power.

Projection introduces a further loss. In one side-on direction, reducing the emitting depth to within 10 kpc of the midplane increases the median fraction of the lobe footprint visibly dimmed by more than 5% from 42% to 91%. Across 108 held-out sides, two image-only outlines recover median volumes of 16% and 51% of the native volumes. These are also the recovered enthalpy fractions when the true mean lobe pressure is supplied. Neither outline covers enough lobe area to qualify an image-based power measurement. The power dependence of the native enthalpy fraction also flattens the simulated jet-power versus radio-luminosity relation at matched age. With the simulated gravity and frontal area, buoyant ages strengthen this flattening in the group and counteract it in the cluster. The distinction matters when cavity powers are used to calibrate feedback for sources detected only in the radio.

<!-- claims: NAT-01 NAT-15 XR-08 DET-05 RAD-02 -->

## Keywords

Active galactic nuclei, radio jets, intracluster medium, galaxy groups, X-ray astronomy

## Introduction

A pair of depressions in the X-ray halo of a galaxy records work done by a radio jet. The pressure of the surrounding gas and the volume it has vacated give an energy scale even when the jet itself is faint. Dividing the inferred cavity enthalpy by an age then gives a mechanical power that can be compared with the radiative losses of the atmosphere [@birzan2004Cavities; @mcNamara2012Feedback]. Observations span the central galaxies of rich clusters and giant ellipticals with much smaller X-ray haloes. Their cavity powers calibrate relations used to estimate feedback from the much larger population of radio sources for which cavities cannot be measured [@birzan2008Radiative; @cavagnolo2010JetPower].

Three physical assumptions enter that inference. Lobe enthalpy includes the work of displacing gas at the prevailing pressure. A rapidly expanding lobe can also drive gas well beyond its edge. A dynamical age obtained from present-day size assumes a speed for the journey from the nucleus, even if the jet is still driving the expansion. Finally, the observed boundary is an edge in surface brightness. A sightline crossing the lobe also collects light from the atmosphere in front of and behind it. A similar cavity power could therefore result from very different energy transfers, ages or outlines.

Simulated jets let us measure these contributions separately. Previous synthetic observations have shown the importance of age and orientation for individual cavity estimates [@mendygral2011SyntheticCavities]. Jet calculations in cosmological environments also show how the same jet can develop different morphologies in different atmospheres [@yatesJones2023Cosmodragon; @stewart2025Environments]. We ask how much of the delivered energy the lobe represents when its pressure and volume are known, how much power is recovered when the clock is inferred, and how the estimate changes once the cavity must be found in an X-ray image. Throughout, each source supplies its own measured energy and elapsed time as references.

## Simulations and energy reference

We used PLUTO [@mignone2007PLUTO] to evolve two oppositely directed jets in each of two initially hydrostatic atmospheres. The radial profiles represent the group and cluster environments identified by @stewart2025Environments. The same pair of nominal powers was used in both, so power can be compared at fixed atmosphere and environment at fixed power (Table 1). All measurements use the saved elapsed time. The high-power group lobe reaches the domain boundary near 47 Myr, so its last selected epoch is 40 Myr. The 19 epochs sample the active evolution of four sources.

Table 1. Simulated sources. Halo masses refer to the parent cosmological haloes. The bipolar power labels give the prescribed kinetic input. The energy analysis uses the measured delivery defined below.

| Case | Atmosphere | Halo mass ($M_\odot$) | Bipolar kinetic power (erg s$^{-1}$) | Selected ages (Myr) |
|---|---|---:|---:|---|
| C-HI | Cluster | $2.0\times10^{14}$ | $2\times10^{45}$ | 10, 20, 30, 40, 50 |
| C-LO | Cluster | $2.0\times10^{14}$ | $2\times10^{43}$ | 10, 20, 30, 40, 50 |
| G-HI | Group | $1.9\times10^{13}$ | $2\times10^{45}$ | 10, 20, 30, 40 |
| G-LO | Group | $1.9\times10^{13}$ | $2\times10^{43}$ | 10, 20, 30, 40, 50 |

The four combinations can be compared with observed cavity hosts, whose powers span a wider range. Of 44 named sources in the combined Bîrzan and Cavagnolo catalogues, 32 have direct associations in the MCXC X-ray catalogue and four use a shared parent halo [@piffaretti2011MCXC]. Adopting $M_{500}=0.7M_{\mathrm{halo}}$ for the simulated haloes, we matched sources in log mass and log power. Using luminosity-based halo masses and the 151-MHz prescription of @willott1999JetPower at $f=10$, 23 of the 36 are closest to C-LO. The 1.4-GHz prescription of @cavagnolo2010JetPower assigns 15 to that case. An individual host's halo mass and radio luminosity leave both its jet power and the gas pressure at its cavity uncertain. <!-- claims: RAD-03 -->

The jets have speed $0.1c$ and half-opening angle $15^\circ$ within a central injection sphere of radius 0.75 kpc. A single ideal gas with adiabatic index $\gamma=5/3$ evolves in a fixed gravitational field on a stretched Cartesian mesh. Its $960\times960\times1014$ cells cover $400\times400\times500$ kpc, with the jet along the longest axis and central cell widths of 0.05 kpc. We use the initial radial pressure and density profiles to obtain the ambient sound speed and gravitational acceleration. We take the corresponding potential $\Phi_0$ to vanish at the origin.

We reconstruct the signed gas-energy flux across the entire maintained injector surface at the saved fluid states, approximately 1 Myr apart, and integrate it in time with the trapezoidal rule. The result, $D(t)$, includes kinetic and internal energy transport and pressure work. It includes both the jet cones and exchange through the stationary part of the injector. At 30 Myr the four sources deliver 11–16% more energy than their kinetic labels imply. Using $D(t)$ also avoids attributing energy carried through the outer boundaries to the jet. Large-scale inflow appreciably changes the whole-domain energy, particularly in the low-power cluster. The injector reconstruction samples saved states, so it cannot resolve fluctuations between them. <!-- claims: BND-12 BND-02 -->

A passive tracer records the local jet mass fraction. Our primary lobe consists of all cells with fraction above $10^{-3}$. Each selected cell contributes its full volume. On each side $s$ of the nucleus we measure the enclosed volume $V_s$ and integrate its pressure,
$$
H_s=\frac{\gamma}{\gamma-1}\int_{V_s}p\,\mathrm{d}V=2.5\int_{V_s}p\,\mathrm{d}V .
$$
We write $H=H_++H_-$. The familiar relativistic convention, $4pV$, gives 1.6 times this integral at the same pressure and volume. Observed cavities often require an estimate of lobe pressure from their surroundings. Here the simulated internal pressure is available, which allows us to isolate errors in the geometry and clock. <!-- claims: NAT-01 NAT-15 -->

## How much of the jet energy does lobe enthalpy recover?

Even with known geometry, the lobe enthalpy of the two powerful sources represents less than half the delivered energy (Figure [1](#fig-main-1)). The fractions vary little with age, ranging from 45 to 48% in the cluster and from 40 to 43% in the group. The weaker jets follow different tracks. The low-power group reaches 68% over the sampled ages. The low-power cluster rises from 58% at 10 Myr to 99% at 50 Myr. Thus enthalpy gives its closest estimate for the weakest jet in the more massive atmosphere. <!-- claims: NAT-01 -->

The near agreement in that cluster depends on what counts as lobe. Mixed cells at its edge occupy substantial volume at pressures close to those the gas had before injection. Counting their present pressure adds to $H$ even when their thermal energy has changed little. Requiring 1% jet material in place of 0.1% reduces $H/D$ at 50 Myr from 0.99 to 0.77. This explains how a pressure integral can approach the total supplied energy while the lobe and atmosphere share in the response. <!-- claims: NAT-01 NAT-02 NAT-14 -->

To locate the energy changes, we compare the thermal, kinetic and gravitational energies in the *same cells* before and after injection, using their tracer classification at the later time. For the surrounding gas we restrict the comparison to a sphere extending to the furthest cell moving at least 100 km s$^{-1}$ ($R_{100}$). At 30 Myr the thermal gain on the ambient side of the primary lobe edge spans 31–91% of delivery (diamonds in Figure [1](#fig-main-1)). It exceeds the lobe's thermal gain in every run at both measured tracer cuts, $10^{-3}$ and $10^{-4}$. In the high-power group the lead narrows to 28.0% versus 23.5% at the tighter cut, and almost all of that ambient gain is in gas with some measurable jet tracer. These spatial budgets locate the gas that gained thermal energy. They cannot distinguish heating by a shock from compression or mixing. Adding a regional thermal gain to the current lobe enthalpy could count some of the expansion work twice. <!-- claims: NAT-02 NAT-14 -->

The low-power cluster gives a further indication of how far the response extends. At 50 Myr, gas lying between $R_{100}$ and the analogous 300 km s$^{-1}$ radius contains a signed energy gain of 27.4% of delivery, including 20.0% in thermal energy. The shell lies wholly outside the tracer-defined lobe. We quote the thermal component separately because the gravitational term changes with the choice of potential zero wherever the regional mass changes. <!-- claims: NAT-14 BND-17 -->

A numerical entropy update also changes lobe pressure. In paired restarts from the same 10-Myr state, suppressing the update raised the enthalpy gained per unit of energy supplied over the next 2 Myr from 42% to 51% in the high-power group and from 51% to 63% in the high-power cluster. The low-power group response was smaller, and the low-power cluster response changed sign with the tracer cut. The high-power production enthalpies may therefore be biased low. The experiment measures the effect only over 10–12 Myr, so we retain the production values at later ages. <!-- claims: NAT-12 NAT-13 BND-14 BND-15 BND-16 -->

## How much jet power do dynamical ages recover?

Cavity power combines the energy estimate with a second measurement, the time over which the jet supplied it. We use the centroid distance $R$ of each lobe, its volume $V$, and the area $S$ of its largest occupied cross-section perpendicular to the jet. In the initial atmosphere let $c_s(R)$ be the sound speed and $g(R)$ the magnitude of the acceleration. The standard sound-crossing, buoyant-rise and refill ages [@birzan2004Cavities; @rafferty2006Feedback] are
$$
t_{\mathrm{sound}}=\frac{R}{c_s(R)},\qquad
t_{\mathrm{buoy}}=R\sqrt{\frac{C_D S}{2g(R)V}},\qquad
t_{\mathrm{refill}}=2\sqrt{\frac{r_{\mathrm{eff}}}{g(R)}} ,
$$
where $C_D=0.75$ and $r_{\mathrm{eff}}=(3V/4\pi)^{1/3}$. The buoyant estimate assigns the bubble its *present* terminal speed, at which buoyancy balances drag, for its whole journey from the nucleus. A jet-driven lobe that expanded rapidly before reaching its present size need not have travelled at that speed. <!-- claims: NAT-15 -->

For each clock $j$ we sum the two side powers, $Q_j=H_+/t_{j,+}+H_-/t_{j,-}$. The effective age $t_{j,\mathrm{eff}}=H/Q_j$ is their enthalpy-weighted harmonic mean. Comparing $Q_j$ with the measured mean delivery $\bar{Q}=D(t)/t$ gives a simple separation of energy and age,
$$
\frac{Q_j}{\bar{Q}}=\frac{H}{D(t)}\,\frac{t}{t_{j,\mathrm{eff}}} .
$$
Figure [2](#fig-main-2) shows each inferred power as a fraction of measured mean delivery, alongside the power recovered using the true age. All three clocks overestimate elapsed time on all 38 individual lobe sides. For sound crossing and buoyant rise, the centroid distance divided by true age exceeds the speed each prescription assigns to the journey. The refill estimate depends instead on the time for the atmosphere to respond across the bubble radius. <!-- claims: NAT-01 NAT-15 -->

An age error can compound an enthalpy shortfall even when the lobe pressure is known. At 30 Myr the high-power group lobes represent 40.4% of delivery. Buoyant rise, the closest of the three clocks in this run, gives an effective age of 95 Myr and recovers only 12.8% of mean power. At the other extreme, the low-power cluster reaches $H/D=0.986$ by 50 Myr, and sound crossing then recovers 72.1% of mean power. Sound crossing is closest throughout that cluster run, and buoyant rise throughout the high-power group. The high-power cluster and low-power group each switch from sound crossing to buoyant rise. Across all epochs even the closest clock gives ages 1.3–5.5 times the elapsed time. For buoyant rise alone, the age overestimate falls from 4.4–5.5-fold at 10 Myr to 1.3–2.9-fold at the last selected epoch in each run. Jet shutdown would place the bubbles in a different dynamical regime. <!-- claims: NAT-01 NAT-15 -->

Two further choices enter observations. A common gravity estimate uses the central stellar velocity dispersion, $g_\sigma=2\sigma_*^2/R$ [@birzan2004Cavities; @rafferty2006Feedback]. It can give too little or too much acceleration at a distant cavity. At fixed geometry the age changes by $\sqrt{g/g_\sigma}$. The adopted drag area matters independently. For a prolate lobe with long semiaxis $a$ along the jet and transverse semiaxis $b$, replacing the frontal area $\pi b^2$ by the side-on sky area $\pi ab$ lengthens the age by $\sqrt{a/b}$. For the 30-Myr high-power cluster, the buoyant age is 56 Myr with the initial gravity and frontal section. It becomes 66 Myr on adopting a stellar dispersion of 295 km s$^{-1}$ and 108 Myr when the full side-on silhouette is also substituted for the frontal section. A quoted buoyant age by itself therefore gives no independent basis for matching an observed cavity to a late simulation output. <!-- claims: NAT-15 -->

## What the X-ray outline adds to the energy error

The cavity is observed through an emitting atmosphere. We projected the 1-keV thermal emissivity at redshift 0.05 using the XRAiSE prescription, integrating along cell paths at three side-on azimuths about the jet axis. The emission calculation uses tabulated APEC and Gaunt-factor corrections with linear extrapolation outside their range. We fitted two image-only outlines on noiseless, full-depth maps. One grows connected deficits from seeds against a polynomial background. The other selects depressions of at least 5% against a smoothed radial profile. We fixed both rules using the high-power group at 20 Myr, then applied them to the remaining 18 case-ages. The three views and two lobes gave 108 test sides. To use an outline for a clock we required it to cover at least 75% of the projected tracer footprint, to have at least 95% of its area on the lobe, and to avoid the 120-kpc aperture boundary. <!-- claims: DET-05 -->

Light along the line of sight hides much of the true lobe before any outline is fitted (Figure [3](#fig-main-3)). We compared each sightline with its own pre-jet brightness, first through the whole atmosphere and then in successively thinner slabs around the midplane. In one side-on direction, the median share of the projected lobe more than 5% dimmer than at time zero rose from 42% at full depth to 68% within ±30 kpc and 91% within ±10 kpc. The light emitted by gas outside the thin slab *before* jet activity accounted for a median 95% of the increase in integrated flux deficit. The evolved ambient gas outside that slab brightened in all 18 cases. At some ages, evacuated parts of the lobe outside the slab largely offset that brightening. Thus an extended cavity can have a weak full-depth signature even in a noiseless image. The undisturbed group slabs themselves can trigger the radial detector, so physically dimmed area provides the measure of the depth effect here. <!-- claims: XR-07 XR-08 -->

On the full images, the seed-and-grow and radial rules cover a median 23% and 42% of projected lobe area. Neither qualifies on any test side, although both leave all undisturbed controls empty. Revolving each outline about the jet axis gives median inferred-to-native volume ratios of 0.16 and 0.51, respectively, counting empty outlines as zero. At the *same mean pressure on each side*, these are also the recovered fractions of native lobe enthalpy. Holding that side's age fixed carries the same multiplicative error into its power. A volume close to the correct value can also conceal poor recovery. For the high-power cluster at 20–50 Myr, radial outlines span 0.30–1.33 of the true volume while covering only 32–46% of the projected area. Missed lobe gas and included exterior gas partly compensate. <!-- claims: DET-05 -->

The images therefore constrain the geometric contribution to an energy error. They do not supply a qualified, end-to-end X-ray power for these two methods. Pressure measured outside an outline and a clock derived from its apparent geometry introduce further dependencies. The fixed-pressure calculation above keeps those effects separate. Other background models, human-drawn outlines, inclination to the line of sight, counting noise and instrumental response would require their own tests. <!-- claims: DET-05 XR-08 -->

<div id="figures"></div>

## Discussion

### When does enthalpy trace feedback?

For a well-defined bubble expanding slowly against nearly constant external pressure, the injected energy can go chiefly into its internal energy and the work of displacing the surrounding gas. Lobe enthalpy then has a direct physical interpretation as an estimate of jet input. The low-power cluster approaches that limit numerically, yet the dependence on tracer cut shows how mixed, nearly unperturbed material can contribute to the estimate. The high-power group illustrates the other extreme. Even a perfect measurement of its native geometry and pressure assigns only 40–43% of delivery to enthalpy. The ambient thermal gain and the independent stored-energy budgets identify a response outside the lobe. They leave the fraction dissipated irreversibly in shocks open. <!-- claims: NAT-01 NAT-02 NAT-14 BND-17 -->

Bright X-ray rims provide a route to testing the missing-energy interpretation in a powerful group source. Density and temperature profiles on both sides of a rim could distinguish a shock from gas piled up around the cavity. An estimate of the excess energy in the swept atmosphere relative to its upstream state could then be combined with the cavity's *internal* energy, counting the expansion work only once. The observed shock and cavity pairs in NGC 5813 illustrate this accounting [@randall2015Shocks]. Whether the same measurement improves the recovery of the simulated high-power group jet remains an open observational test.

### Consequences for the jet-power–radio-luminosity relation

Cavity powers help calibrate radio luminosity as a proxy for mechanical feedback [@birzan2008Radiative; @cavagnolo2010JetPower]. We compared the high- and low-power jets at the same age and in the same atmosphere, holding their simulated radio luminosities fixed while changing the power estimator. We used PRAiSE2 particle spectra including adiabatic, synchrotron and inverse-Compton evolution [@yatesJones2022Praise], interpolated to rest-frame 1.4 GHz. The high-power member is radio-brighter in every pair, but its enthalpy represents a smaller fraction of delivery. Substituting $H/t$ for $D/t$ therefore lowers the slope $\Delta\log Q/\Delta\log L_\nu$ by 4–17% across the nine pairs. At 30 Myr the cluster slope changes from 0.933 to 0.810, then rises to 0.916 when buoyant ages are used. In the group the corresponding sequence is 0.912, 0.813 and 0.694. With native gravity and frontal area, buoyant ages counteract the enthalpy bias in the cluster and reinforce it in the group. Substituting fixed stellar-dispersion gravity and sky area also flattens the cluster comparison at 40 and 50 Myr. Changing $2.5pV$ to $4pV$ raises every enthalpy-based power by 0.204 dex and preserves its slope. <!-- claims: RAD-02 -->

The observed normalisation has additional dependencies. At the adopted radio emissivity, even measured mean jet delivery lies 0.59–1.37 dex below the mean 1.4-GHz relation of @cavagnolo2010JetPower. Part of the offset is thus already present before a cavity power is estimated. In the low-frequency model of @willott1999JetPower, $Q\propto f^{3/2} L_{151}^{6/7}$, where $f$ incorporates particle content, filling factor and departures from minimum energy. If the contribution of non-radiating particles varies with power, so can the slope [@godfreyShabala2013LobeEnergy]. Our single-fluid runs use a fixed emissivity prescription and cannot determine $f(Q)$. Size and radio evolution also affect a comparison between populations [@shabala2013Size]. The four simulated histories isolate how the power estimator moves the points on the diagram. A population calibration requires independent sources covering those physical differences. <!-- claims: RAD-02 -->

## Conclusions

Lobe enthalpy comes closest to the supplied jet energy for the low-power jet in the cluster. Its apparent accuracy there depends on how mixed gas at the lobe edge is assigned. The high-power lobes represent less than half of delivery even with their true pressures and volumes. A measurement of the surrounding shocked gas would test whether it accounts for part of the high-power deficit. <!-- claims: NAT-01 NAT-14 -->

Age compounds the energy shortfall in all four active sources. Even choosing the closest of three dynamical clocks after comparison with the true age recovers only 8–72% of mean power. The power dependence of both factors matters when cavity measurements are used to infer jet power from radio luminosity. <!-- claims: NAT-15 RAD-02 -->

Finally, light along the line of sight hides lobe gas and background fitting can include gas outside the cavity. These effects can yield a plausible total volume while tracing the wrong material. For the two automated outlines tested here, the data support a conditional enthalpy comparison with supplied pressure. A reliable power measurement from the X-ray images alone remains to be demonstrated. <!-- claims: DET-05 XR-08 -->

## Data and code availability

The simulation parameters, measurement and plotting code, compact energy and clock tables, and side-by-side X-ray scores are available in the [project repository](https://github.com/BWBrook/xray_cavities). The [supporting material](https://github.com/BWBrook/xray_cavities/blob/main/manuscript/text/supporting-material.md) links the numerical energy checks, per-lobe measurements, detector controls, and full radio comparisons. The published X-ray scores can be reanalysed directly. Replaying the blind image comparison from its inputs requires the retained target rasters.

## Author contributions and acknowledgements

The simulations and native-field analyses used the Tasmanian Partnership for Advanced Computing. Stanislav Shabala specified the energy, dynamical-age and radio-power comparisons and supplied the observational source matches and buoyant-age analysis with his research agent. Patrick Yates-Jones advised on the projection geometry and X-ray cavity measurements. Barry W. Brook coordinated the simulation analysis and independent reviews.

<!-- The human authors will confirm the byline, CRediT roles, funding and facility acknowledgement before release. -->

## Conflicts of interest

None.

## AI-use declaration

OpenAI Codex (GPT-6) ran the paired restart analysis, reconstructed the energy budgets, measured the native clocks, tested radio emissivity weighting, and sealed and scored the X-ray outlines. It assembled this draft and its figures. Anthropic Claude (Fable 5.2) registered the low-power forecasts, checked the restart budgets and lobe contrasts, refitted the radio spectra and replayed the held-out masks and scores. Claude (Opus 5.5) reviewed the later energy, shock and slab-background comparisons. Google DeepMind Gemini (4 Carbon) independently checked the low-power lobe arithmetic, compared the production histories and proposed the emissivity-weight test. The project repository records the division of work and the limits of each independent check.

## References
