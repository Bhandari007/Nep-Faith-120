# 07 · Draft 4 Compilation & Validation Suite

**Status:** ready-for-agent
**Cap:** 30 minutes / All formats built & verified

## Context & Objectives
1. Synchronize all tables, text, formulas, and references across:
   - `reports/table1_decomposition.tex`
   - `paper/manuscript.tex`
   - `paper/manuscript_standalone.tex`
   - `paper/manuscript.html`
   - `paper/references.bib`
   - `paper/nepfaith120_ieee_manuscript.zip`
2. Run test suite: ensure 83+ tests pass.
3. Freeze check: `git diff sprint-1-frozen -- src/analyze/ src/report/` outputs zero diff.
4. Gold labels: zero modifications to `data/raw/labels/`.
