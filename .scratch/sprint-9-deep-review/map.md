# Wayfinder Map: Sprint 9 — Rigorous Review Remediation & Fourth Draft Polish

## Destination

Address 100% of the findings from the deep mathematical and empirical peer review:
1. **Reconciled Table I & Dense Baseline**: Fix model naming (`sentence-transformers/LaBSE`), report reconciled confusion matrices (LaBSE $C1: 34.7\%$, $C2: 12.5\%$, $C3: 27.8\%$ faithful recall), mark $\rho_{\text{MT}}$ for LaBSE as n/a, and replace naive Wilson intervals with 60-cluster-robust sandwich CIs.
2. **Claim-Level Confusion Matrices & AUROC Analysis**: Report claim-level accuracy and Supported recall across $C1, C2, C3$. Report claim-level AUROC for mDeBERTa ($0.953 \to 0.691 \to 0.899$) and LaBSE ($0.510 \to 0.522 \to 0.499$), proving that $C2$ collapse is an inherent ranking failure rather than a threshold or compounding artifact.
3. **C3 Audit & Lower-Bound Interpretation**: Document the audit of all 35 faithful items rejected under $C3$ (14 post-editing corruptions/omissions, 1 logged gold claim typo on `item_077`, 20 evaluator rubric/acronym sensitivities). Conclude that $C3$ is an imperfect ceiling, meaning $\rho_{\text{MT}}$ is a *lower bound* on the true proportion of degradation caused by translation error.
4. **De-emphasize PPI++**: Remove PPI++ from title, abstract, and contributions; retain it strictly in Section V as an exploratory scaling tool.
5. **Exact Methodological Documentation**: Document decoding parameters (Gemini temperature 0.0, JSON mode, endpoint `models/gemini-3.6-flash`, version `3.6-flash-07-2026`), mDeBERTa classification rule ($\ge 0.5$ entailment prob), IndicTrans2-200M sentence-level translation, 60 passage clusters, and dual annotation with lead author adjudication.
6. **BibTeX Verification**: Fix IndicXNLI (Aggarwal, Gupta, Kunchukuttan EMNLP 2022), mFACT (Yifu Qiu et al. ACL 2023), BHRAM-IL (Aggarwal et al. EMNLP 2024), Vectara HHEM (2023), and Artetxe et al. (2023) translate-test baseline literature.
7. **Multi-Format Compilation & Validation Suite**: Rebuild `reports/table1_decomposition.tex`, `paper/manuscript.tex`, `paper/manuscript_standalone.tex`, `paper/manuscript.html`, and `paper/nepfaith120_ieee_manuscript.zip`. Ensure all tests pass.

Exit criteria:
1. All 7 steps executed and verified.
2. All regression and invariant tests pass.
3. Zero diff against frozen layers (`src/analyze/`, `src/report/`).
4. Zero writes to `data/raw/labels/`.

## Active Frontier Tickets

- [ ] [01 · Table I Reconciled Metrics & 60-Cluster Robust CIs](issues/01-table1-reconciled-cluster-cis.md) (Status: ready-for-agent)
- [ ] [02 · Claim-Level Matrices & Threshold-Free AUROC](issues/02-claim-level-auroc.md) (Status: ready-for-agent)
- [ ] [03 · C3 35-Item Root Cause Audit & Lower-Bound Reframe](issues/03-c3-audit-and-lower-bound.md) (Status: ready-for-agent)
- [ ] [04 · Title, Abstract & Framing De-emphasis of PPI++](issues/04-de-emphasize-ppi.md) (Status: ready-for-agent)
- [ ] [05 · Methodological Specifics, Translate-Test Context & Limitations](issues/05-methods-and-literature.md) (Status: ready-for-agent)
- [ ] [06 · BibTeX Verification & Citation Gap Closure](issues/06-bibtex-and-citations.md) (Status: ready-for-agent)
- [ ] [07 · Draft 4 Compilation & Validation Suite](issues/07-draft4-compilation.md) (Status: ready-for-agent)

## Findings (agent)

- 2026-11-05 · Sprint 9 initialized for rigorous remediation.
