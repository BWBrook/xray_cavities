# Axial bow-shock speed and the native lobe enthalpy deficit

The registered strength test accepts **38 of 38** timed heads with propagation Mach above 1 and at most 1.5, and **10 of 121** above Mach 3. Of 394 positive-age lobe sides, 222 yield a timed head and 89 pass the strength test. In 128 of the 129 supersonic failures, density gives the lowest of the three Mach estimates. Patrick’s review concerns whether averaging across the shock dilutes the density jump and how reliably successive positions track the same front. [Pass counts by propagation Mach](assets/axial_head_review_2026-12-01/pass_rate_by_mach.csv) · [Registered sampling](axial_head_protocol_2026-12-01.md)

The runs order C-LO, G-LO, C-HI, G-HI by median Mach over **all 222 timed heads**, including those that fail the strength test. The bipolar $2.5pV$ enthalpy shortfall has that same order at every shared annual output from 8 through 47 Myr. Higher power and the group atmosphere each accompany higher values of both quantities in these four runs. The ordering supplies no independent evidence for an effect of shock strength on the shortfall. The within-run relationship remains unresolved. [Case ordering](assets/axial_head_review_2026-12-01/case_ordering.csv) · [Annual measurements](assets/axial_head_tracks_2026-12-01/annual_sides.csv)

| Run | Positive-age sides | Ambient head located | Centred speed | Strength passes | Still above Mach 1 at half-cell scale | Median passing Mach (range) | Median passing $U_{2.5}$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C-HI | 100 | 56 | 39 | 9 | 9 | 4.17 (3.56–4.81) | 0.520 |
| C-LO | 100 | 49 | 43 | 39 | 5 | 1.18 (1.01–1.63) | 0.198 |
| G-HI | 94 | 74 | 60 | 1 | 1 | 9.78 | 0.569 |
| G-LO | 100 | 88 | 80 | 40 | 38 | 2.46 (1.71–2.99) | 0.323 |

The resolution column asks whether the upstream-relative Mach still exceeds one after shifting the two positions used in the speed estimate by half a local cell in opposite directions. This post hoc sensitivity leaves the frozen pass count at 89. The excess above sonic exceeds this spatial scale on 53 of those sides. Each side uses the **same bipolar energy deficit**, so an age contributes twice to the table medians when both sides pass. Giving each qualifying age equal weight and averaging its two Mach estimates when both qualify preserves the case ordering. [Case coverage, ages and both weightings](assets/axial_head_tracks_2026-12-01/case_summary.csv)

C-HI passes at six ages from 6 to 14 Myr, with $U_{2.5}$ confined to 0.515–0.530. G-HI yields just one strength, on the negative side at 10 Myr, despite yielding 60 signed speeds. C-LO’s deficit decreases with age throughout the selected measurements. Its within-side rank correlations with Mach are +0.29 and +0.42 (negative and positive sides). In G-LO the two signs differ, −0.27 and +0.26. The cuts favour a head separated from tracer gas, with a resolved upstream band and mutually consistent strength estimates. Weak or blended heads can miss detection, while fast heads can fail jump agreement. These selected epochs in four unreplicated simulations do not establish shock heating as the cause of the enthalpy deficit. [Side-specific results](assets/axial_head_tracks_2026-12-01/summary.json)

![Bipolar enthalpy deficit against qualifying axial Mach, with separate jet sides and points coloured by actual age](assets/axial_head_tracks_2026-12-01/enthalpy_deficit_vs_mach.png)

## Energy at all ages

For each of 197 positive-age outputs, $U=1-H/D$ compares absolute whole-lobe enthalpy with cumulative reconstructed injector gas delivery. A negative value means the estimate exceeds delivery. The initialized time-zero states have $D=0$. The two conventions obey $U_4=1.6U_{2.5}-0.6$ and give identical rank orderings. [Annual native stocks and deliveries](assets/four_case_energy_partition_2026-11-26/snapshots.csv)

| Run | Positive ages | $U_{2.5}$ range | $U_{2.5}$ at 30 Myr | $U_4$ range | Ages with $4pV>D$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| C-HI | 50 | 0.512–0.624 | 0.529 | 0.220–0.399 | 0 |
| C-LO | 50 | 0.014–0.567 | 0.129 | −0.578–0.307 | 39 |
| G-HI | 47 | 0.569–0.668 | 0.596 | 0.311–0.468 | 0 |
| G-LO | 50 | 0.317–0.526 | 0.333 | −0.093–0.242 | 31 |

## How the measurements behave

The primary disk of radius 2 kpc contains 5,024 transverse cells covering 12.56 kpc². Each profile carries native pressure, density, tracer and all three velocity components. Upstream and downstream primitives are volume-weighted separately outside the local tracer edge. The propagation speed uses the adjacent annual positions and their actual times. The Mach uses the current upstream sound speed and signed outward flow. Replacing the current sound speed by that in the same band at time zero changes the 89 passing estimates by at most 4.2%. The tables also give the fixed initial atmosphere at the front radius. The whole lobe enters the outer 50-kpc band at C-HI/44 and G-HI/40. G-HI reaches the axial wall at its last retained state, 47 Myr. G-HI/48–50 and gaps in the trajectories supply no speed estimate. [Full geometry and band sensitivities](assets/axial_head_tracks_2026-12-01/patch_band_sensitivity.csv.gz)

![Head positions, signed propagation speeds and upstream-relative Mach by side and case](assets/axial_head_tracks_2026-12-01/histories.png)

