# Manuscript workflow

This repository owns the manuscript sources and generated review outputs.
`makedoc` remains the external build engine at `/Users/bwbrook/work/makedoc`;
no manuscript files are copied into that repository.

## Layout

- `text/main.md`: canonical manuscript body
- `text/figures.md`: selected paper figures and captions
- `figures/`: image files, including earlier drafts. The active figure list is in `text/figures.md`.
- `authors.template.yaml`: authorship schema to complete after author list and order are agreed
- `../references/refs.yaml`: canonical Pandoc bibliography
- `../csl/`: citation style used for draft PDF/DOCX builds
- `../settings/build.yaml`: `makedoc` draft and submission profiles

Generated outputs are written under the ignored `build/manuscript/` tree.

## Approved structure and writing direction

On 8 December 2026 Stas approved the working order: introduction;
simulations and energy reference; native enthalpy recovery; dynamical
ages and powers; X-ray recovery; discussion; conclusions. The core sequence
is energy -> clocks -> projection, with a short radio-power comparison in
the discussion. The current manuscript body has not yet been fully recast
into that outline.

The next article draft should use physical arguments, central figures and
selected quantitative results, rather than the dense sequence of analysis
checks. Keep interpretation-changing limitations explicit and move the
exhaustive audit to supporting material. The [supervisor's writing direction](../docs/exchange/logs/2026-12-08-approved-outline-and-writing-direction.md)
gives six first-author examples by Shabala, Yates-Jones, Cavagnolo and Birzan
and concrete instructions for Barry. This applies to the journal article,
not to the completeness of internal analysis records or the agent guide.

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
