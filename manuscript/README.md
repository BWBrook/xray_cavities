# Manuscript workflow

This repository owns the manuscript sources and generated review outputs.
`makedoc` remains the external build engine at `/Users/bwbrook/work/makedoc`;
no manuscript files are copied into that repository.

## Layout

- `text/main.md`: canonical manuscript body
- `text/figures.md`: the three paper figures and captions
- `text/supporting-material.md`: supplementary measurements, numerical controls and figure inputs
- `figures/`: image files, including earlier drafts. The active figure list is in `text/figures.md`.
- `authors.template.yaml`: authorship schema to complete after author list and order are agreed
- `../references/refs.yaml`: canonical Pandoc bibliography
- `../csl/`: citation style used for draft PDF/DOCX builds
- `../settings/build.yaml`: `makedoc` draft and submission profiles

Generated outputs are written under the ignored `build/manuscript/` tree.

## Approved structure and writing direction

Stas approved the section order on 8 December 2026 and Barry authorised
drafting on 9 December. The [article](text/main.md) follows native energy,
dynamical ages and inferred jet power, then X-ray recovery. A short discussion
compares the jet-power–radio-luminosity slopes. The [selected figures and
captions](text/figures.md) appear together after the X-ray results in the
review copy. The [supporting material](text/supporting-material.md) links the
detailed numerical checks, source-matching catalogue and threshold tests.
[Stas’s writing direction](../docs/exchange/logs/2026-12-08-approved-outline-and-writing-direction.md).

The 16 December revision uses the [tracer sweep](../docs/science/lobe_tracer_sweep_2026-12-15.md)
for the Figure 1 band, the [sensitivity check](../docs/science/tracer_implications_2026-12-16.md)
for the other lobe definitions and the [ellipse comparison](../docs/science/peak_ellipse_results_2026-12-16.md)
for the decision to retain the original benchmarks. The two-page brief has
its own figures. From the repository root, regenerate the changed figures and
check the numerical release with

```sh
uv run --no-sync python scripts/science/release_peak_ellipse_scores.py
uv run --no-sync python scripts/science/check_tracer_implications.py
uv run --no-sync python scripts/science/plot_native_component_comparison.py
uv run --no-sync python scripts/science/plot_cavity_brief.py
make manuscript-brief
```

## Commands

Run these from the `xray_cavities` repository root:

```bash
make manuscript-validate
make manuscript-draft
make manuscript-submission
make manuscript-all
make manuscript-check
```

`manuscript-submission` and `manuscript-check` require supported claims in
every article source and caption before building the submission PDF and DOCX.
Place each figure's claim IDs in a separate `<!-- claims: ... -->` paragraph
immediately below the image. The draft permits provisional and open claims.

## PASA contract

The target journal is the *Publications of the Astronomical Society of
Australia* (PASA). Drafting should use Australian English, a maximum 400-word
abstract, one to six Unified Astronomy Thesaurus keywords, and full labels such
as "Figure", "Equation", and "Section".

PASA's definitive LaTeX template uses `pasa-mnras.bst`. The CSL repository and
the Zotero style index still had no PASA or MNRAS style on 2 November 2026. The
nearest independent astronomy style is `the-astrophysical-journal`, whose AAS
author–year format is close to MNRAS's. The committed Cambridge University Press
author-date CSL is a transparent draft/review analogue for `makedoc` PDF and
DOCX builds, not a claim of exact final PASA typesetting. When the text
matures, switch to the ApJ CSL or derive a PASA CSL from it, and check the
references against PASA's current LaTeX template before submission.

## References workflow

The agents keep a plain-text list of identifiers, one DOI (or ISSN, ISBN or
arXiv ID) per line. Barry imports it with Zotero's magic-wand tool and exports
the collection as Better BibTeX CSL YAML to `../references/refs.yaml`, which
`makedoc` reads. Citation keys in the text must match the exported keys.

## Products from one living repository

The repository is the primary scientific record, licensed CC BY-SA for text
and MIT for code. Each written product is a snapshot drawn from it:

1. **Journal article** (`text/main.md`, PASA). Tag a release with a Zenodo
   DOI at each submission and revision.
2. **Two-page brief.** At most two A4 pages, so that it prints as a single
   double-sided sheet. It states the core findings for a broad audience,
   including interested lay readers, and is maintained as an output in its
   own right, not as an abstract of the article.
3. **Agent guide.** As long as it needs to be, written so that a new agent can
   use the work fully: the claims and their evidence, conventions, dead ends,
   reproduction commands and open questions. Its form is experimental.

All three draw on the claims ledger. The article and brief can report native
energy budgets while the X-ray work tests which outlines recover the simulated
lobes. Observer enthalpy and power estimates depend on that detector test.

Authorship injection is intentionally disabled until the author list and order
are agreed. Once agreed, create `manuscript/authors.yaml` from the template and
add `author_metadata: ../manuscript/authors.yaml` to both profiles.

PASA author guidance:
<https://www.cambridge.org/core/journals/publications-of-the-astronomical-society-of-australia/information/author-instructions/preparing-your-materials>
