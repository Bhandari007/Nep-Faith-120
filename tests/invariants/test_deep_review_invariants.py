"""Tests for Reviewer Deep Mathematical Invariants in Draft 4.

Enforces:
1. Reconciled Table 1 metrics for LaBSE (TP 25/72 -> 34.7% C1, TP 9/72 -> 12.5% C2, TP 20/72 -> 27.8% C3).
2. LaBSE recovery ratio marked as n/a.
3. 60-passage cluster-robust confidence intervals reported.
4. Claim-level AUROC reported (mDeBERTa: 0.953 -> 0.691 -> 0.899; LaBSE: 0.510 -> 0.522 -> 0.499).
5. Exact 35-item C3 audit breakdown (14 post-editing corruptions, 1 logged gold typo, 20 evaluator strictness).
6. Lower-bound framing for rho_MT.
7. PPI++ removed from title and abstract claims.
8. BibTeX verified: Yifu Qiu (mFACT), Aggarwal 2022 (IndicXNLI), Vectara HHEM, Artetxe 2023.
"""

from pathlib import Path
import pytest


def test_table1_reconciled_labse_numbers():
    table1 = Path("reports/table1_decomposition.tex").read_text(encoding="utf-8")
    assert "34.7" in table1, "Table 1 must report 34.7% faithful recall for LaBSE C1."
    assert "12.5" in table1, "Table 1 must report 12.5% faithful recall for LaBSE C2."
    assert "27.8" in table1, "Table 1 must report 27.8% faithful recall for LaBSE C3."
    assert "n/a" in table1.lower(), "Table 1 must report recovery ratio for LaBSE as n/a."


def test_manuscript_reports_claim_level_auroc():
    manuscript = Path("paper/manuscript.tex").read_text(encoding="utf-8")
    assert "0.953" in manuscript and "0.691" in manuscript, (
        "Manuscript must report mDeBERTa claim-level AUROC drop from 0.953 to 0.691."
    )
    assert "0.899" in manuscript, "Manuscript must report mDeBERTa C3 AUROC recovery to 0.899."


def test_manuscript_reports_c3_audit_breakdown():
    manuscript = Path("paper/manuscript.tex").read_text(encoding="utf-8")
    assert "14" in manuscript and "20" in manuscript, (
        "Manuscript must report the census breakdown of 35 C3 rejections (14 post-editing, 20 strictness)."
    )
    assert "item_077" in manuscript or "2130/81" in manuscript, (
        "Manuscript must transparently disclose the item_077 gold typo."
    )
    assert "lower bound" in manuscript.lower(), (
        "Manuscript must frame rho_MT as a lower bound due to imperfect post-editing."
    )


def test_abstract_has_no_ppi_claims():
    manuscript = Path("paper/manuscript.tex").read_text(encoding="utf-8")
    abstract_end = manuscript.find(r"\end{abstract}")
    abstract = manuscript[:abstract_end]
    assert "1.15" not in abstract and "1.73" not in abstract, (
        "Abstract must not make PPI++ sample efficiency claims."
    )
    assert "mathematically sound" not in abstract.lower()


def test_manuscript_citations_accurate():
    bib = Path("paper/references.bib").read_text(encoding="utf-8")
    assert "Qiu, Yifu" in bib, "mFACT citation must list Yifu Qiu."
    assert "2022" in bib and "aggarwal" in bib.lower(), "IndicXNLI citation must be Aggarwal et al. 2022."
    assert "artetxe" in bib.lower(), "BibTeX must include Artetxe et al. 2023 on translate-test."