Solid position tracks mark spatially qualified heads. Dotted tracks mark the farthest local gas cell moving outward supersonically in the 2-kpc disk. Larger Mach symbols mark the frozen strength passes. For unique heads seen in both the primary and alternate disks, the median position change is zero in every case at 1 and 4 kpc. Individual changes reach 2.88 kpc. Moving the sampling bands directly next to the discontinuity changes individual propagation Mach estimates by up to 4.13 among the jointly timed positions. [Geometry sensitivity summary](assets/axial_head_tracks_2026-12-01/geometry_sensitivity_summary.csv) · [All four gas-motion diagnostics](assets/axial_head_tracks_2026-12-01/motion_proxies.csv.gz)

**First passing example.** Both C-HI sides first pass at 5.9992 Myr. The negative head moves from 30.66 to 33.88 to 37.08 kpc. The central-epoch tracer edge in the disk is 31.51 kpc. The downstream band spans 32.97–33.57 kpc and the upstream band 34.19–34.81 kpc. The front advances at 3,138 km/s into gas moving outward at 1.6 km/s with a sound speed of 753 km/s. Propagation gives Mach 4.17 (half-cell scale 0.20), pressure gives 3.75 and density gives 2.85. The bipolar deficits are 52.1% and 23.4%. [Public packet with 90 band rows and adjoining native profiles](assets/axial_head_tracks_2026-12-01/first_qualified_example.zip)

**A fast head with unresolved strength.** At G-HI/20 the two primary edges reach 103.20 and 104.09 kpc. The 19–21 Myr displacements imply Mach 8.58 and 8.65, with half-cell scales 1.07 and 1.08. Pressure gives 6.28 and 5.98, while density gives 2.89 and 2.14. Neither side meets the factor-1.5 strength-agreement criterion. Their shared $U_{2.5}$ is 0.582.

The density jump required by the factor-1.5 agreement test approaches the full shock jump as propagation Mach increases. At Mach 3, 5 and 10 it requires at least 76%, 88% and 96.5% of the predicted density jump, respectively. G-HI’s one passing head at 10 Myr also lies 2.26 kpc behind its wider off-axis tracer tip. These are separate checks on the sampling for Patrick. [Jump-strength review](../../scripts/science/review_axial_head_tracks.py) · [Native side positions](assets/axial_head_tracks_2026-12-01/annual_sides.csv)

**A weak head missed by the gas-motion locator.** In C-LO/21 the farthest supersonically outward-moving gas belongs to the lobes at 48.7 and 53.1 kpc. Neither disk contains any ambient gas moving outward supersonically, yet the compressive heads reach 63.0 and 60.3 kpc. They advance at 804 and 771 km/s, giving nominal Mach 1.067 and 1.016. Pressure and density give 1.13–1.18. The half-cell speed scales of 267 and 256 km/s correspond to Mach 0.36 and 0.34. In G-LO/31 the positive head gives a clearer supersonic example at 1,122 km/s, Mach 2.59 (scale 0.64), with jump estimates 2.27 and 1.84.

The historical 2-kpc locator sits behind the outermost native tracer cell face anywhere on that side in 84/100 C-HI, 94/94 C-LO, 86/94 G-HI and 98/98 G-LO readings. A wider lobe tip can lie off axis. The present test uses each disk’s own tracer edge and reports the wider tip separately. [Earlier locator](assets/four_case_shock_partition_2026-11-26/axial_evidence.csv) · [Signed whole-lobe tip receipts](assets/axial_head_tracks_2026-12-01/whole_lobe_tip_faces.csv)

## Verification and replay

The full array returned 201 compact native profiles from 20 one-core PBS tasks. A separate pilot read a narrow column directly from four G-HI snapshots, while the full array read contiguous planes and then selected the same column. Their four profile files, including all stored values, match byte for byte. Each annual profile matches the native source identity and elapsed time of its enthalpy and delivery row. [PBS accounting, four profile hashes and archive verification](assets/axial_head_tracks_2026-12-01/native_run.json)

A scalar implementation using the same reduced primitives reproduced 190 side-by-geometry decisions at 19 anchor ages, 945 reported values (largest scaled difference $1.6\times10^{-15}$), and all 222 signed speeds. Separate native enthalpy readings at those 19 ages agree at $2.3\times10^{-16}$ relative. A prior G-LO extraction gives an additional check on all 6,084 native planes at six ages. Density and pressure profiles agree to $2.5\times10^{-8}$ relative, and axial velocity to $4.3\times10^{-8}$ of each profile’s peak. Both extractions read the same simulations. [Independent arithmetic](assets/axial_head_tracks_2026-12-01/independent_checks.json) · [Earlier G-LO profile comparison](assets/axial_head_tracks_2026-12-01/glo_historical_profile_check.csv) · [Source identities](assets/axial_head_tracks_2026-12-01/profile_receipts.csv)

From the repository root, replay the worked example with `python scripts/science/pack_axial_head_example.py check docs/science/assets/axial_head_tracks_2026-12-01/first_qualified_example.zip`. It needs only NumPy and the packet. For all 201 profiles, run `build_axial_head_tracks.py --profiles <profile-directory> --tips <whole_lobe_tip_faces.csv> --output <directory>` in the repository environment. [Packet reader](../../scripts/science/pack_axial_head_example.py) · [Cohort calculation](../../scripts/science/build_axial_head_tracks.py) · [Native extractor](../../scripts/science/measure_axial_head_profiles.py)
