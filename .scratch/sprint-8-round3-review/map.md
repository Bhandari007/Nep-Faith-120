# Wayfinder Map: Sprint 8 — Peer Review Round 3 Final Polish & Remediation

## Destination

Address 100% of the findings from Round 3 Peer Review:
1. **Model Specification Grounding**: Anchor `gemini-3.6-flash` with exact API release details (`models/gemini-3.6-flash`, version `3.6-flash-07-2026`) accessed via Google Generative Language API. Fix LaTeX monospace `\texttt{...}` formatting in abstract.
2. **C3 Residual Gap & 51.4% Faithful Recall Analysis**: Add concrete qualitative and structural analysis explaining the drop from $90.3\% \to 51.4\%$ (strict conjunction compounding, non-conversion of Bikram Sambat dates outside post-editor scope, subtle lexical paraphrase triggering false "Not-in-context" verdicts).
3. **PPI++ Sample Efficiency Grounding**: Add explicit confidence interval width comparisons (Gold-only vs. PPI++) across benchmark and synthetic scaling, demonstrating the concrete $\pm$ reduction corresponding to $1.15\times$ and $1.73\times$ sample savings.
4. **Table I mDeBERTa Bootstrap CI Clarification**: Add explanatory note in Table I caption/text clarifying that $\rho_{\text{MT}}$ upper bound of $106.1\%$ reflects finite-sample cluster resampling variance where $C3$ occasionally surpasses $C1$, while the point estimate ($75.7\%$) confirms no systematic overshoot.
5. **Expanded Limitations**: Add discussions on single annotator-language pair invariance, synthetic perturbation vs. naturalistic RAG generation hallucination signatures, and sports quota domain robustness.
6. **Minor Issues Cleanup**: Clarify LaBSE's uniform lack of directional sensitivity; clarify that calendar normalization was intentionally excluded from minimal-pair translation post-editing scope.
7. **Multi-Format Compilation & Validation Suite**: Update `manuscript.tex`, `manuscript_standalone.tex`, `manuscript.html`, and `nepfaith120_ieee_manuscript.zip`. Ensure all tests pass.

Exit criteria:
1. All 6 review categories addressed and documented in issues.
2. All regression and invariant tests pass.
3. Zero diff against frozen layers (`src/analyze/`, `src/report/`).
4. Zero writes to `data/raw/labels/`.

## Active Frontier Tickets

- [ ] [01 · Model Identification & Formatting Polish](issues/01-model-identification-and-formatting.md) (Status: ready-for-agent)
- [ ] [02 · C3 Residual Gap & 51.4% Faithful Recall Analysis](issues/02-c3-residual-gap-and-recall-analysis.md) (Status: ready-for-agent)
- [ ] [03 · PPI++ Efficiency Grounding & CI Comparison](issues/03-ppi-efficiency-grounding.md) (Status: ready-for-agent)
- [ ] [04 · Table I Bootstrap Upper Bound & LaBSE Interpretability](issues/04-table1-bootstrap-and-labse-notes.md) (Status: ready-for-agent)
- [ ] [05 · Comprehensive Limitations Expansion](issues/05-comprehensive-limitations-expansion.md) (Status: ready-for-agent)
- [ ] [06 · Draft 4 Multi-Format Compilation & Verification](issues/06-draft4-compilation-and-verification.md) (Status: ready-for-agent)

## Findings (agent)

- 2026-11-05 · Sprint 8 initialized to systematically execute Round 3 review remediation.
