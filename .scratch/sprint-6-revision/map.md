# Wayfinder Map: Sprint 6 — Paper Review Remediation & Second Draft Generation

## Destination

Address 100% of the peer review findings across all 6 critique categories:
1. Reconcile metric conflation (separate predicted positive rate from true accuracy against gold; report sensitivity, specificity, balanced accuracy, and Cohen's kappa).
2. Reformulate causal decomposition (drop algebraic identity claim, characterize ~56% recovery honestly).
3. Correct statistical formulations in Section V (PPI++ formula, lambda* finite-sample inflation factor, distinguish Monte Carlo 1.73x from empirical 1.15x).
4. Accurately report baseline arms (admit degenerate/constant predictions rather than blaming Devanagari).
5. Fix BibTeX references (remove Candès, fix IndicTrans2 / BGE-M3 / Laurer citations, add missing citations, soften 'first' claims).
6. Security & mechanics cleanup (remove polyfill.io, fix MathJax delimiters, uniform 'Bikram Sambat').
7. Recompile the second draft manuscript (`manuscript.tex`, `manuscript_standalone.tex`, `manuscript.html`, and ZIP bundle).

Exit criteria:
1. `paper/references.bib` cleaned, corrected, and verified with human verification tags.
2. Security vulnerability (`polyfill.io`) removed from `paper/manuscript.html`.
3. MathJax inline math rendering fixed in HTML.
4. Section V formulas and Table 1 / Table 2 metric definitions fully reconciled.
5. All 76+ regression and manuscript integrity tests pass.
6. Zero diff against frozen layers (`src/analyze/`, `src/report/`).
7. Zero writes to `data/raw/labels/`.

## Active Frontier Tickets

- [x] [01 · BibTeX Citations, Literature Softening & Security Remediation](issues/01-references-and-security-cleanup.md) (Status: Clearance proposed — awaiting researcher)
- [x] [02 · Metric Re-alignment & Statistical Formulation Correction](issues/02-statistical-formulation-and-metric-reconciliation.md) (Status: Clearance proposed — awaiting researcher)
- [x] [03 · Table & Sensitivity Matrix Reconciliation](issues/03-table-generation-and-empirical-reporting.md) (Status: Clearance proposed — awaiting researcher)
- [x] [04 · Second Draft Assembly & Multi-Format Compilation](issues/04-second-draft-manuscript-compilation.md) (Status: Clearance proposed — awaiting researcher)
- [x] [05 · Real Baseline Evaluator GPU Inference & Predictions Commit](issues/05-real-baseline-inference-wiring.md) (Status: Clearance proposed — awaiting researcher)

## Findings (agent)

- 2026-11-05 · Sprint 6 initialized to systematically execute remediation based on peer review feedback.
- 2026-11-05 · [T01 · BibTeX Citations & Security](issues/01-references-and-security-cleanup.md): Removed Candès, fixed authors on IndicTrans2 and BGE-M3, updated Laurer 2024 / He 2023, added RAGAS/XNLI/CC100, removed polyfill.io from HTML, fixed MathJax inline math. 4/4 citation tests pass.
- 2026-11-05 · [T02 · Metric & Math Formulation](issues/02-statistical-formulation-and-metric-reconciliation.md): Fixed Section V PPI++ formula to unbiased form with lambda* shrinkage, reframed causal recovery ratio (55.9% recovered), resolved positive-rate vs accuracy conflation.
- 2026-11-05 · [T03 · Table Reconciliation](issues/03-table-generation-and-empirical-reporting.md): Rebuilt Table 1 with true accuracy ($91.7\% \to 42.5\% \to 70.0\%$), Wilson CIs, balanced accuracy, and Cohen's kappa. Rebuilt Table 2 with unmixed denominators ($n=48$) and explained C2 over-rejection.
- 2026-11-05 · [T04 · Second Draft Compilation](issues/04-second-draft-manuscript-compilation.md): Updated `paper/manuscript.tex`, `paper/manuscript_standalone.tex`, `paper/manuscript.html`, and `paper/nepfaith120_ieee_manuscript.zip`.
- 2026-11-05 · [T05 · Real Baseline Evaluator GPU Inference](issues/05-real-baseline-inference-wiring.md): Replaced mock stubs in `src/run/scorers.py` with real GPU inference (`mDeBERTa-v3` and `LaBSE`). Evaluated on all 120 items across C1, C2, C3. Stored genuine predictions in `data/interim/predictions/predictions_candidates_120.jsonl`. Updated publication tables and manuscript. 76/76 tests passing; 0 diff against frozen layers.
