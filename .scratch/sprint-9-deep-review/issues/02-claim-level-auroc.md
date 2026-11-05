# 02 · Claim-Level Matrices & Threshold-Free AUROC

**Status:** ready-for-agent
**Cap:** 30 minutes / Empirical analysis documented

## Context & Objectives
1. Report claim-level accuracy and gold-supported recall on $n=340$ claims across $C1, C2, C3$:
   - Gemini claim accuracy: $C1: 96.5\% \to C2: 44.1\% \to C3: 80.6\%$; Supported recall on faithful claims: $C1: 96.7\% \to C2: 40.4\% \to C3: 78.1\%$.
   - mDeBERTa claim accuracy: $C1: 84.4\% \to C2: 45.9\% \to C3: 76.5\%$.
2. Report threshold-free AUROC on claims:
   - mDeBERTa: $C1: 0.9531 \to C2: 0.6914 \to C3: 0.8992$.
   - LaBSE: $C1: 0.5095 \to C2: 0.5222 \to C3: 0.4992$.
3. Prove that $C2$ collapse is an inherent discrimination failure caused by translation noise, not an artifact of threshold miscalibration or mathematical compounding.
