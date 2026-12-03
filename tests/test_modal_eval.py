"""Tests for Modal cloud evaluation runner (TDD Red-Green-Refactor)."""

import json
from pathlib import Path
import pytest


def test_build_eval_tasks_preserves_all_claims_and_conditions(tmp_path):
    from src.run.modal_eval import build_eval_tasks

    sample_item = {
        "item_id": "item_001",
        "passage_ne": "Nepali passage",
        "c2_raw_mt": "Raw MT passage",
        "c3_post_edited_mt": "PE MT passage",
        "claims": [
            {"claim_id": "item_001_c1", "claim_text": "Claim 1", "is_critical": True},
            {"claim_id": "item_001_c2", "claim_text": "Claim 2", "is_critical": False},
        ],
    }
    gold_path = tmp_path / "gold.jsonl"
    gold_path.write_text(json.dumps(sample_item) + "\n", encoding="utf-8")

    tasks = build_eval_tasks(gold_path)
    assert len(tasks) == 6  # 2 claims * 3 conditions
    assert {t["condition"] for t in tasks} == {"C1", "C2", "C3"}
    assert all(t["passage"] for t in tasks)


def test_parse_qwen_json_verdict_handles_fences_and_counts_malformed():
    from src.run.modal_eval import parse_judge_response

    clean = parse_judge_response('{"verdict": "Supported", "confidence": 0.95, "rationale": "ok"}')
    assert clean["predicted_label"] == "Supported"
    assert clean["score"] == 1.0
    assert clean["malformed_json"] is False

    fenced = parse_judge_response('```json\n{"verdict": "Contradicted", "confidence": 0.88, "rationale": "no"}\n```')
    assert fenced["predicted_label"] == "Contradicted"
    assert fenced["score"] == 0.0
    assert fenced["malformed_json"] is False

    bad = parse_judge_response("I cannot determine this.")
    assert bad["predicted_label"] == "Not-in-context"
    assert bad["score"] == 0.0
    assert bad["malformed_json"] is True


def test_write_modal_results_to_cache_and_predictions(tmp_path):
    from src.run.modal_eval import persist_modal_results
    from src.run.scorers import _get_cache_path

    gold_item = {
        "item_id": "item_001",
        "domain": "wikipedia",
        "sub_genre": "culture",
        "perturbation_type": None,
        "source_provenance": "natural",
        "passage_ne": "Nepali",
        "c2_raw_mt": "Raw",
        "c3_post_edited_mt": "PE",
        "claims": [
            {"claim_id": "item_001_c1", "claim_text": "Claim 1", "is_critical": True},
        ],
    }
    gold_path = tmp_path / "gold.jsonl"
    gold_path.write_text(json.dumps(gold_item) + "\n", encoding="utf-8")

    results = [
        {
            "item_id": "item_001",
            "claim_id": "item_001_c1",
            "condition": "C1",
            "arm_name": "arm6_qwen32b",
            "model_id": "Qwen/Qwen2.5-32B-Instruct",
            "passage": "Nepali",
            "claim_text": "Claim 1",
            "score": 1.0,
            "predicted_label": "Supported",
            "confidence": 0.99,
            "rationale": "ok",
            "latency_s": 0.12,
            "estimated_cost_usd": 0.0002,
            "malformed_json": False,
        }
    ]

    cache_dir = tmp_path / "cache"
    out_path = tmp_path / "preds.jsonl"
    summary = persist_modal_results(
        gold_path=gold_path,
        results=results,
        cache_dir=cache_dir,
        output_path=out_path,
    )

    assert summary["total_results"] == 1
    assert summary["malformed_json_count"] == 0
    cache_file = _get_cache_path(
        "arm6_qwen32b", "Nepali", "Claim 1", cache_dir, model_id="Qwen/Qwen2.5-32B-Instruct"
    )
    assert cache_file.exists()
    saved_lines = [json.loads(line) for line in out_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(saved_lines) == 1
    assert saved_lines[0]["predictions"]["arm6_qwen32b"]["C1"]["derived_faithfulness"] == 1
