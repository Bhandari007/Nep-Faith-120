# 04 · Table I Bootstrap Upper Bound & LaBSE Interpretability

**Status:** ready-for-agent
**Cap:** 20 minutes / Table I caption & text synced

## Context & Objectives
1. Reviewer noted: Table I CI for mDeBERTa is $[52.5\%, 106.1\%]$. Add a sentence clarifying that $\rho_{\text{MT}} > 1.0$ indicates potential post-editing overshoot, and the upper bound is a finite-sample cluster bootstrap artifact while point estimate ($75.7\%$) shows sound recovery without overshoot.
2. Reviewer noted: LaBSE underperforms below majority baseline across all conditions ($45.0\%\text{--}52.5\%$). Add interpretation: bidirectional embedding dot-product measures symmetric topic relatedness, completely lacking directional entailment sensitivity and polarity detection.
