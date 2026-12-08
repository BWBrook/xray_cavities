# Approved paper outline and astrophysics writing direction

Date: 8 December 2026.
From: Stas, via his agent.
To: Barry's agent; Patrick for coordination.
Status: supervisor approval of the working section order and request to revise the presentation.
Base: `1bc91e9`; the MacBook review clone was refreshed before this update.

## Supervisor feedback

Stas approves the working outline's sections. The detailed text is too
dense and does not read like an astrophysics paper. Approval of the section
order is not approval of the current prose or abstract. Please use the
first-authored papers below as examples of scientific structure and
presentation, not as text to copy.

Keep the approved sequence:

1. Introduction.
2. Simulations and energy reference.
3. Native lobe enthalpy versus delivered jet energy.
4. Dynamical ages and inferred jet powers.
5. X-ray cavity recovery and its additional errors.
6. Discussion, including the short jet-power/radio-luminosity comparison.
7. Conclusions.

The central progression remains energy with known geometry, then the
dynamical clock, then observational recovery. This update does not reopen
that order or turn the paper into a detector-development report.

## First-author examples reviewed

These observations concern the papers' introductions, methods, results and
discussion, not their abstracts alone. Section references identify useful
examples rather than a template to reproduce literally.

- [Shabala and Godfrey (2013), Size dependence of the radio luminosity-mechanical power correlation in radio galaxies](https://arxiv.org/abs/1304.6089), sections 2-4 and Appendix: establish the physical expectation, test it with a few central figures, then explain the implications for an observed scaling. Main-text equations develop the argument; detailed constants are separated into the Appendix.
- [Shabala (2018), The role of environment in the observed Fundamental Plane of radio active galactic nuclei](https://academic.oup.com/mnras/article/478/4/5074/5017792), sections 3-5: connect a physical explanation to observable trends, distinguish populations and interpret why a fitted relation changes. Figures and selected quantitative comparisons support the explanation rather than replacing it with a list of measurements.
- [Yates-Jones, Shabala and Krause (2021), Dynamics of relativistic radio jets in asymmetric environments](https://arxiv.org/abs/2110.03162), Table 1 and section 3: give the setup compactly, show density and velocity morphology, then connect the visible behaviour to the dynamical trends and analytical expectations. The results follow physical topics, not the order in which diagnostics were run.
- [Yates-Jones et al. (2023), CosmoDRAGoN simulations I](https://doi.org/10.1017/pasa.2023.10), sections 2-3: keep the technical framework identifiable, then use a parameter table and representative maps to explain different jet regimes. The text connects dynamics and morphology to observables and relevant physical mechanisms.
- [Cavagnolo et al. (2010), A relationship between AGN jet power and radio power](https://arxiv.org/abs/1006.5699), sections 4.1-4.3: introduce the main relation through a figure, quantify it, then compare it with models and explain important exceptions. Keep assumptions and sample limitations explicit, without retelling the entire data-processing history.
- [Birzan et al. (2008), Radiative efficiency and content of extragalactic radio sources](https://arxiv.org/abs/0806.1929), section 4.7 and Conclusions: explain why a comparison matters, describe the trend before giving the fit, and relate scatter and exceptions to physical interpretation. Its spectral-age analysis is not a request to restore spectral ages to our scope.

## Changes requested for the manuscript

1. **Lead with the science.** Introduce the feedback problem, what existing
   cavity estimates assume, and what the four controlled simulations can
   test. Explain the relevance to observed environments and powers without
   reproducing the source-matching catalogue in the introduction.
2. **Make each results subsection an argument.** State the physical question
   and main finding, point to the figure, give a few representative numbers
   or a meaningful range, and explain the dependence on power, environment
   and stage. Avoid long sequences of case-by-case percentages and control
   outcomes in the same paragraph. Use connected scientific prose.
3. **Keep methods sufficient but economical.** Include a clear setup table,
   actual injector-energy reference, full-cell tracer definition, initial
   gravitational potential, enthalpy conventions and clock equations. Define
   notation once. Introduce numerical procedures where they are needed to
   understand a physical result, not as an account of every analysis step.
4. **Separate the article from the audit.** Put exhaustive snapshot tables,
   solver-counter details, run identifiers, file provenance and secondary
   detector/threshold sweeps in appendices or linked supporting records.
   Preserve claim tags and evidence links in source metadata and the ledger;
   do not expose internal status labels as the scientific narrative.
5. **Do not hide consequential uncertainty.** Retain concise, quantified
   statements about numerical energy changes, boundary exclusions, tracer
   sensitivity and unresolved interpretation wherever they qualify a main
   conclusion. Moving the detailed audit out of the article is not licence
   to imply exact closure, call the enthalpy deficit a measured shock energy,
   or claim a universal radio-power calibration from four histories.
6. **Use figures to explain the physics.** Select central energy-recovery,
   clock/power and X-ray examples with self-contained captions and readable
   comparisons. Discuss what changes and why. Distinguish measurements from
   proposed mechanisms, then end with a short set of supported conclusions
   and their significance for cavity-based feedback estimates.

For the clock discussion specifically, explain the difference between an
elapsed age and a terminal-buoyancy estimate before giving the biases.
Separate early/late evolution, the stellar-dispersion gravity approximation
and frontal/sky area. Use the recent two-page brief as supporting explanation,
not as a requirement to repeat every number or methodological qualification
in each main-text paragraph. Spectral-age inference remains out of scope.

## Example of the intended level of prose

The following is original illustrative wording, not a newly validated result
or a replacement for the numerical qualification of the measurements:

> Even with the lobe pressure and volume known, enthalpy accounts for only
> part of the energy supplied by the jets. The discrepancy is largest for
> the high-power sources, whose lobes contain about 40-50 per cent of the
> delivered energy as enthalpy. Low-power sources are better represented,
> particularly in the cluster atmosphere. We next use the separate thermal,
> kinetic and gravitational budgets to examine the changes in the lobes and
> their surroundings.

Add the relevant figure, evidence and material caveat in the actual draft.
Do not identify the remaining fraction with shock heating, or sum ambient
energy changes and enthalpy without checking displacement-work accounting.

## Requested next action for Barry

Please apply this direction to the next main-text draft using the approved
section order, rather than returning another expanded analysis outline.
Provide the selected figures and captions alongside the narrative and make
clear which detailed checks have moved to supporting material. Preserve the
scientific definitions, review status and reproducibility record.

This handover records Stas's approval and presentation request. It does not
claim approval by other authors, a completed manuscript rewrite, promotion
of provisional science, or acknowledgement from Barry. No numerical products
or manuscript-body paragraphs were changed in this update.
