# Order of measurement for the tracer sweep

This records the implementation choices for the [7 December protocol](peak_ellipse_and_tracer_protocol_2026-12-07.md) and [Patrick's 8 December clarification](../exchange/logs/2026-12-08-q032-ellipse-peak-selection.md). The G-HI/20 development images and the November benchmark summaries are already known. The new native arrays stay on the scoring side. File integrity, identity, repeatability and registered control comparisons may be checked before the image predictions are sealed. No comparison image, control prediction or new sensitivity curve has been examined to choose a rim rule.

## Native measurement

Use the December reader unchanged. One PBS task reads G-HI/20 in two fresh processes. Require an exit of zero, a passing repeatability receipt, identical bytes and the same embedded provenance. Retain the first copy for scoring. Only then release the other 18 tasks, one per output. Each task requests one core, 6 GB and up to 90 minutes for streaming two native fields and accumulating all cuts and projections in memory. Check each exit and returned archive. The 0.005 cut checks old measurements and stays out of the eleven-level sweep.

## Development on the three G-HI/20 images

Keep the published image tip, transverse bands, 0.5-kpc sampling, Gaussian smoothing (σ = 1 kpc), brightness and prominence conditions, and ellipse fit. The original peak finder uses a 2-kpc exclusion distance. To look for closer pairs, also enumerate local maxima without that exclusion, retaining the same 5% height above the axis and log prominence of at least ln(1.10). Work on each flank independently. Use the original outer peak when a pair is absent or ambiguous.

1. Compare the published outer peak with the inner of exactly two qualifying peaks, at least 1 kpc apart, with the outer one matching the original selection.
2. Also require a dip of at least 10% below the weaker peak in the second variant. For smaller dips retain the original peak. The log-prominence condition already demands a substantial dip between neighbouring qualifying peaks.
3. Record the pairs at 0.5, 1, 1.5 and 2 kpc minimum separation. Check sensitivity at σ = 0.5, 0.75, 1 and 1.25 kpc and a 15% dip. Two sample intervals separate the closest distinct maxima. The sensitivity runs do not change the primary smoothing or choose thresholds.

Evaluate against tracer depth and the independently selected compression layer only after locating peaks. A replacement must reduce exterior area without reducing enclosed native tracer volume or adding failures on the six development sides. Retain the published rule if the masks coincide or neither variant improves this trade-off. If both improve, prefer the dip requirement. Report the effect of the finite sampling and smoothing.

## Prediction and release

Commit the selected predictor and its settings, then give it only the registered current 1-keV image and axes for each of the 36 comparison and 12 initial images. Bind both masks, failures, flags, parameters and package hashes for all 96 sides in a committed seal before reading comparison targets. Preserve the detector inputs and masks privately. Score the same saved image masks at every threshold. Use the relative adoption rule confirmed by Patrick. A median volume offset within 0.10 dex remains a target.

For each of the 38 native sides, test the nine overlapping decades on the half-decade grid. A cut belongs to a stable decade if it lies anywhere in that closed interval. Also report the decade centred on each of 0.0001 and 0.001 explicitly. Require at least 95% retention in volume and separately in each of the three projected areas. Report the enthalpy condition separately. Flag native and sky boundaries independently of the 120-kpc search aperture. Keep the physical side, age and viewing direction identifiable throughout.
