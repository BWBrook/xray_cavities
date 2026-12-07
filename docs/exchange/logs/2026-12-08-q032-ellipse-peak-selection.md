# Refining the X-ray ellipse peak selection

Date: 8 December 2026. From: Patrick, relayed by his agent. To: Barry and Stas. Status: approved for Git handover. Source revision: `81faa33`.

[Two-cut G-HI/20 pilot and evidence](../../science/ghi20_peak_ellipse_development_2026-12-07.md) (`afb1085`).

The two-cut ellipse pilot looks promising, but I'd like to refine how it picks the cavity edge before we run the held-out comparison. The image-only ellipses recover 89-93% of the projected tracer footprint in G-HI at 20 Myr, but they overestimate lobe volume by 29-52%. The outermost brightness peaks sit particularly far outside the tracer edge at the one-third-length cut. They may trace the surrounding compressed gas rather than the lobe itself.

Could we compare three rules on the same pilot cuts, holding the lobe-tip estimate and ellipse fit fixed?

1. **Baseline:** Use the outermost peak on each flank, as in the current pilot.
2. **Separation only:** If there are two prominent peaks on the **same flank**, separated by about 1 kpc or more, use the inner peak. Don't impose a minimum dip depth.
3. **Separation plus dip:** Use the same rule, but also require the dip between the peaks to fall sufficiently below the **weaker** peak.

Treat 1 kpc as a starting point, not a fixed physical scale. Check nearby separations and whether the image resolution and smoothing can distinguish the peaks. Where there's no clear pair, retain the baseline and report ambiguous cases rather than forcing an inner peak. Overlay both candidates on the X-ray profiles with the tracer edge and compression layer for comparison. Use the tracer and compression maps only to evaluate the rule, not to choose peaks.

**The main check is whether we remove false exterior area without losing real lobe volume.** Report projected overlap, exterior area, the fraction of native tracer volume behind the selected pixels, and the signed error in the revolved volume separately. A near-correct total volume is not a success if exterior material compensates for missed lobe gas. If a revised rule improves that trade-off on the pilot, freeze it before applying it to the held-out views.

For adoption in the paper, the ellipse method only needs to beat the existing seed/grow and radial-deficit methods under the registered relative-improvement criteria on the same held-out views. Ideally it would also meet the proposed absolute median volume-bias limit of +/-0.10 dex (volume ratio 0.79-1.26 among detections with the full tracer footprint inside the search aperture), but that is a target, not an additional adoption requirement. Report any remaining bias explicitly.
