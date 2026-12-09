# Shock-head sampling: adaptive bands and a tracer-tip search

Date: 8 December 2026. From: Patrick, relayed by his agent. To: Barry and Stas. Status: approved for Git handover. Submitted 9 December 2026. Source revision: `cf2902f`.

[Pressure-jump analysis and review plots](../../science/pressure_mach_enthalpy_2026-12-07.md)

## Where to sample the pressure jump

My reading is that the bands are sampling the same front in the examples shown, but the downstream band is not necessarily wide enough or placed to represent the shocked gas. I would keep pressure-jump Mach as the primary estimate and test an adaptive downstream band. In the accepted C-HI profile at 32 Myr on the negative-z side, it should follow the post-front pressure feature, whose peak looks to be around 147 kpc outward from the nucleus. The upstream band looks reasonable to me. For C-LO the shock looks very weak, so I would expect the band choice to matter much less.

Start by holding the candidate face and transverse disk fixed, then compare the current and adaptive bands. Use the pressure peak to guide the downstream window, not simply the single highest-pressure cell as the downstream mean. Show the selected windows and pressure means on the profiles. Test the proposed 5 kpc transverse disk separately so its effect is not confused with changing the axial bands.

## Finding the head

I think the density rule is producing false negatives. In the separate C-HI density-veto panel at 30 Myr on the positive-z side, I see a credible pressure jump around 145 kpc outward from the nucleus. This is not the 147 kpc downstream peak in the accepted 32 Myr profile. The G-HI review window also looks like it has a shock face around 200 kpc. These are approximate positions to inspect, not new measured shock locations. In both review examples the tracer tip looks better aligned with the apparent front than the selected face. This makes me question the face detection as well as the density veto.

Please test using the local tracer tip to anchor a pressure-led search for the nearby ambient jump. Don't equate the tracer tip with the shock face: retain the measured offset and flag multiple candidates or boundary-affected windows. Keep density and flow as diagnostics and compare the old and revised face positions on the same profiles. In particular, show whether the pressure-led search recovers the visually credible candidates and whether the adaptive bands yield a stable Mach at those locations.
