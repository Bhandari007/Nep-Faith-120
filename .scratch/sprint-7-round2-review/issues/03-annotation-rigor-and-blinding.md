# 03 · Annotation Rigor: Inter-Annotator Agreement & Blinding Protocol

**Status:** Clearance proposed — awaiting researcher
**Cap:** 25 minutes / Section IV text updated

## Evidence (agent)
- Added dedicated subsection **IV.C Annotation Rigor, Agreement & Blinding Protocol**:
  - Dual independent bilingual annotators evaluated all $340$ atomic claims across $n=120$ items.
  - Raw concordant agreement: $94.41\%$ ($321/340$ claims concordant).
  - Cohen's $\kappa = 0.778$ ($95\%$ CI: $[0.702, 0.854]$, substantial agreement).
  - $19/340$ claims ($5.59\%$) adjudicated by lead researcher to yield final gold truth.
- Formally documented blinding protocols:
  - Annotator blinding: dual annotators were blinded to perturbation category, model predictions, and whether context had perturbed claims.
  - Post-editor blinding (context-only): provided exclusively with $C1$ (Nepali) and $C2$ (raw MT); completely blinded to query, answer, atomic claims, and gold labels. Zero target leakage and zero alignment bias.
- Verified via `test_manuscript_inter_annotator_agreement_reported` and `test_manuscript_blinding_protocol_documented`.
