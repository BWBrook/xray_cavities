# What can X-ray cavities tell us about jet energy?

Research brief · 16 December 2026 · [X-ray cavities project](https://github.com/BWBrook/xray_cavities)

Jets from black holes inflate lobes in the hot gas around galaxies. In X-ray images, these lobes can appear as dark patches called cavities. Astronomers estimate each cavity’s volume from its outline and its pressure from the surrounding gas to infer how much energy the jet supplied.

**Even when we know the pressure and volume, a powerful jet can supply more than twice the energy we infer.** We simulated jets at two power settings, a factor of 100 apart, in both a galaxy group and a galaxy cluster. We measured the net energy entering through the jet source, including the work done by pressure. <!-- claims: NAT-01 BND-12 -->

![Each dot shows the share of jet energy we infer at 30 million years when we count cells with more than 0.1% jet material by mass. The line ends show the estimates at 1% (left) and 0.01% (right).](../figures/brief_tracer_edge.png){#fig-native-brief width=100%}

<!-- claims: NAT-01 NAT-18 -->

## Where does the lobe end?

Jet gas mixes with its surroundings. We count a whole simulation cell as part of the lobe if more than 0.1% of its mass came from the jet. We sum pressure times volume across these cells and multiply by 2.5 (for our simulated gas) to estimate the lobe’s *enthalpy*, which includes its internal energy and an allowance for the work of pushing gas aside. <!-- claims: NAT-01 NAT-18 -->

At 30 million years, **we recover a smaller share of the energy for the powerful jet in each environment**. All four jets keep that ranking across 11 definitions of the lobe edge. Even with the most inclusive edge, enthalpy accounts for at most two thirds of the energy supplied by either powerful jet at any age we studied. Gas around the lobes also gains thermal energy, though how much came from shocks remains unknown. <!-- claims: NAT-18 NAT-14 -->

A close match can be misleading. At 50 million years we recover 99% of the weaker cluster jet’s energy with our usual 0.1% threshold. Raising the threshold to 1% gives **77%**. Lowering it to 0.01% gives **113%**. Widening the boundary admits more gas that was already hot before the jet started. Counting that gas can take the estimate above 100%. <!-- claims: NAT-01 NAT-18 -->

**How much depends on the simulation?** We reran each simulation from 10 to 12 million years after the jets turned on. Changing how the code updates the pressure raised the fraction of new energy appearing as lobe enthalpy from 42% to 51% for the powerful group jet and from 51% to 63% for the powerful cluster jet. Our original estimates for these jets may therefore be low. We have no correction for later ages. <!-- claims: NAT-12 BND-14 -->

\newpage

## How much power would an observer infer?

To estimate power, divide energy by age. With our usual lobe boundary, all three standard methods we tested make every lobe seem too old. Even using the age closest to the true value recovers only **8–72% of the mean power** delivered by the jet. <!-- claims: NAT-15 -->

Consider the powerful jet in the group at 30 million years. Its lobes account for 40% of the energy supplied. If they had travelled from the galaxy’s centre at the speed expected for buoyant bubbles, the journey would have taken 95 million years. Dividing by that longer time leaves just **13% of the actual mean power**. All four jets were still active when measured. <!-- claims: NAT-01 NAT-15 -->

### What an X-ray image can hide

X-rays from hot gas in front of and behind a lobe can hide the cavity. Across 18 snapshots viewed from one side-on direction, a median 42% of the lobe area had dimmed by more than 5% since the jet turned on; counting only X-rays within 10 kiloparsecs in front of and behind the jets raised this median to 91%. <!-- claims: XR-08 -->

![Three cavity-tracing methods compared across 72 lobe views (both lobes of 12 snapshots from three directions). Missing outlines (grey) did not meet the volume target.](../figures/brief_volume_scores.png){#fig-volume-brief width=100%}

<!-- claims: DET-09 -->

Two methods searched for dim regions. The third fitted an ellipse to bright rims and produced only 23 outlines. **All 23 overestimated the volume by 22–54%.** To meet our target, the method needed at least 34 estimates between half and twice the true volume, eight more than the better alternative. <!-- claims: DET-09 -->

An outline can yield a plausible volume by missing part of the lobe while including outside gas. We required outlines to cover at least 75% of the projected lobe, keep at least 95% of their area inside it and avoid the search-area edge. Across 108 lobe views and 11 lobe-edge definitions, neither dim-region method met all three conditions even once. Our power estimates above use the simulated lobes. No automated outline on these noiseless images met our criteria for estimating power from the image alone. <!-- claims: DET-05 -->

### What to measure next

For the powerful group jet, the mean pressure inside each lobe is 6.5–10.2 times the pre-jet pressure at its centre, so using that undisturbed pressure would lower the energy estimate by the same factor. Bright gas around the lobe may help account for energy transferred to the surroundings, provided we measure its extra energy and count the work of pushing gas aside only once. <!-- claims: NAT-01 NAT-14 -->

[Article](https://github.com/BWBrook/xray_cavities/blob/main/manuscript/text/main.md) · [Lobe edges](https://github.com/BWBrook/xray_cavities/blob/main/docs/science/lobe_tracer_sweep_2026-12-15.md) · [Ellipse results](https://github.com/BWBrook/xray_cavities/blob/main/docs/science/peak_ellipse_results_2026-12-16.md) · [Clock comparisons](https://github.com/BWBrook/xray_cavities/blob/main/docs/science/dynamical_ages_by_case_2026-12-01.md)

Barry W. Brook · Analysis and draft by OpenAI Codex (GPT-6) · Independent checks by Anthropic Claude [review versions to confirm].
