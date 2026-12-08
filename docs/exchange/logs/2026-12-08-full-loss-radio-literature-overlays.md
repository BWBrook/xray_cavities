# Full-loss radio tracks with literature overlays

Date: 8 December 2026. Stas requested Cavagnolo and Willott overlays and asked
whether the plotted luminosities can include full losses.

The verified common radio set contains five selected ages per run, with
G-HI/50 excluded, not a complete annual radio history. All 19 retained epochs
have five-frequency full-loss spectra. The new figure uses those spectra,
matching each output to actual age and mean injector delivery. No new
PRAiSE2 calculation, native read or PBS job was needed.

[Figure, equations, assumptions and checks](../../science/full_loss_radio_literature_overlays_2026-12-08.md).
The original analytical/lossless figure is preserved.

The main overlay shows rest 151 MHz and 1.4 GHz, with all five existing power
columns. Cavagnolo's 1.4-GHz relation is direct on the lower row; Willott's
151-MHz relation is direct on the upper row, subject to the small explicit
low-frequency extrapolation. Cross-frequency literature curves alone assume
alpha = 0.8. A second figure omits those converted curves. Willott f = 1-20
is a normalisation family, not a confidence band or a measured f(Q).

At rest 1.4 GHz and 30 Myr the full-loss delivered, H/true-age and buoyant
slopes are 0.933, 0.810 and 0.916 in the cluster, and 0.912, 0.813 and 0.694
in the group. Both enthalpy conventions give identical matched slopes.
Native 4pV/buoyant powers remain 1.04-1.86 dex below Cavagnolo's mean, and
actual delivery is itself 0.59-1.37 dex below it. This makes the uncalibrated
radio normalisation relevant; do not call the entire offset a cavity bias.

The focused eight-test suite passes, the rest-1.4-GHz values and Cavagnolo
powers reproduce the existing comparison, and both PNG layouts are checked.
This delivers repository evidence for Barry; it is not a private-board post,
recipient acknowledgement or new population calibration. Spectral-age
inference and the active ellipse/Mach/native-tracer tasks are unchanged.
