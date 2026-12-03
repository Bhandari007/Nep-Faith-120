"""Tests for one-command reproducible experiment report generator (TDD Red-Green-Refactor)."""

import json
from pathlib import Path
import pytest


def test_cluster_sandwich_and_bootstrap_with_60_clusters(tmp_path):
    from src.run.generate_paper_reports import (
        cluster_robust_accuracy_ci,
        paired_cluster_bootstrap_rho,
        paired_cluster_permutation_pvalue,
    )

    # 4 clusters, 2 items each -> 8 items
    clusters = ["p1", "p1", "p2", "p2", "p3", "p3", "p4", "p4"]
    y_true = [1, 0, 1, 0, 1, 0, 1, 0]
    y_c1 = [1, 0, 1, 0, 1, 0, 1, 0]    # 100%
    y_c2 = [0, 0, 0, 0, 0, 0, 0, 0]    # 50%
    y_c3 = [1, 0, 1, 0, 0, 0, 1, 0]    # 87.5%

    acc1, lo1, hi1 = cluster_robust_accuracy_ci(y_true, y_c1, clusters)
    assert acc1 == pytest.approx(1.0)
    assert lo1 == pytest.approx(1.0)
    assert hi1 == pytest.approx(1.0)

    acc2, lo2, hi2 = cluster_robust_accuracy_ci(y_true, y_c2, clusters)
    assert acc2 == pytest.approx(0.5)
    assert 0.0 <= lo2 <= 0.5 <= hi2 <= 1.0

    rho, rho_lo, rho_hi = paired_cluster_bootstrap_rho(y_true, y_c1, y_c2, y_c3, clusters, n_boot=200, seed=42)
    assert rho == pytest.approx(0.75)
    assert rho_lo is not None and rho_hi is not None

    pval = paired_cluster_permutation_pvalue(y_true, y_c1, y_c2, clusters, n_perm=500, seed=42)
    assert 0.0 <= pval <= 1.0


def test_claim_auroc_computation():
    from src.run.generate_paper_reports import compute_binary_auroc

    y = [1, 1, 0, 0]
    scores_perfect = [0.9, 0.8, 0.2, 0.1]
    assert compute_binary_auroc(y, scores_perfect) == pytest.approx(1.0)

    scores_inv = [0.1, 0.2, 0.8, 0.9]
    assert compute_binary_auroc(y, scores_inv) == pytest.approx(0.0)


def test_generate_paper_reports_end_to_end_and_deterministic(tmp_path):
    from src.run.generate_paper_reports import generate_reports

    table1_out = tmp_path / "table1_decomposition.tex"
    table2_out = tmp_path / "table2_sensitivity.tex"
    json_out = tmp_path / "experiment_report.json"

    report = generate_reports(
        gold_path=Path("data/raw/labels/gold_labels_120.jsonl"),
        candidates_path=Path("data/interim/predictions/predictions_candidates_120.jsonl"),
        modal_path=None,
        table1_path=table1_out,
        table2_path=table2_out,
        report_json_path=json_out,
    )

    assert report["n_items"] == 120
    assert report["n_clusters"] == 60
    assert report["n_claims"] == 340
    assert "arm5_gemini" in report["arm_summaries"]
    assert "git_commit_hash" in report
    assert "config_hash" in report
    assert "offline_ensemble" in report

    t1 = table1_out.read_text(encoding="utf-8")
    t2 = table2_out.read_text(encoding="utf-8")
    assert "sentence-transformers/LaBSE" in t1
    assert "Majority Class Baseline" in t1
    # Table 2 must report C1, C2, and C3 across perturbation categories
    assert "C1" in t2 and "C2" in t2 and "C3" in t2

    # Determinism check: second run must produce byte-identical outputs
    t1_first = t1
    t2_first = t2
    json_first = json_out.read_text(encoding="utf-8")

    generate_reports(
        gold_path=Path("data/raw/labels/gold_labels_120.jsonl"),
        candidates_path=Path("data/interim/predictions/predictions_candidates_120.jsonl"),
        modal_path=None,
        table1_path=table1_out,
        table2_path=table2_out,
        report_json_path=json_out,
    )
    assert table1_out.read_text(encoding="utf-8") == t1_first
    assert table2_out.read_text(encoding="utf-8") == t2_first
    assert json_out.read_text(encoding="utf-8") == json_first
