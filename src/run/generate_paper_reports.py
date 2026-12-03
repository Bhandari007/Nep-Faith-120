"""One-Command Reproducible Experiment Report & LaTeX Table Generator.

Reads immutable gold labels (data/raw/labels/gold_labels_120.jsonl) and cached/derived
predictions (predictions_candidates_120.jsonl + optional predictions_modal_120.jsonl)
to deterministically compute all item-level, claim-level, perturbation, latency/cost,
and ensemble metrics, writing:
- reports/table1_decomposition.tex
- reports/table2_sensitivity.tex
- outputs/experiment_report.json
"""

import argparse
import hashlib
import json
import math
import random
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PERTURBATION_ORDER = [
    ("entity_swap", "Entity Swap"),
    ("number_date_alteration", "Number / Date Shift"),
    ("negation_flip", "Negation Flip"),
    ("misattribution", "Misattribution"),
    ("register_shift", "Register Shift"),
    ("unsupported_addition", "Unsupported Addition"),
    ("invented_causality", "Invented Causality"),
]

ARM_DISPLAY_ORDER = [
    ("arm2_bgem3", r"Dense Semantic Embedding (\texttt{sentence-transformers/LaBSE})"),
    ("arm3_mdeberta", r"Cross-Lingual NLI (\texttt{mDeBERTa-v3})"),
    ("arm1_hhem", r"Specialized Hallucination (\texttt{HHEM-2.1-Open})"),
    ("arm4_pipeline_nli", r"English NLI (\texttt{DeBERTa-v3-large})"),
    ("arm5_gemini", r"Frontier LLM Judge (\texttt{Gemini-3.6-Flash})"),
    ("arm6_qwen32b", r"OSS LLM Judge (\texttt{Qwen2.5-32B-Instruct})"),
]


def _get_git_commit_hash() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def _get_config_hash(config_path: Path = Path("config/models.json")) -> str:
    if not config_path.exists():
        return "unknown"
    return hashlib.sha256(config_path.read_bytes()).hexdigest()[:16]


def _group_by_cluster(values: List[float], clusters: List[str]) -> Dict[str, List[float]]:
    grouped: Dict[str, List[float]] = {}
    for val, cid in zip(values, clusters):
        grouped.setdefault(cid, []).append(val)
    return grouped


def cluster_robust_accuracy_ci(
    y_true: List[int], y_pred: List[int], clusters: List[str], z: float = 1.96
) -> Tuple[float, float, float]:
    """Compute accuracy and 95% cluster-robust sandwich CI across passage clusters."""
    n = len(y_true)
    correct = [1.0 if yt == yp else 0.0 for yt, yp in zip(y_true, y_pred)]
    acc = sum(correct) / n

    grouped = _group_by_cluster(correct, clusters)
    g_count = len(grouped)
    if g_count <= 1:
        return acc, acc, acc

    # Cluster-robust sandwich variance for overall mean
    var = 0.0
    for vals in grouped.values():
        m_g = len(vals)
        resid_sum = sum(v - acc for v in vals)
        var += (resid_sum / n) ** 2
    var *= g_count / (g_count - 1)
    se = math.sqrt(var)
    return acc, max(0.0, acc - z * se), min(1.0, acc + z * se)


