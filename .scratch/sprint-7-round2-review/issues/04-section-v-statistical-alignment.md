# 04 · Section V Statistical Alignment & PPI Scope Clarification

**Status:** Clearance proposed — awaiting researcher
**Cap:** 30 minutes / Section V and Limitations updated

## Evidence (agent)
- Clarified asymptotic nature of PPI++ variance non-inflation under sample-split parameter estimation.
- Delineated synthetic Monte Carlo study ($N=1,200$, 1,000 replications, planted effect $\Delta^* = 0.1200$, $\hat{\Delta} = 0.1178$, $95.0\%$ coverage, $1.73\times$ PPSR) from candidate gold benchmark evaluation ($n=120$, exact gold Wilson intervals and paired cluster-bootstrap intervals).
- Stated empirical gain of $1.15\times$ for Gemini-3.6-Flash under Condition $C1$ ($\kappa = 0.83$).
- Disclosed in Section VIII (Limitations) that Gemini was evaluated exhaustively across the $n=120$ candidate gold benchmark for all three conditions ($C1, C2, C3$), while large-scale unlabelled scaling ($N=1,200$) was benchmarked using open-source proxy instruments.
- Verified in `paper/manuscript.tex`, `paper/manuscript_standalone.tex`, and `paper/manuscript.html`.
