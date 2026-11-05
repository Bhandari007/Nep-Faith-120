# 03 · C3 35-Item Root Cause Audit & Lower-Bound Reframe

**Status:** ready-for-agent
**Cap:** 30 minutes / Section VI updated

## Context & Objectives
1. Document the complete census audit of all 35 faithful items rejected by Gemini under $C3$:
   - 14 items (40.0%): Post-editing introduced errors or left severe translation corruptions in context (e.g., date alterations, number scaling errors like 319,000 to 3 million, dropped calendar systems).
   - 1 item (2.9%): Gold-label / claim generation typo (`item_077`, claim cited FY 2130/81). Gemini correctly rejected this hallucinated year. Transparently log this finding.
   - 20 items (57.1%): Evaluator lexical hyper-strictness and world knowledge requirements (e.g., TU vs. Trivi acronym, lingo vs. pole).
2. Scientific framing: Because minimal human post-editing is imperfect and leaves residual corruptions in 40% of failures, $C3$ is a conservative, imperfect ceiling. Consequently, $\rho_{\text{MT}}$ represents a **lower bound** on the true proportion of evaluation degradation attributable to translation noise.
