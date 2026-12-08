# Full-loss radio tracks against Cavagnolo and Willott

## Snapshot coverage

The archived four-case PRAiSE2 tables contain full-loss calculations at the
five selected ages, not at every approximately 1-Myr fluid snapshot.

| Case | Retained nominal radio ages (Myr) |
| --- | --- |
| C-HI | 10, 20, 30, 40, 50 |
| C-LO | 10, 20, 30, 40, 50 |
| G-HI | 10, 20, 30, 40 |
| G-LO | 10, 20, 30, 40, 50 |

Each has five frequency channels, three side-on azimuths and both lossless
and full-loss prescriptions. The raw G-HI/50 radio rows exist, but are
excluded because of the boundary interaction. The retained set is 19
case-ages: 95 full-loss luminosities in the primary 45-degree view or 285
over all three views. The approximately annual 201-snapshot energy history
must not be described as a complete annual radio history. This check
inventories the published tables, not unexamined remote files.

The new plots reuse the full-loss particle calculation, including adiabatic,
synchrotron and inverse-Compton evolution. No luminosity or particle history
has been recomputed. Radio spectral-age inference remains outside the scope.
[Original products and loss switches](radio_luminosity_reference_2026-12-07.md)

## Overlay

![Full-loss particle luminosities and published calibrations](assets/cavity_power_radio_literature_2026-12-08/full_loss_radio_literature_tracks.png)

The top row uses rest-frame 151 MHz and the bottom rest-frame 1.4 GHz. Every
point uses the archived full-loss spectrum, not the analytical equation-4
luminosity or the lossless particle branch. Columns retain measured mean net
injector delivery, enthalpy over true age, sound crossing, buoyant rise and
refill. Solid and dashed coloured lines use 2.5pV and 4pV, respectively.
The black dash-dot curve is Cavagnolo's mean relation. The grey range shows
Willott f = 1 to 20, with a solid f = 10 curve. This range is a choice of
normalisation, not a confidence interval. Nothing has been fitted to the
simulation points. [Vector PDF](assets/cavity_power_radio_literature_2026-12-08/full_loss_radio_literature_tracks.pdf)

A [native-frequency version](assets/cavity_power_radio_literature_2026-12-08/native_frequency_radio_literature_tracks.png)
shows only Willott at 151 MHz and Cavagnolo at 1.4 GHz. It avoids assuming a
single spectrum to put both relations on the same luminosity axis.

## Equations and conventions

For the Cavagnolo 1.4-GHz relation we use

$$
\log_{10}\frac{Q_{\rm cav}}{10^{42}\ {\rm erg\ s^{-1}}}
=0.75\log_{10}\frac{\nu L_\nu(1.4\ {\rm GHz})}{10^{40}\ {\rm erg\ s^{-1}}}
+1.91.
$$

