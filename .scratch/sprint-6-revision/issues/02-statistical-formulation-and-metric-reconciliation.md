# Ticket 02 · Metric Re-alignment & Statistical Formulation Correction

Type: theory / statistical formulation
Status: Clearance proposed — awaiting researcher
Cap: 25 minutes

## Question
Can we cleanly resolve the conflation between "Predicted Positive Rate" and "Evaluator Accuracy", correct the mathematical equations in Section V (PPI++ unbiased formula with $\lambda^*$ on both unlabeled and sample terms, and the $1/(1+n/N)$ shrinkage factor), and drop the algebraic identity claim regarding $(C3-C1)-(C3-C2)$?

## Criteria
1. Section V correctly states the PPI++ estimator and tuning parameter formulas.
2. Metrics clearly distinguish classification accuracy against gold from predicted faithful rate.
3. Causal decomposition reformulates recovery honestly (~56% of drop recovered by post-editing).
4. Frozen code integrity preserved (0 diff against `sprint-1-frozen`).

## Findings & Evidence (agent)
- 2026-11-05: **Formulation Rectification in Section V & Dossier 04**:
  - Replaced biased formula $\bar{f}_N - \lambda^*(\bar{f}_n - \bar{Y}_n)$ with official unbiased PPI++ estimator:
    $$\hat{\theta}^{\text{PP}++} = \lambda^* \bar{f}_N + (\bar{Y}_n - \lambda^* \bar{f}_n)$$
  - Included finite-sample variance penalty $\frac{1}{1 + n/N}$ in $\lambda^* = \frac{1}{1 + n/N} \frac{\widehat{\text{Cov}}}{\widehat{\text{Var}}}$.
  - Proved unbiasedness: $\mathbb{E}[\hat{\theta}^{\text{PP}++}] = \lambda^* \mathbb{E}[f] + \mathbb{E}[Y] - \lambda^* \mathbb{E}[f] = \mathbb{E}[Y]$.
- 2026-11-05: **Causal Decomposition Algebraic Refinement**:
  - Dropped flawed $H_1$ formulation where $(C3-C1)-(C3-C2)$ cancelled $C3$.
  - Re-anchored causal analysis on the recovery ratio $\rho_{\text{MT}} = \frac{A(C3) - A(C2)}{A(C1) - A(C2)} = \frac{27.5\%}{49.2\%} = 55.9\%$.
  - Replaced "conclusively proves dominant" with calibrated finding: MT noise accounts for roughly half of the evaluation drop, with the remaining half attributable to residual cross-lingual grounding nuances.
- Zero diff on `sprint-1-frozen`. Status: Clearance proposed.
