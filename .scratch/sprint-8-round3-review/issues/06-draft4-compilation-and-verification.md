# 06 · Draft 4 Multi-Format Compilation & Verification

**Status:** ready-for-agent
**Cap:** 30 minutes / All formats built & verified

## Context & Objectives
1. Sync all text modifications across:
   - `paper/manuscript.tex`
   - `paper/manuscript_standalone.tex`
   - `paper/manuscript.html`
   - `reports/table1_decomposition.tex`
   - `paper/nepfaith120_ieee_manuscript.zip`
2. Run test suite `python3 -m pytest` (ensure all tests pass).
3. Verify zero diff against frozen layers (`src/analyze/`, `src/report/`).
4. Verify gold labels remain untouched.