def paired_cluster_bootstrap_rho(
    y_true: List[int],
    y_c1: List[int],
    y_c2: List[int],
    y_c3: List[int],
    clusters: List[str],
    n_boot: int = 2000,
    seed: int = 42,
) -> Tuple[Optional[float], Optional[float], Optional[float]]:
    """Compute recovery ratio rho_MT and 95% paired cluster-bootstrap CI."""
    a1 = sum(1 for yt, yp in zip(y_true, y_c1) if yt == yp) / len(y_true)
    a2 = sum(1 for yt, yp in zip(y_true, y_c2) if yt == yp) / len(y_true)
    a3 = sum(1 for yt, yp in zip(y_true, y_c3) if yt == yp) / len(y_true)
    denom = a1 - a2
    if denom < 0.10:
        return None, None, None

    rho = (a3 - a2) / denom

    # Index items per cluster deterministically
    cluster_indices: Dict[str, List[int]] = {}
    for idx, cid in enumerate(clusters):
        cluster_indices.setdefault(cid, []).append(idx)
    cluster_keys = sorted(cluster_indices.keys())
    g_count = len(cluster_keys)

    rng = random.Random(seed)
    boot_vals: List[float] = []
    for _ in range(n_boot):
        sampled_keys = [cluster_keys[rng.randrange(g_count)] for _ in range(g_count)]
        s_indices = [idx for k in sampled_keys for idx in cluster_indices[k]]
        n_s = len(s_indices)
        b1 = sum(1 for i in s_indices if y_true[i] == y_c1[i]) / n_s
        b2 = sum(1 for i in s_indices if y_true[i] == y_c2[i]) / n_s
        b3 = sum(1 for i in s_indices if y_true[i] == y_c3[i]) / n_s
        b_den = b1 - b2
        if abs(b_den) > 1e-6:
            boot_vals.append((b3 - b2) / b_den)

    if len(boot_vals) < 10:
        return rho, None, None
    boot_vals.sort()
    lo = boot_vals[int(0.025 * len(boot_vals))]
    hi = boot_vals[min(len(boot_vals) - 1, int(0.975 * len(boot_vals)))]
    return rho, lo, hi


def paired_cluster_permutation_pvalue(
    y_true: List[int],
    y_cond_a: List[int],
    y_cond_b: List[int],
    clusters: List[str],
    n_perm: int = 10000,
    seed: int = 42,
) -> float:
    """Two-sided paired cluster-permutation p-value for A(cond_a) - A(cond_b)."""
    diffs = [(1.0 if yt == a else 0.0) - (1.0 if yt == b else 0.0) for yt, a, b in zip(y_true, y_cond_a, y_cond_b)]
    obs_diff = abs(sum(diffs) / len(diffs))

    cluster_sums: List[float] = []
    grouped = _group_by_cluster(diffs, clusters)
    for k in sorted(grouped.keys()):
        cluster_sums.append(sum(grouped[k]))

    n = len(y_true)
    rng = random.Random(seed)
    extreme = 0
    for _ in range(n_perm):
        perm_sum = sum(s if rng.random() < 0.5 else -s for s in cluster_sums)
        if abs(perm_sum / n) >= obs_diff - 1e-12:
            extreme += 1
    return (extreme + 1) / (n_perm + 1)


def compute_binary_auroc(y_true: List[int], scores: List[float]) -> Optional[float]:
    """Compute exact Mann-Whitney U AUROC with average-rank tie handling."""
    positives = [s for y, s in zip(y_true, scores) if y == 1]
    negatives = [s for y, s in zip(y_true, scores) if y == 0]
    if not positives or not negatives:
        return None

    paired = sorted((s, y) for s, y in zip(scores, y_true))
    n = len(paired)
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and paired[j + 1][0] == paired[i][0]:
            j += 1
        avg_rank = (i + 1 + j + 1) / 2.0
        for k in range(i, j + 1):
            ranks[k] = avg_rank
        i = j + 1

    pos_rank_sum = sum(r for r, (_, y) in zip(ranks, paired) if y == 1)
    n_pos = len(positives)
    n_neg = len(negatives)
    u = pos_rank_sum - (n_pos * (n_pos + 1)) / 2.0
    return u / (n_pos * n_neg)


def _confusion_and_metrics(y_true: List[int], y_pred: List[int]) -> Dict[str, Any]:
    tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 1)
    fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 1 and yp == 0)
    fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 1)
    tn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == 0 and yp == 0)
    n = len(y_true)
    acc = (tp + tn) / n
    tpr = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    tnr = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    bal_acc = 0.5 * (tpr + tnr)
    p_e = ((tp + fp) * (tp + fn) + (tn + fn) * (tn + fp)) / (n * n)
    kappa = (acc - p_e) / (1.0 - p_e) if abs(1.0 - p_e) > 1e-12 else 0.0
    return {
        "tp": tp,
        "fn": fn,
        "fp": fp,
        "tn": tn,
        "accuracy": round(acc, 4),
        "faithful_recall": round(tpr, 4),
        "unfaithful_specificity": round(tnr, 4),
        "balanced_accuracy": round(bal_acc, 4),
        "cohens_kappa": round(kappa, 4),
    }


