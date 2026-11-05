# 05 · Methodological Specifics, Translate-Test Context & Limitations

**Status:** ready-for-agent
**Cap:** 30 minutes / Manuscript sections updated

## Context & Objectives
1. Provide exact reproducibility parameters:
   - Gemini API endpoint: `models/gemini-3.6-flash`, version `3.6-flash-07-2026`, temperature 0.0, JSON mode with three-way proposition rubric.
   - mDeBERTa-v3: `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`, classification threshold $\ge 0.5$ on entailment probability.
   - IndicTrans2: 200M dense parameter model, sentence-level batch translation.
   - Passage clusters: exactly 60 authentic passages across 120 items.
2. Literature positioning:
   - Engage with Artetxe et al. (2023) "Revisiting Translate-Test": while translate-test is a strong baseline in high-resource classification, in low-resource asymmetric RAG evaluation, translation distortion triggers a catastrophic false-positive rejection collapse.
3. Scope conclusions carefully:
   - State findings based on the evaluated frontier judge (`Gemini-3.6-Flash`) and neural translation engine (`IndicTrans2-200M`).
   - Replace "doubly adjudicated" with "dual annotation followed by lead author adjudication".
