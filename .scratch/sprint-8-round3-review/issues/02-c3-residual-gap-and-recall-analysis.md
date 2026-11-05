# 02 · C3 Residual Gap & 51.4% Faithful Recall Analysis

**Status:** ready-for-agent
**Cap:** 30 minutes / Empirical analysis added

## Context & Objectives
1. Reviewer asked: "What specifically does post-editing fail to fix?" and "Substantiate why residual gap is not evaluator reasoning limits."
2. In C3, Gemini achieves 51.4% faithful recall (down from 90.3% in C1).
3. Add qualitative breakdown in Section VI:
   - Strict conjunction penalty: items average 2.83 claims each; failure on 1 claim rejects entire item.
   - Calendar domain mismatch: B.S. dates (e.g., 2078 B.S.) were preserved by post-editors without conversion to Gregorian (2021 A.D.), causing models to reject claims as unsupported.
   - Paraphrastic divergence: English translation introduces subtle lexical drift, triggering false "Not-in-context" judgments by judges adhering to strict rubric entailment.
