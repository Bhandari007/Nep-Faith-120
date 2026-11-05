# 02 · Headline Attribution Reframe & Paired Bootstrap CIs

**Status:** Clearance proposed — awaiting researcher
**Cap:** 30 minutes / Manuscript text updated

## Evidence (agent)
- Reframed headline attribution across Abstract, Section I, Section III, Section VI, and Section IX:
  - Eliminated claims of "contribute roughly equally".
  - Established that evaluators exhibit strong native Devanagari grounding ($91.7\%$ for Gemini, $75.0\%$ for mDeBERTa).
  - Evaluator failure under $C2$ runs through the machine translation pathway via near-constant rejection ($94.4\%$ false unfaithfulness rate).
  - Human post-editing recovers $55.9\%$ of lost accuracy for Gemini and $75.7\%$ for mDeBERTa-v3.
  - The remaining gap reflects residual translation divergence and source-anchored gold alignment, not cross-lingual reasoning limits ($A(C1) > A(C3)$).
- Reported paired cluster-bootstrap 95% CIs on recovery ratio $\rho_{\text{MT}}$:
  - Gemini-3.6-Flash: $[39.3, 73.7]\%$
  - mDeBERTa-v3: $[52.5, 106.1]\%$
- Verified via `test_manuscript_attribution_sign_correct` and `test_manuscript_reports_recovery_bootstrap_ci`.
