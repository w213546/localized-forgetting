"""Pure pandas/numpy empirical audit of cross-domain specialization and cascade overlap
on RouterBench (routerbench_0shot.pkl) to inform Phase 1 direction comparison.
Zero model training, zero test leakage, purely descriptive statistics of the benchmark.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "routerbench_0shot.pkl"
OUT_PATH = ROOT / "docs" / "domain_specialization_audit.json"

COST_REF = 0.0032928
LAMBDAS = [0.0, 0.10, 0.25, 0.50]


def coarse_family(name: str) -> str:
    n = str(name).lower()
    if "mmlu" in n:
        return "mmlu"
    if "gsm8k" in n or "grade-school" in n:
        return "gsm8k"
    if "hellaswag" in n:
        return "hellaswag"
    if "arc" in n:
        return "arc"
    if "winogrande" in n:
        return "winogrande"
    if "chinese" in n or "ceval" in n:
        return "chinese"
    if "mbpp" in n:
        return "mbpp"
    if "consensus" in n:
        return "consensus_summary"
    if "bias" in n:
        return "bias_detection"
    if "abstract" in n:
        return "abstract2title"
    if "mtbench" in n:
        return "mtbench"
    if "accounting" in n:
        return "accounting_audit"
    return "other"


def main() -> None:
    df = pd.read_pickle(DATA_PATH)
    df = df[df["eval_name"] != "test-match"].copy()
    df = df.drop_duplicates(subset=["prompt"], keep="first").reset_index(drop=True)
    df["family"] = df["eval_name"].map(coarse_family)

    cost_cols = [c for c in df.columns if c.endswith("|total_cost")]
    models = sorted([c.replace("|total_cost", "") for c in cost_cols])

    fams = ["mmlu", "hellaswag", "gsm8k", "arc", "winogrande", "chinese", "mbpp", "consensus_summary", "bias_detection", "abstract2title", "mtbench"]
    fam_scores = {}
    fam_costs = {}
    for f in fams:
        sub = df[df["family"] == f]
        fam_scores[f] = np.array([sub[m].mean() for m in models], dtype=float)
        fam_costs[f] = np.array([sub[f"{m}|total_cost"].mean() for m in models], dtype=float)

    # 1. Pairwise Spearman rank correlation of model quality across domains
    corr_mat = {}
    min_pair = (None, None, 1.0)
    for f1 in fams:
        corr_mat[f1] = {}
        for f2 in fams:
            rho, _ = spearmanr(fam_scores[f1], fam_scores[f2])
            corr_mat[f1][f2] = round(float(rho), 4)
            if f1 < f2 and rho < min_pair[2]:
                min_pair = (f1, f2, float(rho))

    # 2. Best model per family under different cost weights lambda
    best_by_lambda = {}
    for lam in LAMBDAS:
        best_by_lambda[str(lam)] = {}
        for f in fams:
            u = fam_scores[f] - lam * (fam_costs[f] / COST_REF)
            order = np.argsort(-u)
            best_by_lambda[str(lam)][f] = {
                "top1_model": models[order[0]],
                "top1_util": round(float(u[order[0]]), 4),
                "top1_score": round(float(fam_scores[f][order[0]]), 4),
                "top2_model": models[order[1]],
                "top2_util": round(float(u[order[1]]), 4),
                "margin": round(float(u[order[0]] - u[order[1]]), 4),
            }

    # 3. Single-best-model vs Oracle per-query vs Domain-Oracle gap on the 5 major domains
    major = df[df["family"].isin(["mmlu", "hellaswag", "gsm8k", "arc", "winogrande"])].copy()
    S = major[models].to_numpy(dtype=float)
    C = major[[f"{m}|total_cost" for m in models]].to_numpy(dtype=float)
    U = S - 0.25 * (C / COST_REF)
    static_best_m = int(np.argmax(U.mean(axis=0)))
    # Domain-oracle (best fixed model per family)
    dom_oracle_u = np.zeros(len(major), dtype=float)
    for f in ["mmlu", "hellaswag", "gsm8k", "arc", "winogrande"]:
        mask = (major["family"].to_numpy() == f)
        best_m = int(np.argmax(U[mask].mean(axis=0)))
        dom_oracle_u[mask] = U[mask, best_m]

    # Check how often cheap models beat gpt-4 on the same query
    gpt4_idx = models.index("gpt-4-1106-preview")
    yi_idx = models.index("zero-one-ai/Yi-34B-Chat")
    claude_inst_idx = models.index("claude-instant-v1")
    cheap_beats_gpt4_rate = float(np.mean(np.max(np.delete(S, gpt4_idx, axis=1), axis=1) > S[:, gpt4_idx]))
    yi_matches_or_beats_gpt4 = float(np.mean(S[:, yi_idx] >= S[:, gpt4_idx]))
    claude_inst_matches_or_beats_gpt4_gsm = float(
        np.mean(S[major["family"].to_numpy() == "gsm8k", claude_inst_idx] >= S[major["family"].to_numpy() == "gsm8k", gpt4_idx])
    )

    out = {
        "n_clean_total": int(len(df)),
        "n_major5": int(len(major)),
        "models": models,
        "min_domain_rank_corr_pair": {"dom1": min_pair[0], "dom2": min_pair[1], "spearman_rho": round(min_pair[2], 4)},
        "major5_utility_at_lambda_0.25": {
            "static_best_model": models[static_best_m],
            "static_best_mean_util": round(float(U[:, static_best_m].mean()), 4),
            "domain_oracle_mean_util": round(float(dom_oracle_u.mean()), 4),
            "query_oracle_mean_util": round(float(U.max(axis=1).mean()), 4),
            "cheap_strictly_beats_gpt4_rate": round(cheap_beats_gpt4_rate, 4),
            "yi34b_ge_gpt4_rate": round(yi_matches_or_beats_gpt4, 4),
            "claude_inst_ge_gpt4_on_gsm8k_rate": round(claude_inst_matches_or_beats_gpt4_gsm, 4),
        },
        "best_model_by_lambda": best_by_lambda,
        "domain_spearman_corr": corr_mat,
    }
    OUT_PATH.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "domain_spearman_corr"}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
