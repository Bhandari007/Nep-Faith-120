# 01 · Table I Majority Baseline, Per-Class Metrics & Meta-Note Purge

**Status:** Clearance proposed — awaiting researcher
**Cap:** 30 minutes / Table I and LaTeX/HTML synced

## Evidence (agent)
- Added explicit **Majority Class Baseline (Always Faithful)** row in `reports/table1_decomposition.tex` and `paper/manuscript.html` ($60.0\%$ accuracy, $\kappa=0.00$, balanced accuracy $50.0\%$).
- Reported per-class **Faithful Recall (Sensitivity)**:
  - Gemini-3.6-Flash: $90.3\% (C1) \to 5.6\% (C2) \to 51.4\% (C3)$.
  - mDeBERTa-v3: $63.9\% (C1) \to 8.3\% (C2) \to 50.0\% (C3)$.
  - LaBSE: $31.9\% (C1) \to 18.1\% (C2) \to 26.4\% (C3)$.
- Purged defensive meta-note (*"All architectures evaluated using genuine model inferences..."*).
- Clarified positive class definition: Faithful ($Y=1$, ground truth base rate $60.0\%$).
- Replaced "chance accuracy" with "below majority class baseline driven by near-constant rejection".
- Verified via `test_table1_contains_majority_baseline`, `test_table1_contains_faithful_recall`, and `test_table1_no_defensive_meta_note`.
