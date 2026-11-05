# 06 · Draft 3 Multi-Format Compilation & Validation Suite

**Status:** Clearance proposed — awaiting researcher
**Cap:** 30 minutes / All formats built & tests passing

## Evidence (agent)
- Synchronized all text, formulas, and tables across:
  - `reports/table1_decomposition.tex`
  - `paper/manuscript.tex`
  - `paper/manuscript_standalone.tex`
  - `paper/manuscript.html`
  - `paper/nepfaith120_ieee_manuscript.zip`
- Ran full test suite: **83/83 passed** (including 7 new Draft 3 invariant tests).
- Verified freeze tag integrity: `git diff sprint-1-frozen -- src/analyze/ src/report/` outputs zero diff.
- Verified gold label immutability: zero modifications to `data/raw/labels/`.
