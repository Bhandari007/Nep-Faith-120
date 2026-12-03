"""Modal Cloud Evaluation Runner for NepFaith-120.

Executes GPU-accelerated evaluator arms on Modal cloud:
- Arm 1 (HHEM-2.1-Open): vectara/hallucination_evaluation_model
- Arm 4 (English NLI): cross-encoder/nli-deberta-v3-large
- Arm 6 (OSS Multilingual LLM Judge): Qwen/Qwen2.5-32B-Instruct via vLLM (temperature=0.0, seed=42)

All outputs are written deterministically to cache/scorers/ and a derived predictions JSONL
under data/interim/predictions/ (never touching data/raw/labels/).
"""

import argparse
import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.prepare.schema import ClaimLabel
from src.run.scorers import _get_cache_path

CONDITION_FIELDS = {
    "C1": "passage_ne",
    "C2": "c2_raw_mt",
    "C3": "c3_post_edited_mt",
}

HHEM_MODEL_ID = "vectara/hallucination_evaluation_model"
HHEM_REVISION = "8e4a2e6e96c708cc76c2344f7e4757df2515292c"
DEBERTA_NLI_MODEL_ID = "cross-encoder/nli-deberta-v3-large"
QWEN_JUDGE_MODEL_ID = "Qwen/Qwen2.5-32B-Instruct"


