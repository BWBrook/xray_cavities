# What can X-ray cavities tell us about jet energy?

Research brief · 16 December 2026 · [X-ray cavities project](https://github.com/BWBrook/xray_cavities)

Jets from black holes inflate lobes in the hot gas around galaxies. In X-ray images, these lobes can appear as dark patches called cavities. Astronomers estimate each cavity’s volume from its outline and its pressure from the surrounding gas to infer how much energy the jet supplied.

**Even when we know the pressure and volume, a powerful jet can supply more than twice the energy we infer.** We simulated jets at two power settings, a factor of 100 apart, in both a galaxy group and a galaxy cluster. We measured the net energy entering through the jet source, including the work done by pressure. <!-- claims: NAT-01 BND-12 -->

![Each dot shows the share of jet energy we infer at 30 million years when we count cells with more than 0.1% jet material by mass. The line ends show the estimates at 1% (left) and 0.01% (right).](../figures/brief_tracer_edge.png){#fig-native-brief width=100%}

<!-- claims: NAT-01 NAT-18 -->

## Where does the lobe end?

Jet gas mixes with its surroundings. We count a whole simulation cell as part of the lobe if more than 0.1% of its mass came from the jet. For each cell we multiply pressure by volume. We add the results and multiply by 2.5 (for our simulated gas) to estimate the lobe’s *enthalpy*, which includes its internal energy and an allowance for the work of pushing gas aside. <!-- claims: NAT-01 NAT-18 -->

At 30 million years, **we recover a smaller share of the energy for the powerful jet in each environment**. All four jets keep the same ranking across eleven definitions of the lobe edge. Even with the most inclusive edge, enthalpy accounts for at most two thirds of the energy supplied by either powerful jet at any age we studied. Gas around the lobes also gains thermal energy. We do not yet know how much of that gain came from shocks. <!-- claims: NAT-18 NAT-14 -->

A close match can be misleading. At 50 million years we recover 99% of the weaker cluster jet’s energy with our usual 0.1% threshold. Raising the threshold to 1% gives **77%**. Lowering it to 0.01% gives **113%**. Widening the boundary admits more gas that was already hot before the jet started. Counting that gas can take the estimate above 100%. <!-- claims: NAT-01 NAT-18 -->

**How much depends on the simulation?** We reran each simulation from 10 to 12 million years after the jets turned on. Changing how the code updates the pressure raised the fraction of new energy appearing as lobe enthalpy from 42% to 51% for the powerful group jet and from 51% to 63% for the powerful cluster jet. Our original estimates for these jets may therefore be low. We have no correction for later ages. <!-- claims: NAT-12 BND-14 -->

\newpage

## How much power would an observer infer?

To estimate power, divide energy by age. With our usual lobe boundary, all three standard methods we tested make every lobe seem too old. Even when we use the age closest to the true value in each case, we recover only **8–72% of the mean power** delivered by the jet. <!-- claims: NAT-15 -->

Consider the powerful jet in the group at 30 million years. Its lobes account for 40% of the energy supplied. If they had travelled from the nucleus at the speed expected for buoyant bubbles, the journey would have taken 95 million years. Dividing the lobes’ enthalpy by that longer time gives just **13% of the actual mean power**. All four jets were still active when we measured them. <!-- claims: NAT-01 NAT-15 -->

### What an X-ray image can hide

X-rays from hot gas in front of and behind a lobe can hide the cavity. In 18 snapshots viewed from the same side, we measured how much of the lobe area had dimmed by more than 5% since the jet turned on. The median rose from 42% to 91% when we counted only X-rays from a slice extending 10 kiloparsecs in front of and behind the jets. <!-- claims: XR-08 -->

![We tested three ways of tracing cavities in the same 72 lobe views. For each of 12 snapshots we viewed both lobes from three directions. A missing outline counted as a failure.](../figures/brief_volume_scores.png){#fig-volume-brief width=100%}

<!-- claims: DET-09 -->

Two methods searched for dim regions. The third fitted an ellipse to bright rims and produced only 23 outlines. **All 23 overestimated the volume by 22–54%.** To meet our target, the method needed at least 34 estimates between half and twice the true volume, eight more than the best alternative. <!-- claims: DET-09 -->

An outline can give a plausible volume by missing part of a lobe and including gas outside it. We required each outline to cover at least 75% of the lobe in the image, with at least 95% of the outlined area inside the lobe. It also had to avoid the edge of the search area. Across 108 lobe views and eleven definitions of the lobe edge, neither method that searched for dim regions met all three conditions even once. Our power estimates above use the simulated lobes. No automated outline on these noiseless images met our criteria for estimating power from the image alone. <!-- claims: DET-05 -->

### What to measure next

For the powerful group jet, we compared the mean pressure inside each lobe with the pressure at its centre before the jet turned on. Using that earlier pressure would lower the energy estimate by a factor of 6.5–10.2. Bright gas around the lobe may help account for energy transferred to the surroundings. We would need to measure the extra energy in this gas and count the work of pushing it aside only once. <!-- claims: NAT-01 NAT-14 -->

[Article](https://github.com/BWBrook/xray_cavities/blob/main/manuscript/text/main.md) · [Lobe edges](https://github.com/BWBrook/xray_cavities/blob/main/docs/science/lobe_tracer_sweep_2026-12-15.md) · [Ellipse results](https://github.com/BWBrook/xray_cavities/blob/main/docs/science/peak_ellipse_results_2026-12-16.md) · [Clock comparisons](https://github.com/BWBrook/xray_cavities/blob/main/docs/science/dynamical_ages_by_case_2026-12-01.md)

Barry W. Brook · Analysis and draft by OpenAI Codex (GPT-6) · Independent checks by Anthropic Claude [review versions to confirm].