def _is_real_arm_predictions(records: List[Dict[str, Any]], arm_name: str) -> bool:
    """Detect whether an arm has real varied predictions rather than legacy constant stubs."""
    if not records or arm_name not in records[0].get("predictions", {}):
        return False
    scores = set()
    for rec in records:
        arm_data = rec.get("predictions", {}).get(arm_name, {})
        for cond in ("C1", "C2", "C3"):
            for c in arm_data.get(cond, {}).get("claims", []):
                scores.add(c.get("score"))
    return len(scores) >= 2


def _load_merged_predictions(
    candidates_path: Path, modal_path: Optional[Path]
) -> Dict[str, Dict[str, Any]]:
    merged: Dict[str, Dict[str, Any]] = {}
    with open(candidates_path, "r", encoding="utf-8") as f:
        cand_records = [json.loads(line) for line in f if line.strip()]

    for rec in cand_records:
        merged[rec["item_id"]] = rec

    if modal_path and modal_path.exists():
        with open(modal_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                mrec = json.loads(line)
                iid = mrec["item_id"]
                merged.setdefault(iid, {"item_id": iid, "predictions": {}})
                for arm_name, arm_val in mrec.get("predictions", {}).items():
                    merged[iid]["predictions"][arm_name] = arm_val
    return merged


def _render_table1(arm_summaries: Dict[str, Any]) -> str:
    lines = [
        r"\begin{table*}[t]",
        r"\centering",
        r"\small",
        r"\begin{tabular}{lccccccc}",
        r"\toprule",
        r"\textbf{Evaluator Architecture} & \textbf{Acc $A(C1)$} & \textbf{Acc $A(C2)$} & \textbf{Acc $A(C3)$} & \textbf{Faithful Recall} & \textbf{Recovery} & \textbf{Bal. Acc} & \textbf{Cohen's $\kappa$} \\",
        r"& \scriptsize Native (Ne) & \scriptsize Raw MT & \scriptsize PE-MT & \scriptsize ($C1 \to C2 \to C3$) & \scriptsize $\rho_{\text{MT}}$ [95\% CI] & \scriptsize ($C1 \to C2 \to C3$) & \scriptsize ($C1 \to C2 \to C3$) \\",
        r"\midrule",
        r"Majority Class Baseline (Always Faithful) & 60.0 & 60.0 & 60.0 & 100 $\to$ 100 $\to$ 100 & --- & 50.0 $\to$ 50.0 $\to$ 50.0 & 0.00 $\to$ 0.00 $\to$ 0.00 \\",
    ]
    for arm_key, label in ARM_DISPLAY_ORDER:
        if arm_key not in arm_summaries:
            continue
        s = arm_summaries[arm_key]
        c1, c2, c3 = s["conditions"]["C1"], s["conditions"]["C2"], s["conditions"]["C3"]
        acc_strs = [
            f"{c['accuracy']*100:.1f} \\scriptsize[{c['ci_lower']*100:.1f}, {c['ci_upper']*100:.1f}]"
            for c in (c1, c2, c3)
        ]
        rec_str = f"{c1['faithful_recall']*100:.1f} $\\to$ {c2['faithful_recall']*100:.1f} $\\to$ {c3['faithful_recall']*100:.1f}"
        bal_str = f"{c1['balanced_accuracy']*100:.1f} $\\to$ {c2['balanced_accuracy']*100:.1f} $\\to$ {c3['balanced_accuracy']*100:.1f}"
        kap_str = f"{c1['cohens_kappa']:.2f} $\\to$ {c2['cohens_kappa']:.2f} $\\to$ {c3['cohens_kappa']:.2f}"
        if s["rho_mt"] is None:
            rho_str = "n/a"
        else:
            rho_str = f"\\textbf{{{s['rho_mt']*100:.1f}\\%}} \\scriptsize[{s['rho_ci_lower']*100:.1f}, {s['rho_ci_upper']*100:.1f}]"
        lines.append(f"{label} & {acc_strs[0]} & {acc_strs[1]} & {acc_strs[2]} & {rec_str} & {rho_str} & {bal_str} & {kap_str} \\\\")

    lines.extend([
        r"\bottomrule",
        r"\end{tabular}",
        r"\caption{Cross-Lingual Faithfulness Evaluation Accuracy, Per-Class Sensitivity, and Causal Decomposition ($n=120$ items across 60 passage clusters; 95\% cluster-robust sandwich CIs for accuracy; 95\% paired cluster-bootstrap CIs for $\rho_{\text{MT}}$).}",
        r"\label{tab:main_results}",
        r"\end{table*}",
    ])
    return "\n".join(lines) + "\n"


def _render_table2(perturbation_matrix: Dict[str, Any], active_arms: List[Tuple[str, str]]) -> str:
    cols = "lc" + "ccc" * len(active_arms)
    arm_headers = " & ".join(f"\\multicolumn{{3}}{{c}}{{\\textbf{{{short}}}}}" for _, short in active_arms)
    cond_headers = " & ".join(["$C1$ & $C2$ & $C3$"] * len(active_arms))
    lines = [
        r"\begin{table*}[t]",
        r"\centering",
        r"\small",
        f"\\begin{{tabular}}{{{cols}}}",
        r"\toprule",
        f"\\textbf{{Perturbation Type}} & \\textbf{{$N_{{\\text{{cat}}}}$}} & {arm_headers} \\\\",
        f"& & {cond_headers} \\\\",
        r"\midrule",
    ]
    for pkey, plabel in PERTURBATION_ORDER:
        row_data = perturbation_matrix[pkey]
        n_cat = row_data["n_cat"]
        cells = []
        for arm_key, _ in active_arms:
            for cond in ("C1", "C2", "C3"):
                rate = row_data["arms"][arm_key][cond]["rate"]
                cells.append(f"{rate*100:.1f}")
        lines.append(f"{plabel} & {n_cat} & {' & '.join(cells)} \\\\")
    lines.extend([
        r"\bottomrule",
        r"\end{tabular}",
        r"\caption{Unfaithfulness Detection Rates (\%) across all 7 Perturbation Types ($n=48$ unfaithful items) under Native ($C1$), Raw MT ($C2$), and Post-Edited MT ($C3$).}",
        r"\label{tab:perturbation_matrix}",
        r"\end{table*}",
    ])
    return "\n".join(lines) + "\n"


def generate_reports(
    gold_path: Path = Path("data/raw/labels/gold_labels_120.jsonl"),
    candidates_path: Path = Path("data/interim/predictions/predictions_candidates_120.jsonl"),
    modal_path: Optional[Path] = Path("data/interim/predictions/predictions_modal_120.jsonl"),
    table1_path: Path = Path("reports/table1_decomposition.tex"),
    table2_path: Path = Path("reports/table2_sensitivity.tex"),
    report_json_path: Path = Path("outputs/experiment_report.json"),
) -> Dict[str, Any]:
    """Compute all reconciled metrics and write Table 1, Table 2, and JSON report."""
    for p in (table1_path, table2_path, report_json_path):
        if "data/raw/labels" in str(p):
            raise PermissionError("Absolute Prohibition 2: Never write to data/raw/labels/.")
        p.parent.mkdir(parents=True, exist_ok=True)

    gold_items = [json.loads(l) for l in open(gold_path, "r", encoding="utf-8") if l.strip()]
    preds_by_id = _load_merged_predictions(candidates_path, modal_path)

    y_true = [1 if it["derived_item_label"] else 0 for it in gold_items]
    clusters = [it["passage_ne"] for it in gold_items]
    n_clusters = len(set(clusters))
    n_claims = sum(len(it["claims"]) for it in gold_items)

    all_pred_records = list(preds_by_id.values())
    arm_summaries: Dict[str, Any] = {}

    for arm_key, _ in ARM_DISPLAY_ORDER:
        if not _is_real_arm_predictions(all_pred_records, arm_key):
            continue

        cond_results: Dict[str, Any] = {}
        y_preds_by_cond: Dict[str, List[int]] = {}
        latencies: List[float] = []
        costs: List[float] = []
        malformed_count = 0

        for cond in ("C1", "C2", "C3"):
            y_pred_item = []
            claim_y_true = []
            claim_y_pred = []
            claim_scores = []

            for it in gold_items:
                iid = it["item_id"]
                c_block = preds_by_id[iid]["predictions"][arm_key][cond]
                y_pred_item.append(int(c_block["derived_faithfulness"]))
                pred_claims = {c["claim_id"]: c for c in c_block["claims"]}
                for gc in it["claims"]:
                    pc = pred_claims[gc["claim_id"]]
                    claim_y_true.append(1 if gc["gold_label"] == "Supported" else 0)
                    claim_y_pred.append(1 if pc["predicted_label"] == "Supported" else 0)
                    claim_scores.append(float(pc["score"]))
                    if pc.get("latency_s") is not None:
                        latencies.append(float(pc["latency_s"]))
                    if pc.get("estimated_cost_usd") is not None:
                        costs.append(float(pc["estimated_cost_usd"]))
                    if pc.get("malformed_json"):
                        malformed_count += 1

            y_preds_by_cond[cond] = y_pred_item
            acc, ci_lo, ci_hi = cluster_robust_accuracy_ci(y_true, y_pred_item, clusters)
            cm = _confusion_and_metrics(y_true, y_pred_item)
            c_acc = sum(1 for yt, yp in zip(claim_y_true, claim_y_pred) if yt == yp) / len(claim_y_true)
            c_pos = [i for i, yt in enumerate(claim_y_true) if yt == 1]
            c_rec = sum(1 for i in c_pos if claim_y_pred[i] == 1) / len(c_pos)
            auroc = compute_binary_auroc(claim_y_true, claim_scores)

            cond_results[cond] = {
                **cm,
                "ci_lower": round(ci_lo, 4),
                "ci_upper": round(ci_hi, 4),
                "claim_accuracy": round(c_acc, 4),
                "claim_supported_recall": round(c_rec, 4),
                "claim_auroc": round(auroc, 4) if auroc is not None else None,
            }

        rho, rho_lo, rho_hi = paired_cluster_bootstrap_rho(
            y_true, y_preds_by_cond["C1"], y_preds_by_cond["C2"], y_preds_by_cond["C3"], clusters
        )
        p_c1_c2 = paired_cluster_permutation_pvalue(y_true, y_preds_by_cond["C1"], y_preds_by_cond["C2"], clusters)
        p_c3_c2 = paired_cluster_permutation_pvalue(y_true, y_preds_by_cond["C3"], y_preds_by_cond["C2"], clusters)

        arm_summaries[arm_key] = {
            "conditions": cond_results,
            "rho_mt": round(rho, 4) if rho is not None else None,
            "rho_ci_lower": round(rho_lo, 4) if rho_lo is not None else None,
            "rho_ci_upper": round(rho_hi, 4) if rho_hi is not None else None,
            "p_value_c1_vs_c2": round(p_c1_c2, 6),
            "p_value_c3_vs_c2": round(p_c3_c2, 6),
            "mean_latency_s_per_claim": round(sum(latencies) / len(latencies), 6) if latencies else None,
            "mean_cost_usd_per_claim": round(sum(costs) / len(costs), 8) if costs else None,
            "malformed_json_count": malformed_count,
        }

    # Offline XL-NLI (arm3 C1) + TTS (best available C2/C3 encoder) ensemble check
    offline_ensemble: Dict[str, Any] = {}
    tts_arm = "arm4_pipeline_nli" if "arm4_pipeline_nli" in arm_summaries else "arm3_mdeberta"
    if "arm3_mdeberta" in arm_summaries:
        for cond in ("C2", "C3"):
            ens_preds = []
            for it in gold_items:
                iid = it["item_id"]
                c1_claims = {c["claim_id"]: c for c in preds_by_id[iid]["predictions"]["arm3_mdeberta"]["C1"]["claims"]}
                tts_claims = {c["claim_id"]: c for c in preds_by_id[iid]["predictions"][tts_arm][cond]["claims"]}
                all_sup = all(
                    0.5 * (float(c1_claims[gc["claim_id"]]["score"]) + float(tts_claims[gc["claim_id"]]["score"])) >= 0.5
                    for gc in it["claims"]
                )
                ens_preds.append(1 if all_sup else 0)
            acc, lo, hi = cluster_robust_accuracy_ci(y_true, ens_preds, clusters)
            offline_ensemble[f"mdeberta_C1_plus_{tts_arm}_{cond}"] = {
                "accuracy": round(acc, 4),
                "ci_lower": round(lo, 4),
                "ci_upper": round(hi, 4),
                **_confusion_and_metrics(y_true, ens_preds),
            }

    # 7-Type Perturbation Matrix across C1, C2, C3 (gold-unfaithful items only, n=48)
    perturbation_matrix: Dict[str, Any] = {}
    for pkey, _ in PERTURBATION_ORDER:
        p_items = [
            it for it in gold_items if it.get("perturbation_type") == pkey and not it["derived_item_label"]
        ]
        arm_map: Dict[str, Any] = {}
        for arm_key, _ in ARM_DISPLAY_ORDER:
            if arm_key not in arm_summaries:
                continue
            cond_map = {}
            for cond in ("C1", "C2", "C3"):
                detected = sum(
                    1
                    for it in p_items
                    if preds_by_id[it["item_id"]]["predictions"][arm_key][cond]["derived_faithfulness"] == 0
                )
                cond_map[cond] = {"detected": detected, "total": len(p_items), "rate": round(detected / len(p_items), 4)}
            arm_map[arm_key] = cond_map
        perturbation_matrix[pkey] = {"n_cat": len(p_items), "arms": arm_map}

    short_names = {
        "arm2_bgem3": "LaBSE",
        "arm3_mdeberta": "mDeBERTa",
        "arm1_hhem": "HHEM",
        "arm4_pipeline_nli": "DeBERTa-EN",
        "arm5_gemini": "Gemini",
        "arm6_qwen32b": "Qwen2.5-32B",
    }
    active_arms = [(k, short_names[k]) for k, _ in ARM_DISPLAY_ORDER if k in arm_summaries]

    table1_path.write_text(_render_table1(arm_summaries), encoding="utf-8")
    table2_path.write_text(_render_table2(perturbation_matrix, active_arms), encoding="utf-8")

    report = {
        "git_commit_hash": _get_git_commit_hash(),
        "config_hash": _get_config_hash(),
        "n_items": len(gold_items),
        "n_clusters": n_clusters,
        "n_claims": n_claims,
        "arm_summaries": arm_summaries,
        "offline_ensemble": offline_ensemble,
        "perturbation_matrix": perturbation_matrix,
    }
    report_json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate reproducible NepFaith-120 experiment tables and JSON report.")
    parser.add_argument("--gold", type=Path, default=Path("data/raw/labels/gold_labels_120.jsonl"))
    parser.add_argument("--candidates", type=Path, default=Path("data/interim/predictions/predictions_candidates_120.jsonl"))
    parser.add_argument("--modal", type=Path, default=Path("data/interim/predictions/predictions_modal_120.jsonl"))
    parser.add_argument("--table1", type=Path, default=Path("reports/table1_decomposition.tex"))
    parser.add_argument("--table2", type=Path, default=Path("reports/table2_sensitivity.tex"))
    parser.add_argument("--output", type=Path, default=Path("outputs/experiment_report.json"))
    args = parser.parse_args()

    report = generate_reports(
        gold_path=args.gold,
        candidates_path=args.candidates,
        modal_path=args.modal if args.modal.exists() else None,
        table1_path=args.table1,
        table2_path=args.table2,
        report_json_path=args.output,
    )
    print(f"Generated report for {len(report['arm_summaries'])} arms ({report['n_items']} items, {report['n_clusters']} clusters).")


if __name__ == "__main__":
    main()