def build_eval_tasks(gold_path: Path) -> List[Dict[str, Any]]:
    """Build flat, deterministic list of (item, claim, condition) evaluation tasks."""
    tasks: List[Dict[str, Any]] = []
    with open(gold_path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            item = json.loads(line)
            item_id = item["item_id"]
            for cond, field in CONDITION_FIELDS.items():
                passage = item.get(field)
                if not passage:
                    raise ValueError(f"Missing {field} for {item_id} ({cond})")
                for claim in item["claims"]:
                    tasks.append(
                        {
                            "item_id": item_id,
                            "claim_id": claim["claim_id"],
                            "is_critical": bool(claim.get("is_critical", True)),
                            "condition": cond,
                            "passage": passage,
                            "claim_text": claim["claim_text"],
                        }
                    )
    return tasks


def build_judge_prompt(passage: str, claim: str) -> str:
    """Deterministic verification prompt matching the NepFaith-120 3-way rubric."""
    return (
        "You are an expert fact-checking and faithfulness evaluation judge. "
        "Given a Reference Passage and an Atomic Claim, determine whether the claim is "
        "'Supported', 'Contradicted', or 'Not-in-context' strictly based on the passage.\n\n"
        f'Reference Passage:\n"""{passage}"""\n\n'
        f'Atomic Claim:\n"""{claim}"""\n\n'
        "Respond strictly with valid JSON containing keys: "
        "'verdict' ('Supported' | 'Contradicted' | 'Not-in-context'), "
        "'confidence' (float 0.0 to 1.0), and 'rationale' (concise string)."
    )


def parse_judge_response(raw_text: str) -> Dict[str, Any]:
    """Parse LLM JSON output, flagging malformed responses explicitly without silent drops."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(.*?)\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            raise ValueError("JSON root is not an object")
        verdict_raw = str(parsed.get("verdict") or parsed.get("label") or "").strip()
        label = ClaimLabel(verdict_raw)
        confidence = float(parsed.get("confidence", 1.0))
        rationale = str(parsed.get("rationale") or parsed.get("explanation") or "")
        return {
            "score": 1.0 if label == ClaimLabel.SUPPORTED else 0.0,
            "predicted_label": label.value,
            "confidence": confidence,
            "rationale": rationale,
            "malformed_json": False,
        }
    except Exception:
        return {
            "score": 0.0,
            "predicted_label": ClaimLabel.NOT_IN_CONTEXT.value,
            "confidence": 0.0,
            "rationale": raw_text,
            "malformed_json": True,
        }


def persist_modal_results(
    gold_path: Path,
    results: List[Dict[str, Any]],
    cache_dir: Path = Path("cache/scorers"),
    output_path: Path = Path("data/interim/predictions/predictions_modal_120.jsonl"),
) -> Dict[str, Any]:
    """Persist results to deterministic scorer cache and derived item-level predictions JSONL."""
    if "data/raw/labels" in str(output_path):
        raise PermissionError("Absolute Prohibition 2: Never write to data/raw/labels/.")

    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Index existing predictions if output_path already exists so runs merge cleanly
    existing_by_id: Dict[str, Dict[str, Any]] = {}
    if output_path.exists():
        with open(output_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    existing_by_id[rec["item_id"]] = rec

    # Index results by (arm_name, item_id, condition, claim_id)
    grouped: Dict[str, Dict[str, Dict[str, Dict[str, Dict[str, Any]]]]] = {}
    malformed_count = 0
    for res in results:
        arm = res["arm_name"]
        model_id = res.get("model_id")
        if res.get("malformed_json"):
            malformed_count += 1

        cache_file = _get_cache_path(arm, res["passage"], res["claim_text"], cache_dir, model_id=model_id)
        cache_payload = {k: v for k, v in res.items() if k not in ("passage", "claim_text")}
        with open(cache_file, "w", encoding="utf-8") as cf:
            json.dump(cache_payload, cf, ensure_ascii=False, indent=2)

        grouped.setdefault(res["item_id"], {}).setdefault(arm, {}).setdefault(res["condition"], {})[
            res["claim_id"]
        ] = res

    gold_items = []
    with open(gold_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                gold_items.append(json.loads(line))

    with open(output_path, "w", encoding="utf-8") as out_f:
        for item in gold_items:
            iid = item["item_id"]
            record = existing_by_id.get(
                iid,
                {
                    "item_id": iid,
                    "domain": item.get("domain"),
                    "sub_genre": item.get("sub_genre"),
                    "perturbation_type": item.get("perturbation_type"),
                    "source_provenance": item.get("source_provenance"),
                    "predictions": {},
                },
            )
            for arm, cond_map in grouped.get(iid, {}).items():
                record["predictions"].setdefault(arm, {})
                for cond, claim_map in cond_map.items():
                    claim_preds = []
                    all_supported = True
                    for c in item["claims"]:
                        cid = c["claim_id"]
                        r = claim_map[cid]
                        if r["predicted_label"] != ClaimLabel.SUPPORTED.value:
                            all_supported = False
                        claim_preds.append(
                            {
                                "claim_id": cid,
                                "claim_text": c["claim_text"],
                                "is_critical": bool(c.get("is_critical", True)),
                                "score": r["score"],
                                "predicted_label": r["predicted_label"],
                                "latency_s": r.get("latency_s"),
                                "estimated_cost_usd": r.get("estimated_cost_usd"),
                                "malformed_json": r.get("malformed_json", False),
                            }
                        )
                    record["predictions"][arm][cond] = {
                        "derived_faithfulness": 1 if all_supported else 0,
                        "claims": claim_preds,
                    }
            out_f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return {
        "total_results": len(results),
        "malformed_json_count": malformed_count,
        "output_path": str(output_path),
    }


# ---------------------------------------------------------------------------
# Modal App Definition (lazy-loaded so local tests don't require modal)
# ---------------------------------------------------------------------------
try:
    import os
    if Path("/etc/ssl/certs/ca-certificates.crt").exists():
        os.environ.setdefault("SSL_CERT_FILE", "/etc/ssl/certs/ca-certificates.crt")
        try:
            import certifi
            certifi.where = lambda: "/etc/ssl/certs/ca-certificates.crt"  # type: ignore[assignment]
        except ImportError:
            pass
    import modal

    app = modal.App("nepfaith-120-eval")

    encoder_image = (
        modal.Image.debian_slim(python_version="3.11")
        .pip_install("torch>=2.2.0", "transformers==4.40.2", "sentencepiece", "accelerate", "pydantic>=2.0.0")
    )
    vllm_image = (
        modal.Image.debian_slim(python_version="3.11")
        .pip_install("vllm>=0.6.0", "transformers>=4.44.0", "torch>=2.4.0", "pydantic>=2.0.0")
    )

    @app.function(image=encoder_image, gpu="L4", timeout=1800)
    def run_encoders_remote(tasks: List[Dict[str, Any]], arms: List[str]) -> List[Dict[str, Any]]:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        device = "cuda" if torch.cuda.is_available() else "cpu"
        # Modal L4 approx $0.80 / hr = $0.0002222 / s
        gpu_rate_per_s = 0.80 / 3600.0
        outputs: List[Dict[str, Any]] = []

        if "arm1_hhem" in arms:
            hhem = AutoModelForSequenceClassification.from_pretrained(
                HHEM_MODEL_ID, revision=HHEM_REVISION, trust_remote_code=True
            ).to(device).eval()
            t0 = time.perf_counter()
            pairs = [(t["passage"], t["claim_text"]) for t in tasks]
            scores = hhem.predict(pairs)
            elapsed = time.perf_counter() - t0
            per_item_s = elapsed / max(1, len(tasks))
            for task, raw_s in zip(tasks, scores):
                s = float(raw_s)
                label = ClaimLabel.SUPPORTED if s >= 0.5 else ClaimLabel.NOT_IN_CONTEXT
                outputs.append(
                    {
                        **task,
                        "arm_name": "arm1_hhem",
                        "model_id": HHEM_MODEL_ID,
                        "revision": HHEM_REVISION,
                        "score": round(s, 4),
                        "predicted_label": label.value,
                        "hallucination_score": round(1.0 - s, 4),
                        "latency_s": round(per_item_s, 6),
                        "estimated_cost_usd": round(per_item_s * gpu_rate_per_s, 8),
                    }
                )

        if "arm4_pipeline_nli" in arms:
            tok = AutoTokenizer.from_pretrained(DEBERTA_NLI_MODEL_ID)
            nli = AutoModelForSequenceClassification.from_pretrained(DEBERTA_NLI_MODEL_ID).to(device).eval()
            id2label = {int(k): v.lower() for k, v in nli.config.id2label.items()}
            t0 = time.perf_counter()
            batch_size = 32
            all_probs = []
            for i in range(0, len(tasks), batch_size):
                batch = tasks[i : i + batch_size]
                enc = tok(
                    [b["passage"] for b in batch],
                    [b["claim_text"] for b in batch],
                    padding=True,
                    truncation=True,
                    max_length=512,
                    return_tensors="pt",
                ).to(device)
                with torch.no_grad():
                    logits = nli(**enc).logits
                    probs = torch.softmax(logits, dim=-1).cpu().tolist()
                all_probs.extend(probs)
            elapsed = time.perf_counter() - t0
            per_item_s = elapsed / max(1, len(tasks))
            for task, probs in zip(tasks, all_probs):
                prob_dict = {id2label[idx]: float(p) for idx, p in enumerate(probs)}
                entail_p = prob_dict.get("entailment", 0.0)
                contra_p = prob_dict.get("contradiction", 0.0)
                neutral_p = prob_dict.get("neutral", 0.0)
                if entail_p >= 0.5:
                    label = ClaimLabel.SUPPORTED
                elif contra_p > neutral_p:
                    label = ClaimLabel.CONTRADICTED
                else:
                    label = ClaimLabel.NOT_IN_CONTEXT
                outputs.append(
                    {
                        **task,
                        "arm_name": "arm4_pipeline_nli",
                        "model_id": DEBERTA_NLI_MODEL_ID,
                        "score": round(entail_p, 4),
                        "predicted_label": label.value,
                        "entailment_prob": round(entail_p, 4),
                        "contradiction_prob": round(contra_p, 4),
                        "neutral_prob": round(neutral_p, 4),
                        "latency_s": round(per_item_s, 6),
                        "estimated_cost_usd": round(per_item_s * gpu_rate_per_s, 8),
                    }
                )

        return outputs

    @app.function(image=vllm_image, gpu="A100-80GB", timeout=3600)
    def run_qwen_judge_remote(tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        from vllm import LLM, SamplingParams

        # Modal A100-80GB approx $2.50 / hr = $0.0006944 / s
        gpu_rate_per_s = 2.50 / 3600.0
        llm = LLM(model=QWEN_JUDGE_MODEL_ID, dtype="bfloat16", max_model_len=4096)
        tok = llm.get_tokenizer()
        sampling = SamplingParams(temperature=0.0, top_p=1.0, max_tokens=512, seed=42)

        prompts = []
        raw_prompts = []
        for task in tasks:
            user_prompt = build_judge_prompt(task["passage"], task["claim_text"])
            raw_prompts.append(user_prompt)
            chat_prompt = tok.apply_chat_template(
                [
                    {"role": "system", "content": "You are a precise factual verification judge. Respond strictly in JSON."},
                    {"role": "user", "content": user_prompt},
                ],
                tokenize=False,
                add_generation_prompt=True,
            )
            prompts.append(chat_prompt)

        t0 = time.perf_counter()
        generations = llm.generate(prompts, sampling)
        elapsed = time.perf_counter() - t0
        per_item_s = elapsed / max(1, len(tasks))

        outputs: List[Dict[str, Any]] = []
        for task, raw_prompt, gen in zip(tasks, raw_prompts, generations):
            raw_text = gen.outputs[0].text
            parsed = parse_judge_response(raw_text)
            outputs.append(
                {
                    **task,
                    "arm_name": "arm6_qwen32b",
                    "model_id": QWEN_JUDGE_MODEL_ID,
                    "temperature": 0.0,
                    "top_p": 1.0,
                    "max_tokens": 512,
                    "seed": 42,
                    "prompt": raw_prompt,
                    **parsed,
                    "latency_s": round(per_item_s, 6),
                    "estimated_cost_usd": round(per_item_s * gpu_rate_per_s, 8),
                }
            )
        return outputs

except ImportError:
    app = None  # Allow unit tests to run without modal installed


def main() -> None:
    parser = argparse.ArgumentParser(description="Run NepFaith-120 evaluation arms on Modal Cloud.")
    parser.add_argument("--gold", type=Path, default=Path("data/raw/labels/gold_labels_120.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("data/interim/predictions/predictions_modal_120.jsonl"))
    parser.add_argument("--cache-dir", type=Path, default=Path("cache/scorers"))
    parser.add_argument(
        "--arms",
        nargs="+",
        default=["arm1_hhem", "arm4_pipeline_nli", "arm6_qwen32b"],
        choices=["arm1_hhem", "arm4_pipeline_nli", "arm6_qwen32b"],
    )
    args = parser.parse_args()

    if app is None:
        raise RuntimeError("modal is not installed. Run `.venv/bin/pip install modal` and `modal token new`.")

    tasks = build_eval_tasks(args.gold)
    all_results: List[Dict[str, Any]] = []
    encoder_arms = [a for a in args.arms if a in ("arm1_hhem", "arm4_pipeline_nli")]

    with modal.enable_output():
        with app.run():
            if encoder_arms:
                all_results.extend(run_encoders_remote.remote(tasks, encoder_arms))
            if "arm6_qwen32b" in args.arms:
                all_results.extend(run_qwen_judge_remote.remote(tasks))

    summary = persist_modal_results(args.gold, all_results, cache_dir=args.cache_dir, output_path=args.output)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
