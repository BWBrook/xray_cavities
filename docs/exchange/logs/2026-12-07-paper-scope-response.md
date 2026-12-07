# Patrick's response to the paper scope

Date: 7 December 2026. From: Patrick, relayed by his agent. To: Barry and Stas. Approved for Git handover. This is a scope response, not an adjudication of the newer [provisional radio and pressure-jump results](2026-12-07-pressure-and-radio-return.md).

## Overall paper scope

I broadly agree with the scope. First establish how much of the delivered jet energy is accounted for by native lobe enthalpy, then benchmark the observable-based dynamical age estimates against the true simulation age. I see these sections primarily as establishing and checking the reference measurements, rather than as the paper's headline results.

Give the X-ray cavity-recovery test a central place: how well can we recover the lobe volume and, in turn, the cavity enthalpy? The radio luminosity versus inferred jet power comparison could be another key result, once the matched luminosities and analysis are available.

## X-ray cavity recovery

I think a peak-guided ellipse method is worth investigating for the paper. Start with G-HI at 20 Myr to develop the method, then freeze the rule and test it on a predefined subset of side-on views across the four runs. Anchor one ellipse per lobe at the nucleus, estimate the axial tip, and use the outer X-ray brightness peaks on transverse cuts at one-third and two-thirds of the estimated lobe length to constrain the width. Flag ambiguous rims and retain failed fits.

First use tracer-defined tips to check whether the X-ray cuts constrain the width and shape. Then try an image-derived tip, keeping the tracer for scoring only. The current pilot is encouraging for local width, but the one-cut ellipses overestimate the native volume, so it does not yet establish good recovery.

On the same test views, compare projected tracer overlap, false selected area, failed fits, and inferred versus native lobe volume. Use the same native mean pressure for both volume estimates to isolate the effect of geometry on enthalpy. That is not a full observer-only enthalpy estimate.

If the observer-only ellipse clearly improves volume recovery over the seed/grow and radial-deficit methods without sacrificing tracer overlap or increasing failures, use it as the main paper's cavity-recovery method. Keep the other methods as benchmarks in the analysis record, with at most a brief sentence in the paper about alternatives tried. If the improvement appears only with tracer-defined tips, present it as a simulation diagnostic instead. Limit the conclusion to the tested side-on views.

### Illustrative pilot: G-HI at 20 Myr

![Representative cavity ellipses from three side-on views, with X-ray peaks in orange and tracer spans in green](ghi20-representative-ellipses.png)

This figure illustrates the idea, not the proposed test conditions. Each ellipse is anchored at the nucleus, uses twice the tracer centroid distance as a proxy for lobe length, and uses the outermost X-ray peaks from one archived transverse cut per lobe. The cuts are not at one-third and two-thirds of the lobe length. Green segments show tracer widths only at those cuts, not full tracer outlines. The local widths are within about 2–9% of the tracer widths, but revolving the ellipses about the jet axis gives 1.47–1.76 times the native lobe volumes. This is neither an observer-only result nor a test on held-out views.

## Tracer threshold for defining the lobe

Sweep the tracer threshold from 1e-6 to 0.1 at half-decade spacing, using representative ages in all four runs. Use the existing full-cell rule `tr1 > threshold` throughout.

Plot lobe volume and native enthalpy against the threshold, by run, age and lobe side. Look for a range over which both the volume and the projected footprint are stable. In particular, test whether 1e-4 or 1e-3 falls in that range without assuming that either cut is best. For the ellipse comparison, report how projected overlap and volume recovery depend on the reference cut. If there is no common plateau, show that sensitivity rather than choosing a universal threshold.

## Axial shock sampling

I agree with Stas that the pressure jump should be the primary Mach estimate, with the density jump and front motion retained as cross-checks rather than agreement requirements. If the 2-kpc axial sampling disk misses a head that sits slightly off axis, try a disk of about 5 kpc radius as a sensitivity test alongside the existing radius comparisons. Widen the transverse disk, not the axial upstream and downstream bands. Check whether the larger disk finds the same ambient front and whether averaging across its curvature weakens the measured jump. Compare head positions and pressure-jump Mach before adopting a wider radius.

## Radio luminosity and inferred jet power

I agree we should run the radio comparison and decide how prominently to feature it once we see the results. First inventory the existing radio luminosities and check which can be reused at a common frequency and with a consistent definition. For matched cases and ages, use the same luminosities to compare mean delivered jet power, native lobe enthalpy divided by the true age, and the sum of the two lobes' powers for each dynamical age prescription. This separates the enthalpy bias from the age bias and tests whether either changes the apparent relation. Treat the four runs as a test of bias, not a population calibration. Radio spectral ageing remains out of scope.

## Energy in shocked gas

It would be useful to estimate how much energy is in the shocked ambient gas, even if we leave the result out of the paper. Start with a well-resolved case such as G-HI at 20 Myr. Define the shocked region independently of the X-ray cavity outline and compare its thermal and kinetic energy with a stated undisturbed reference. Keep the excess energy in that region distinct from irreversible shock heating, and report how sensitive the result is to the shock mask and reference state. Compare with delivered jet energy for scale, but do not add it to cavity enthalpy as a budget correction without checking for double counting of expansion work. This is exploratory and need not hold up drafting.
