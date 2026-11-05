# Wayfinder Map: Sprint 7 — Paper Review Round 2 Remediation & Third Draft Polish

## Destination

Address 100% of the findings from Round 2 Peer Review:
1. **Provenance & Table Presentation**: Remove defensive meta-note in Table I; add Majority-Class baseline row ($60.0\%$ accuracy, $\kappa=0.00$); define positive class clearly; report per-class performance (Faithful Recall / Sensitivity alongside Accuracy).
2. **Headline Attribution Sign Fix**: Reframe headline finding in Abstract, Introduction, and Conclusion. Evaluators have strong native Devanagari grounding ($91.7\%$ for Gemini, $75.0\%$ for mDeBERTa). Translate-then-evaluate causes a catastrophic false-alarm collapse (rejecting $>94\%$ of claims), which minimal human post-editing recovers by $55.9\%$ (Gemini) and $75.7\%$ (mDeBERTa). The remaining deficit reflects residual translation divergence and source-anchored gold alignment, not poor Devanagari reasoning.
3. **Paired Bootstrap CIs**: Report paired cluster-bootstrap 95% CIs on recovery ratio $\rho_{\text{MT}}$ ($[39.3\%, 73.7\%]$ for Gemini, $[52.5\%, 106.1\%]$ for mDeBERTa).
4. **Statistical Claims Reconciliation**: Clarify asymptotic nature of PPI variance bounds; clearly delineate Monte Carlo synthetic study ($1.73\times$ PPSR, 95% coverage) from candidate benchmark evaluation ($n=120$, exact gold Wilson intervals). Clarify unlabelled corpus evaluation and proxy arms.
5. **Human Annotation Protocol & Inter-Annotator Agreement**: Report dual-annotator statistics ($n=340$ claims, $94.41\%$ agreement, Cohen's $\kappa=0.778$, $5.59\%$ lead author adjudicated). Explicitly detail blinding protocol (annotators blinded to perturbation types; post-editors strictly context-only, blinded to queries, answers, claims, and gold labels — zero alignment bias).
6. **Reference Verification & Completion**: Correct TMLR IndicTrans2 14-author list (remove P. Bhattacharyya); correct Gao, Sicilia, Shi authors; add verified citations for TruLens, mFACT, MultiWikiQHalluA, BHRAM-IL, IndicXNLI.
7. **Manuscript & Artifact Recompilation**: Recompile LaTeX manuscript, standalone LaTeX, HTML viewer, and ZIP package. Verify all tests pass and freeze tags remain intact.

Exit criteria:
1. Zero defensive meta-notes in manuscript or tables; majority-class baseline and faithful recall included.
2. Sign of headline claim aligned with empirical data ($A(C1) > A(C3)$); paired cluster bootstrap CIs reported.
3. Inter-annotator agreement ($\kappa = 0.778$) and blinding protocols explicitly documented in Section IV.
4. BibTeX references 100% accurate with primary source verification tags.
5. All tests passing; 0 diff against frozen layers; zero writes to gold labels.

## Active Frontier Tickets

- [ ] [01 · Table I Majority Baseline, Per-Class Metrics & Meta-Note Purge](issues/01-table-majority-baseline-and-cleanup.md) (Status: ready-for-agent)
- [ ] [02 · Headline Attribution Reframe & Paired Bootstrap CIs](issues/02-headline-attribution-reframe-and-bootstrap.md) (Status: ready-for-agent)
- [ ] [03 · Annotation Rigor: Inter-Annotator Agreement & Blinding Protocol](issues/03-annotation-rigor-and-blinding.md) (Status: ready-for-agent)
- [ ] [04 · Section V Statistical Alignment & PPI Scope Clarification](issues/04-section-v-statistical-alignment.md) (Status: ready-for-agent)
- [ ] [05 · References Verification & Citation Gap Closure](issues/05-references-verification-and-gap-closure.md) (Status: ready-for-agent)
- [ ] [06 · Draft 3 Multi-Format Compilation & Validation Suite](issues/06-draft3-compilation-and-validation.md) (Status: ready-for-agent)

## Findings (agent)

- 2026-11-05 · Sprint 7 initialized for Round 2 review remediation.
