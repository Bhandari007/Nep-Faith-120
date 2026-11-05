# 01 · Table I Reconciled Metrics & 60-Cluster Robust CIs

**Status:** ready-for-agent
**Cap:** 30 minutes / Table I updated

## Context & Objectives
1. Model naming: Explicitly label dense baseline as `sentence-transformers/LaBSE`.
2. Confusion matrix reconciliation:
   - LaBSE $C1$: TP = 25/72 ($34.7\%$), TN = 38/48 ($79.2\%$), Acc = $52.5\%$, BalAcc = $56.9\%$, $\kappa = 0.12$.
   - LaBSE $C2$: TP = 9/72 ($12.5\%$), TN = 45/48 ($93.8\%$), Acc = $45.0\%$, BalAcc = $53.1\%$, $\kappa = 0.05$.
   - LaBSE $C3$: TP = 20/72 ($27.8\%$), TN = 40/48 ($83.3\%$), Acc = $50.0\%$, BalAcc = $55.6\%$, $\kappa = 0.10$.
   - LaBSE $\rho_{\text{MT}}$: Mark as `n/a` (unstable across 9-item baseline fluctuation).
3. Cluster-robust accuracy CIs: Replace naive Wilson intervals with 60-passage cluster-robust sandwich intervals:
   - Gemini $C1$: $91.7\%$ [86.4, 97.0]; $C2$: $42.5\%$ [36.2, 48.8]; $C3$: $70.0\%$ [62.4, 77.6].
   - mDeBERTa $C1$: $75.0\%$ [67.1, 82.9]; $C2$: $44.2\%$ [37.7, 50.6]; $C3$: $67.5\%$ [60.0, 75.0].
   - LaBSE $C1$: $52.5\%$ [46.1, 58.9]; $C2$: $45.0\%$ [38.6, 51.4]; $C3$: $50.0\%$ [43.8, 56.2].
