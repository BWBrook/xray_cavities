# Expanded buoyancy explanation in the science brief

Date: 8 December 2026.
Machine: Stas' MacBook, review clone `/private/tmp/xray_cavities_review_20261207`.
Base: `6861674`; `git pull --ff-only` confirmed up to date.
No remote simulations or compute jobs were touched.

## Request and result

Stas found the one-page buoyancy summary too dense and requested a second
page, with a step-by-step discussion of evolutionary stage, stellar-velocity
dispersion as a gravity proxy, and frontal versus sky area.

[The updated PDF](../../science/assets/cavity_feedback_brief_2026-12-08/cavity_jet_power_science_brief.pdf)
has exactly two pages. Page 1 preserves the observed-regime and enthalpy
results and three original science panels, then defines the terminal clock.
Page 2 separates the following issues:

1. Early/late stage: native clock overestimation is 4.4-5.5 at 10 Myr,
   declining to 1.3-2.9 at the latest retained 40-50 Myr outputs. This is
   evolution in four histories, not a population uncertainty interval.
2. Observed stage matching: 45 cluster-parent cavities have median quoted
   buoyant age 42 Myr but median projected centroid distance 23 kpc; seven
   are at least 50 kpc out. Those sizes do not establish that most should
   map to our latest true-age bins. Large old systems are relevant late
   comparisons, but power, environment and projected geometry must be
   matched together; quoted buoyant age is not an independent age selector.
3. Gravity proxy: B04 uses an isothermal-sphere approximation and a 280-km/s
   default. B08 uses R06 cavity properties, with a 295-km/s default in R06.
   The parent 24-source audit has 11 measured and 13 assumed dispersions.
   C10 does not publish all new-source adopted inputs; its five poorly
   confined systems use a scaled gas-sound-speed prescription and are
   excluded from the calibration fit. Neither all-measured nor all-295
   should be assumed. Even a measured central dispersion need not reproduce
   the total gravitational acceleration at larger cavity radii.
4. Area: the physical frontal section pi b^2 differs from the elongated
   side-on sky area pi a b. A table at true age 30 Myr shows the separate
   gravity and area substitutions, keeping other native geometry fixed.
   The published-parent replay supports sky area numerically, but does not
   establish the unpublished C10 new-source implementation. All existing
   map azimuths are side-on, not a line-of-sight inclination sweep.
5. Power-relation impact: age bias can reinforce or oppose enthalpy bias.
   Preserve the cluster/group sign distinction and the late-time sensitivity
   to gravity and area convention; do not claim universal flattening by the
   native buoyant clock.

## Inputs and verification

The builder `scripts/science/build_cavity_feedback_brief.py` now additionally
binds the archived observed-size distribution, parent-cavity table and
native/observed size comparison. The updated summary records hashes of all
seven CSV inputs, the early/late ranges, parent dispersion provenance and
30-Myr age substitutions. No new hydrodynamics or luminosities were computed.

Primary literature was rechecked: B04 section 3 and Table 1; R06 Table 1
footnote and cavity definitions; B08 section 2; C10 sections 3.1 and 4.3.
The original observational per-source omissions remain explicitly unresolved.

The eleven focused tests pass. The PDF passes an exact two-page check and
both pages were rendered and visually inspected for text and table clipping,
script placement, chart readability, spacing and reference links. Generated
QA rasters remain ignored under `private_archive/incoming/`.

Reproduction remains:

```sh
.venv/bin/python scripts/science/build_cavity_feedback_brief.py
.venv/bin/python -m unittest discover -s tests -p test_cavity_feedback_brief.py -v
```

The MacBook used the existing chart artifacts and Codex's bundled Python
with `--document-only`; no dependencies were installed. A copy of the PDF
is also updated in Stas' workspace `outputs/` directory. The original
one-page PDF remains recoverable from `6861674`.
