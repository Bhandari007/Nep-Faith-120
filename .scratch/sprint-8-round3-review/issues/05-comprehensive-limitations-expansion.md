# 05 · Comprehensive Limitations Expansion

**Status:** ready-for-agent
**Cap:** 25 minutes / Section VIII updated

## Context & Objectives
1. Reviewer noted limitations section was too brief.
2. Expand Section VIII (Limitations) to explicitly address:
   - Single annotator-language pair: Dual annotators are native Nepali bilinguals, but inter-annotator agreement was evaluated within this cohort; broader multi-dialect consensus across regional varieties of Nepali remains future work.
   - Synthetic perturbations vs. naturalistic RAG hallucinations: Injected errors (entity swaps, negation flips) test boundary discrimination, whereas real generator hallucinations often exhibit subtle ungrounded confabulation.
   - Sports quota domain breakdown: 12 items (10%) represent high-density entity tracking; aggregate performance is reported, and domain-stratified variance remains an area for larger future benchmarks.
   - Calendar normalization scope: Bikram Sambat to Gregorian conversion was intentionally treated as domain adaptation outside minimal-pair syntactic post-editing scope.
