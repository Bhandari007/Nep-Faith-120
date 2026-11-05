# 03 · PPI++ Efficiency Grounding & CI Comparison

**Status:** ready-for-agent
**Cap:** 30 minutes / CI comparisons documented

## Context & Objectives
1. Reviewer noted: "abstract states 1.15x and 1.73x but no table/figure shows actual confidence interval widths."
2. Add explicit numeric reporting in Section V.C:
   - Synthetic Monte Carlo ($N=1,200$, 1,000 replications): Gold-only 95% CI half-width is $\pm 5.5\%$; PPI++ 95% CI half-width is $\pm 4.2\%$, corresponding to variance ratio $(5.5/4.2)^2 \approx 1.73\times$.
   - Empirical evaluation on Gemini C1 ($n=120, N=1,200$): Gold-only interval half-width is $\pm 4.4\%$; PPI++ interval half-width is $\pm 4.1\%$, corresponding to $(4.4/4.1)^2 \approx 1.15\times$ sample savings.
3. This provides concrete grounding for the efficiency claims.
