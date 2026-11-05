# Ticket 04 · Second Draft Assembly & Multi-Format Compilation

Type: paper drafting / compilation
Status: Clearance proposed — awaiting researcher
Cap: 30 minutes

## Question
Can we assemble the complete Second Draft incorporating all revisions into `paper/manuscript.tex`, compile `paper/manuscript_standalone.tex`, generate `paper/manuscript.html` with fixed styling and no insecure scripts, package `paper/nepfaith120_ieee_manuscript.zip`, and verify all tests pass?

## Criteria
1. `paper/manuscript.tex` cleanly incorporates all reviewer revisions across abstract, intro, related work, formulation, stats, evaluators, results, and limitations.
2. `paper/manuscript_standalone.tex` is self-contained and compilable.
3. `paper/manuscript.html` renders cleanly with MathJax and zero insecure external scripts.
4. Overleaf bundle `.zip` is updated.
5. All 76+ test cases pass cleanly.

## Findings & Evidence (agent)
- 2026-11-05: **Draft 2 Compiled**:
  - `paper/manuscript.tex`: Fully overhauled with all peer review revisions:
    - Affiliations filled in (Tribhuvan University).
    - Mislabeled metric replaced with true classification accuracy ($A(C)$) and share judged faithful ($\hat{P}_+$).
    - Balanced accuracy and Cohen's $\kappa$ incorporated.
    - Softened claims ("to our knowledge", ~56% recovered instead of "conclusively proves dominant").
    - Baseline arms accurately reported as uncalibrated degenerates rather than attributing to Devanagari text.
    - Added citations: RAGAS (`es2024ragas`), XNLI (`conneau2018xnli`), CC100 (`conneau2020cc100`), PPI++ (`angelopoulos2023ppip`), DeBERTaV3 (`he2023deberta`).
  - `paper/manuscript_standalone.tex`: Re-generated with inlined tables.
  - `paper/manuscript.html`: Completely updated with purged `polyfill.io`, MathJax inline math configuration, and updated text and tables.
  - `paper/nepfaith120_ieee_manuscript.zip`: Rebuilt and verified with standalone LaTeX, master TeX, BibTeX, and both table files.
  - Test suite: 76/76 tests pass cleanly (`python3 -m pytest`).
- Status: Clearance proposed — awaiting researcher verdict.
