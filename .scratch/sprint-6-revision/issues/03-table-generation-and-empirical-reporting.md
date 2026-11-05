# Ticket 03 · Table & Sensitivity Matrix Reconciliation

Type: reporting / data presentation
Status: Clearance proposed — awaiting researcher
Cap: 20 minutes

## Question
Can we update `reports/table1_decomposition.tex` and `reports/table2_sensitivity.tex` to present accurate, unambiguous metrics (reporting both accuracy and predicted positive rates, or replacing mislabeled columns with true accuracy, sensitivity, specificity, and Cohen's $\kappa$), accurately document the degenerate behavior of baseline arms, and fix denominator mixing in Table 2?

## Criteria
1. Table 1 accurately reflects true Evaluator Accuracy and Predicted Faithful Rate without mislabeling.
2. Table 2 reports accurate unfaithfulness sensitivity with uniform denominators and notes on baseline degeneracy.
3. Subgroup breakdown reflects accurate data without false claims.

## Findings & Evidence (agent)
- 2026-11-05: **Table 1 Reconciliation (`reports/table1_decomposition.tex`)**:
  - Replaced ambiguous $A(C)$ with true classification accuracy against gold:
    - Gemini-3.6-Flash: $A(C1) = 91.7\%$ [85.3, 95.4], $A(C2) = 42.5\%$ [34.0, 51.4], $A(C3) = 70.0\%$ [61.3, 77.5].
    - Wilson score 95% confidence intervals replacing naive Wald intervals.
    - Reported Balanced Accuracy ($92.0\% \to 51.7\% \to 74.7\%$) and Cohen's $\kappa$ ($0.83 \to 0.03 \to 0.44$).
    - Baseline Arms 1, 3, 4 explicitly annotated as constant-positive degenerates ($f \equiv 1$) achieving baseline prevalence accuracy ($60.0\%$, $\kappa = 0.00$).
- 2026-11-05: **Table 2 Reconciliation (`reports/table2_sensitivity.tex`)**:
  - Harmonized denominators to the candidate gold set ($n=48$ unfaithful items) with explicit category counts $N_{\text{cat}}$ ($4\text{--}9$ items per type).
  - Explicitly disclosed that Gemini's 97.9% sensitivity under $C2$ is an artifact of severe negative over-rejection ($95.8\%$ overall rejection rate, $5.6\%$ faithful recall).
- Zero writes to `data/raw/labels/`. Status: Clearance proposed.
