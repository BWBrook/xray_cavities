# What can X-ray cavities tell us about jet energy?

Research brief · 16 December 2026 · [X-ray cavities project](https://github.com/BWBrook/xray_cavities)

Jets from black holes inflate lobes in the hot gas around galaxies. The lobes can appear as dark patches in X-ray images. Astronomers measure the volume of each cavity and estimate its pressure to infer how much energy the jet supplied.

**Even when we know the pressure and volume, a powerful jet can supply more than twice the energy we infer.** We simulated a powerful jet and a weaker one in both a galaxy group and a cluster. Their power settings differ by a factor of 100. We measured the energy supplied by the jets, including the work done by pressure, as the gas entered each simulation. <!-- claims: NAT-01 BND-12 -->

![Each dot counts cells containing more than 0.1% jet material by mass. The ends of each line show what happens when we require 1% (left) or 0.01% (right).](../figures/brief_tracer_edge.png){#fig-native-brief width=100%}

<!-- claims: NAT-01 NAT-18 -->

## Where does the lobe end?

Jet gas mixes with its surroundings. We count a whole simulation cell as part of the lobe if more than 0.1% of its mass came from the jet. We add up pressure times volume in these cells and multiply by 2.5 to estimate the lobe’s *enthalpy*. That includes its internal energy and an allowance for the work of moving gas aside. <!-- claims: NAT-01 NAT-18 -->

**The four jets keep their order at 30 million years** across eleven choices of lobe edge. Even with the most inclusive edge, enthalpy accounts for at most two thirds of the energy supplied by either powerful jet at any age we studied. Gas around the lobes also gains thermal energy. How much of that gain came from shocks remains open. <!-- claims: NAT-18 NAT-14 -->

The weaker cluster jet illustrates the risk of taking a close match too literally. At 50 million years we recover 99% of its energy at the working edge. The two other definitions in the chart give **77% and 113%**. Widening the boundary admits more gas that was already hot before the jet started. Counting that gas can take the estimate above 100%. <!-- claims: NAT-01 NAT-18 -->

**How much depends on the simulation?** We repeated two million years of each run, starting ten million years after the jets turned on. Changing how the code updates the pressure raised the fraction of new energy appearing as lobe enthalpy from 42% to 51% for the powerful group jet and from 51% to 63% for the powerful cluster jet. Their original estimates may therefore be low. We have no correction for later ages. <!-- claims: NAT-12 BND-14 -->

\newpage

## How much power would an observer infer?

To estimate power, divide energy by age. At our working lobe edge, three standard methods all overestimate the age of every lobe side. Even choosing the closest method after looking up the true age gives **8–72% of the mean power** delivered by the jet. <!-- claims: NAT-15 -->

Consider the powerful jet in the group at 30 million years. Its lobes account for 40% of the energy supplied. If they had travelled from the nucleus at the speed expected for buoyant bubbles, the journey would have taken 95 million years. Dividing by this longer age leaves **13% of the actual power**. All four jets are still active. <!-- claims: NAT-01 NAT-15 -->

### What an X-ray image can hide

Hot gas in front of and behind a lobe adds light to the image. In one side-on direction, we compared each sightline with its brightness before the jet started. At full depth, a median 42% of the lobe footprint had dimmed by more than 5%. Counting only light from within 10 kiloparsecs of the midplane raised that share to 91%. <!-- claims: XR-08 -->

![Volume estimates on the same 72 lobe views. Each of 24 lobes appears from three directions. We counted a missing outline as a failure.](../figures/brief_volume_scores.png){#fig-volume-brief width=100%}

<!-- claims: DET-09 -->

Two methods search for dim regions. A third fits an ellipse to bright rims. **Every ellipse that returned an outline overestimated the volume**, by 22–54%. The method needed 34 estimates within a factor of two to improve enough on both alternatives. It returned only 23. <!-- claims: DET-09 -->

Volume alone can look convincing when the outline misses part of the lobe and includes a similar amount of gas outside it. We required the outline to cover at least 75% of the lobe, lie at least 95% within it and avoid the edge of the search area. On the larger sample of 108 sides, neither dim-region method met all three conditions on any side at any of the eleven lobe definitions. These tests cover automated outlines on noiseless images. <!-- claims: DET-05 -->

### What to measure next

For the powerful group jet, taking the pressure of the undisturbed atmosphere at the lobe centre would lower the energy estimate by a further factor of 6.5–10.2. The gas in the lobe is that much more pressurised. Bright gas around the lobe may help account for energy transferred to the surroundings. That test would need to measure the extra energy in this gas and count the work of pushing it aside only once. <!-- claims: NAT-01 NAT-14 -->

[Article](https://github.com/BWBrook/xray_cavities/blob/main/manuscript/text/main.md) · [Lobe edges](https://github.com/BWBrook/xray_cavities/blob/main/docs/science/lobe_tracer_sweep_2026-12-15.md) · [Ellipse results](https://github.com/BWBrook/xray_cavities/blob/main/docs/science/peak_ellipse_results_2026-12-16.md) · [Clock comparisons](https://github.com/BWBrook/xray_cavities/blob/main/docs/science/dynamical_ages_by_case_2026-12-01.md)

Barry W. Brook · Analysis and draft by OpenAI Codex (GPT-6) · Independent checks by Anthropic Claude [review versions to confirm].
