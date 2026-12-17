"""Audit the official withmartian/routerbench dataset."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import hashlib

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DOCS_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    files_meta = []  # Offline audit. No remote repository listing.
    target_file = "routerbench_0shot.pkl"
    local_path = DATA_DIR / target_file
    if hashlib.sha256(local_path.read_bytes()).hexdigest() != "ba4f77f19517610a707c374e99322d7750c30fc4ae7ff5527888595a1e65d36d":
        raise ValueError("Unexpected dataset SHA256. Use tools/prepare.py.")
    df = pd.read_pickle(local_path)
    print(f"\nShape: {df.shape}")
    print(f"Columns ({len(df.columns)}): {list(df.columns)}")

    cost_cols = [c for c in df.columns if c.endswith("|total_cost")]
    resp_cols = [c for c in df.columns if c.endswith("|model_response")]
    models = [c.replace("|total_cost", "") for c in cost_cols]
    score_cols = [m for m in models if m in df.columns]
    meta_cols = [c for c in df.columns if c not in cost_cols and c not in resp_cols and c not in score_cols]

    print(f"\nMeta columns: {meta_cols}")
    print(f"Detected models ({len(models)}): {models}")
    print(f"Matched score cols ({len(score_cols)}): {score_cols}")

    # Missingness per column
    missing_summary = {
        c: {"na_count": int(df[c].isna().sum()), "na_pct": round(float(df[c].isna().mean() * 100), 4)}
        for c in df.columns
    }

    # Eval name distribution
    eval_counts = df["eval_name"].value_counts(dropna=False).to_dict() if "eval_name" in df.columns else {}
    eval_counts = {str(k): int(v) for k, v in eval_counts.items()}

    # Derive coarse task family from eval_name
    def coarse_family(name: str) -> str:
        n = str(name).lower()
        if "mmlu" in n:
            return "mmlu"
        if "gsm8k" in n:
            return "gsm8k"
        if "mbpp" in n:
            return "mbpp"
        if "hellaswag" in n:
            return "hellaswag"
        if "winogrande" in n:
            return "winogrande"
        if "mtbench" in n:
            return "mtbench"
        if "rag" in n:
            return "rag"
        if "arc" in n:
            return "arc"
        if "grade-school" in n:
            return "gsm8k"
        if "chinese" in n:
            return "chinese"
        return n.split("-")[0]

    df["_family"] = df["eval_name"].map(coarse_family)
    family_counts = {str(k): int(v) for k, v in df["_family"].value_counts().items()}

    # Per-model overall quality & cost
    model_stats = {}
    for m in score_cols:
        s = pd.to_numeric(df[m], errors="coerce")
        c = pd.to_numeric(df[f"{m}|total_cost"], errors="coerce")
        model_stats[m] = {
            "score_non_null": int(s.notna().sum()),
            "score_na": int(s.isna().sum()),
            "score_mean": round(float(s.mean()), 5),
            "score_std": round(float(s.std()), 5),
            "score_min": round(float(s.min()), 5),
            "score_max": round(float(s.max()), 5),
            "cost_non_null": int(c.notna().sum()),
            "cost_na": int(c.isna().sum()),
            "cost_mean_usd": round(float(c.mean()), 7),
            "cost_median_usd": round(float(c.median()), 7),
            "cost_min_usd": round(float(c.min()), 7),
            "cost_max_usd": round(float(c.max()), 7),
            "cost_zero_count": int((c == 0).sum()),
            "cost_negative_count": int((c < 0).sum()),
            "total_cost_sum_usd": round(float(c.sum()), 4),
        }

    # Per-family score type & per-model mean score/cost
    family_stats = {}
    for fam, grp in df.groupby("_family"):
        all_scores = pd.concat([pd.to_numeric(grp[m], errors="coerce") for m in score_cols]).dropna()
        uniq_vals = sorted(all_scores.unique().tolist())
        is_binary = set(uniq_vals).issubset({0.0, 1.0})
        fam_models = {}
        for m in score_cols:
            sm = pd.to_numeric(grp[m], errors="coerce")
            cm = pd.to_numeric(grp[f"{m}|total_cost"], errors="coerce")
            fam_models[m] = {
                "mean_score": round(float(sm.mean()), 4) if sm.notna().any() else None,
                "mean_cost": round(float(cm.mean()), 7) if cm.notna().any() else None,
                "na_count": int(sm.isna().sum()),
            }
        # Best model in family
        ranked = sorted(
            [(m, v["mean_score"]) for m, v in fam_models.items() if v["mean_score"] is not None],
            key=lambda x: x[1],
            reverse=True,
        )
        family_stats[str(fam)] = {
            "n_samples": int(len(grp)),
            "n_eval_names": int(grp["eval_name"].nunique()),
            "sample_eval_names": grp["eval_name"].value_counts().head(5).to_dict(),
            "score_min": round(float(all_scores.min()), 4),
            "score_max": round(float(all_scores.max()), 4),
            "is_binary_01": bool(is_binary),
            "n_unique_score_values": int(len(uniq_vals)),
            "sample_unique_scores": [round(float(x), 4) for x in uniq_vals[:10]],
            "top3_models": ranked[:3],
            "bottom3_models": ranked[-3:],
            "per_model": fam_models,
        }

    # Check prompt type & length
    sample_prompts = []
    if "prompt" in df.columns:
        prompt_types = df["prompt"].map(lambda x: type(x).__name__).value_counts().to_dict()
        prompt_lens = df["prompt"].map(lambda x: len(str(x)))
        prompt_info = {
            "types": {str(k): int(v) for k, v in prompt_types.items()},
            "char_len_min": int(prompt_lens.min()),
            "char_len_median": int(prompt_lens.median()),
            "char_len_p95": int(prompt_lens.quantile(0.95)),
            "char_len_max": int(prompt_lens.max()),
            "empty_or_null": int(df["prompt"].isna().sum() + (prompt_lens == 0).sum()),
            "duplicate_prompts": int(df["prompt"].astype(str).duplicated().sum()),
        }
        for i in range(min(3, len(df))):
            sample_prompts.append({
                "sample_id": str(df["sample_id"].iloc[i]) if "sample_id" in df.columns else str(i),
                "eval_name": str(df["eval_name"].iloc[i]),
                "prompt_preview": str(df["prompt"].iloc[i])[:220],
            })
    else:
        prompt_info = {}

    # Check oracle column
    oracle_info = {}
    if "oracle_model_to_route_to" in df.columns:
        oracle_info = {
            "value_counts": {str(k): int(v) for k, v in df["oracle_model_to_route_to"].value_counts(dropna=False).items()}
        }

    # Check complete-case rows across all models
    score_df = df[score_cols].apply(pd.to_numeric, errors="coerce")
    cost_df = df[cost_cols].apply(pd.to_numeric, errors="coerce")
    complete_score_rows = int(score_df.notna().all(axis=1).sum())
    complete_cost_rows = int(cost_df.notna().all(axis=1).sum())
    complete_both_rows = int((score_df.notna().all(axis=1) & cost_df.notna().all(axis=1)).sum())

    audit = {
        "repo_files": files_meta,
        "audited_file": target_file,
        "file_size_mb": round(local_path.stat().st_size / (1024 * 1024), 2),
        "n_rows": int(len(df)),
        "n_cols": int(len(df.columns)),
        "columns": list(df.columns),
        "meta_columns": meta_cols,
        "models": score_cols,
        "complete_score_rows": complete_score_rows,
        "complete_cost_rows": complete_cost_rows,
        "complete_both_rows": complete_both_rows,
        "missing_summary": missing_summary,
        "n_unique_eval_names": int(len(eval_counts)),
        "eval_counts_top20": dict(list(eval_counts.items())[:20]),
        "family_counts": family_counts,
        "model_stats": model_stats,
        "family_stats": family_stats,
        "prompt_info": prompt_info,
        "sample_prompts": sample_prompts,
        "oracle_info": oracle_info,
    }

    out_path = DOCS_DIR / "routerbench_audit.json"
    out_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved full audit JSON to: {out_path}")

    print("\n=== QUICK SUMMARY ===")
    print(f"Rows: {audit['n_rows']}, Models: {len(score_cols)}, Complete rows (scores & costs): {complete_both_rows}")
    print(f"Families ({len(family_counts)}): {family_counts}")
    print("\nModel mean scores & mean costs (USD):")
    for m, st in sorted(model_stats.items(), key=lambda x: x[1]["score_mean"], reverse=True):
        print(f"  {m:32s} | score={st['score_mean']:.4f} (na={st['score_na']}) | cost=${st['cost_mean_usd']:.6f} (na={st['cost_na']})")


if __name__ == "__main__":
    main()