This is their equation 1, with slope uncertainty 0.14 and intercept
uncertainty 0.18. Its cavity-power convention is the sum of 4pV divided by
buoyant-rise time over the cavities. Thus the dashed tracks in the buoyant
column are the closest convention match, but still use native geometry.
Their 0.78-dex scatter is orthogonal; it is not drawn as a vertical confidence
band. [Cavagnolo et al. (2010), sections 3.1 and 4.1](https://arxiv.org/pdf/1006.5699)

For the standard f-parameterised Willott relation we use

$$
Q_{\rm W}=3\times10^{45} f^{3/2}
\left[\frac{L_{151}^{\rm iso}/(4\pi)}{10^{28}\ {\rm W\ Hz^{-1}\ sr^{-1}}}\right]^{6/7}
\ {\rm erg\ s^{-1}}.
$$

The simulation integral is already isotropic-equivalent W/Hz. Divide by
4pi once for the per-steradian convention; convert the published power
coefficient from watts to erg/s. The comparison uses combined two-jet power
and the combined radio source. We use the published coefficient as written,
not a cosmology-recalibrated fit. The FR-II dynamical/minimum-energy assumptions
and aggregate f-factor are not established by these hydrodynamic runs.
[Willott et al. (1999), section 4.1](https://arxiv.org/pdf/astro-ph/9905388) ·
[Standard f-parameterised form, Ineson et al. (2017)](https://doi.org/10.1093/mnras/stx189)

## Assumptions for slopes and normalisations

- **Frequencies.** The stored channels are observing frequencies evaluated
  at (1 + z) times that frequency, with z = 0.05. Rest 1.4 GHz is interpolated
  in log frequency and log luminosity from the full-loss spectrum. Rest
  151 MHz lies 4.1% below the lowest emitted channel, 157.5 MHz: we explicitly
  extrapolate using the measured 157.5-to-525-MHz slope. It is not an exact
  151-MHz particle recomputation.
- **Cross-frequency literature curves only.** Use Lnu proportional to
  nu^(-0.8) to move the Willott line to 1.4 GHz and Cavagnolo's to 151 MHz.
  The simulated points retain their own curved spectra. Their effective
  151-MHz-to-1.4-GHz indices span 0.6014-0.6248. Changing the assumed literature
  index by +/-0.2 shifts the converted Willott curve by +/-0.166 dex and
  converted Cavagnolo curve by +/-0.145 dex, without changing either slope.
  The native-frequency companion avoids this cross-band assumption.
- **Matched quantities.** Cavagnolo uses nu Lnu, not Lnu; our code converts
  W/Hz to erg/s/Hz before multiplying by rest frequency. A fixed change of
  units cannot change slope, but missing nu or 4pi changes normalisation.
  Measured mean gas delivery is the primary physical comparator, not nominal
  one-sided kinetic power. This is not identical to every literature
  definition of jet power.
- **Enthalpy and age.** A uniform 4pV/2.5pV switch shifts inferred powers by
  0.2041 dex without changing slopes. Age factors depend on run and stage,
  so they can change both slopes and offsets. Known native volume and
  pressure are supplied here; X-ray recovery errors are not included.
- **Radio normalisation.** The archived emission keeps eta = 0.03, the
  production electron cut-offs (Lorentz factors 500-100,000), the prescribed
  pressure/field relation and tracer emissivity weighting. Full losses do
  not make those assumptions observationally calibrated. Willott f combines
  composition with other uncertainties. Different constant f values move
  the line by 1.5 log10(f); f = 1 to 20 spans 1.95 dex. A power-dependent f
  can also change slope. No f(Q) or particle composition is inferred here.
- **Population scope.** Compare HI and LO at matched atmosphere and age,
  with identical luminosities for all power estimators. Four histories and
  repeated snapshots are not independent population draws. Neither this
  overlay nor an apparent offset establishes a universal slope, a shock
  energy fraction or disagreement between the observed calibrations.

## Numerical checks

At 30 Myr the full-loss matched-pair slopes are:

| Rest frequency | Atmosphere | Mean delivery | H / true age | H / buoyant age |
| --- | --- | ---: | ---: | ---: |
| 151 MHz | Cluster | 0.930 | 0.807 | 0.912 |
| 151 MHz | Group | 0.912 | 0.813 | 0.693 |
| 1.4 GHz | Cluster | 0.933 | 0.810 | 0.916 |
| 1.4 GHz | Group | 0.912 | 0.813 | 0.694 |

The last two columns have the same slopes for 2.5pV and 4pV. Literature
slopes are 6/7 = 0.857 for fixed-f Willott and 0.75 +/- 0.14 for Cavagnolo.
Slopes of these population relations and matched simulation pairs are
different estimands. The cavity-versus-delivery flattening remains present
with full losses; the clock contribution is case-dependent.

The rest-frame 1.4-GHz full-loss interpolation and Cavagnolo normalisation
reproduce every earlier published comparison row to better than 1e-12
relative precision. Native 4pV/buoyant powers lie 1.04-1.86 dex below that
mean relation; even actual mean delivery lies 0.59-1.37 dex below it at the
adopted radio normalisation. Therefore the vertical offset cannot all be
assigned to the cavity estimator. These are not significance levels or
normalisation-free tests. [Joined tracks](assets/cavity_power_radio_literature_2026-12-08/full_loss_tracks.csv) ·
[Matched slopes](assets/cavity_power_radio_literature_2026-12-08/matched_slopes.csv) ·
[Coverage and input hashes](assets/cavity_power_radio_literature_2026-12-08/summary.json)

Eight focused tests cover units, 4pi, f scaling, spectral interpolation and
the explicit low-frequency extension, fixed-alpha slope invariance, invalid
luminosities, archive coverage, actual full-loss selection and enthalpy
normalisation. Both PNGs were visually inspected. Reproduce from the repo root:

```sh
.venv/bin/python scripts/science/plot_radio_literature_overlays.py
.venv/bin/python -m unittest discover -s tests -p test_radio_literature_overlays.py -v
```

The optional `--alpha` changes only cross-frequency literature curves. Use
`--output` to keep sensitivity runs separate. No existing frozen radio,
energy, detector or claim measurement has been overwritten.
