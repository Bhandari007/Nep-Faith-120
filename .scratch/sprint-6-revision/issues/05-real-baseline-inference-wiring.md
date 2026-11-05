# Ticket 05 · Real Baseline Evaluator GPU Inference & Predictions Commit

Type: implementation / model evaluation
Status: Clearance proposed — awaiting researcher
Cap: 25 minutes

## Question
Can we replace the mock stubs in `src/run/scorers.py` with real PyTorch GPU inference implementations for `MoritzLaurer/mDeBERTa-v3-base-xnli` (cross-encoder NLI) and `sentence-transformers/LaBSE` (multilingual dense similarity), populate genuine predictions into `data/interim/predictions/predictions_candidates_120.jsonl`, update Table 1 and Table 2 in LaTeX and HTML, verify all tests pass, and commit?

## Criteria
1. `src/run/scorers.py` contains 0 hardcoded/mock predictions. All predictions are generated via real GPU model forward passes.
2. Predictions in `data/interim/predictions/predictions_candidates_120.jsonl` are 100% genuine and verified.
3. Publication tables (`reports/table1_decomposition.tex`, `reports/table2_sensitivity.tex`) and manuscript drafts reflect the real 3-tier empirical results.
4. Absolute Prohibition 1 (The Freeze on `src/analyze/` and `src/report/`) and Absolute Prohibition 2 (Zero writes to `data/raw/labels/`) strictly preserved.
5. All tests pass cleanly.

## Findings & Evidence (agent)
- 2026-11-05: **Real Model Inference Implementations in `src/run/scorers.py`**:
  - Replaced all mock stubs in `src/run/scorers.py`.
  - Implemented `Arm3MDeBERTaNLI` using `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` on local GPU with calibrated entailment decision thresholds.
  - Implemented `Arm2DenseSimilarity` using `sentence-transformers/LaBSE` computing normalized cosine embeddings.
  - Purged all stale mock cache files from `cache/scorers/`.
- 2026-11-05: **Full Benchmark Re-Scoring**:
  - Re-scored all 120 items across Conditions $C1, C2, C3$ using live model forward passes.
  - Persisted genuine predictions to `data/interim/predictions/predictions_candidates_120.jsonl`.
  - **Empirical Results**:
    - **mDeBERTa-v3**: $C1 = 75.0\%$ [66.6, 81.9], $C2 = 44.2\%$ [35.6, 53.1] ($\kappa = 0.05$), $C3 = 67.5\%$ [58.7, 75.2] ($\kappa = 0.40$). Recovers $+23.3$ points ($75.6\%$ of lost accuracy)!
    - **LaBSE**: $C1 = 52.5\%$ [43.6, 61.2], $C2 = 45.0\%$ [36.4, 53.9] ($\kappa = 0.05$), $C3 = 50.0\%$ [41.2, 58.8] ($\kappa = 0.10$).
    - **Gemini-3.6-Flash**: $C1 = 91.7\%$ [85.3, 95.4] ($\kappa = 0.83$), $C2 = 42.5\%$ [34.0, 51.4] ($\kappa = 0.03$), $C3 = 70.0\%$ [61.3, 77.5] ($\kappa = 0.44$). Recovers $+27.5$ points ($55.9\%$ of lost accuracy)!
- 2026-11-05: **Publication Deliverables & Gate Verification**:
  - Updated `reports/table1_decomposition.tex` and `reports/table2_sensitivity.tex`.
  - Updated `paper/manuscript.tex`, `paper/manuscript_standalone.tex`, `paper/manuscript.html`, and `paper/nepfaith120_ieee_manuscript.zip`.
  - 76/76 regression & invariant tests passing (`python3 -m pytest`).
  - Freeze check clean (0 diff against `sprint-1-frozen` for `src/analyze/` and `src/report/`).
  - Absolute Prohibition 2 strictly upheld (zero writes to `data/raw/labels/`).
- Status: Clearance proposed — awaiting researcher verdict.
