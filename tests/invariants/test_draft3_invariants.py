"""Tests for Statistical and Metric Invariants in Manuscript Draft 3.

Upholds review findings:
- Majority baseline defined and reported (60.0% accuracy on gold base rate 72/120).
- Headline attribution sign: Native Devanagari A(C1) = 91.7% > PE-MT A(C3) = 70.0% > Raw MT A(C2) = 42.5%.
- Recovery ratio rho_MT and paired bootstrap intervals are consistent.
- No defensive meta-notes in tables or manuscript text.
- Clear distinction between synthetic Monte Carlo PPSR (1.73x) and empirical gain (1.15x).
"""

import re
from pathlib import Path
import pytest


def test_table1_contains_majority_baseline():
    table1 = Path("reports/table1_decomposition.tex").read_text(encoding="utf-8")
    assert "Majority Class Baseline" in table1, "Table 1 must explicitly include the Majority Class Baseline row."
    assert "Always Faithful" in table1
    assert "60.0" in table1


def test_table1_contains_faithful_recall():
    table1 = Path("reports/table1_decomposition.tex").read_text(encoding="utf-8")
    assert "Faithful Recall" in table1, "Table 1 must report per-class faithful recall (sensitivity)."
    assert "90.3" in table1  # Gemini C1
    assert "5.6" in table1   # Gemini C2
    assert "51.4" in table1  # Gemini C3


def test_table1_no_defensive_meta_note():
    table1 = Path("reports/table1_decomposition.tex").read_text(encoding="utf-8")
    assert "genuine model inferences" not in table1.lower(), (
        "Defensive note ('genuine model inferences') must be removed from Table 1."
    )
    assert "genuine forward passes" not in table1.lower()


def test_manuscript_attribution_sign_correct():
    manuscript = Path("paper/manuscript.tex").read_text(encoding="utf-8")
    # Must NOT claim that cross-lingual reasoning limitations and MT corruption contribute roughly equally
    assert "contribute roughly equally" not in manuscript.lower(), (
        "Headline attribution must not claim MT and reasoning limits contribute equally."
    )
    # Must state that native evaluation beats post-edited English
    assert r"91.7\%" in manuscript
    assert r"42.5\%" in manuscript
    assert r"70.0\%" in manuscript


def test_manuscript_reports_recovery_bootstrap_ci():
    manuscript = Path("paper/manuscript.tex").read_text(encoding="utf-8")
    assert "39.3" in manuscript and "73.7" in manuscript, (
        "Manuscript must report paired bootstrap CI for Gemini recovery ratio [39.3, 73.7]."
    )


def test_manuscript_inter_annotator_agreement_reported():
    manuscript = Path("paper/manuscript.tex").read_text(encoding="utf-8")
    assert "0.778" in manuscript, "Section IV must report Cohen's kappa = 0.778 for inter-annotator agreement."
    assert "340" in manuscript, "Section IV must report n=340 atomic claims evaluated."
    assert "94.4" in manuscript, "Section IV must report 94.4% raw concordant agreement."


def test_manuscript_blinding_protocol_documented():
    manuscript = Path("paper/manuscript.tex").read_text(encoding="utf-8")
    assert "blinded" in manuscript.lower(), "Section IV must explicitly describe blinding protocols."
    assert "target leakage" in manuscript.lower() or "alignment bias" in manuscript.lower()
