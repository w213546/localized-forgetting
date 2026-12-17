"""Audit real BGE tokenizer lengths across all 36,478 clean RouterBench queries
and verify strict zero-leakage DEV (including all Pilot v1/v2 queries) vs TEST splits.
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "routerbench_0shot.pkl"
TOKENIZER_DIR = ROOT / "data" / "bge-small-en-v1.5"
OUT_JSON = ROOT / "docs" / "token_and_split_audit.json"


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


def clean_prompt_full(p: str) -> str:
    s = str(p).strip()
    if s.startswith("[") and s.endswith("]"):
        try:
            parsed = ast.literal_eval(s)
            if isinstance(parsed, list):
                return " ".join(str(x).strip() for x in parsed if str(x).strip())
        except Exception:
            pass
    return s


def norm_text_hash(s: str) -> str:
    norm = " ".join(s.lower().split())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]


def main() -> None:
    df = pd.read_pickle(DATA_PATH)
    n_raw = len(df)
    df = df[df["eval_name"] != "test-match"].copy()
    df["clean_text"] = [clean_prompt_full(p) for p in df["prompt"].tolist()]
    df["norm_hash"] = [norm_text_hash(t) for t in df["clean_text"].tolist()]
    n_before_dedup = len(df)
    df = df.drop_duplicates(subset=["norm_hash"], keep="first").reset_index(drop=True)
    n_clean = len(df)
    df["family"] = df["eval_name"].map(coarse_family)

    # Read pilot IDs from the shipped split, independent of untracked pilot vectors.
    frozen_split = json.loads((ROOT / "docs" / "split_manifest.json").read_text(encoding="utf-8"))
    pilot_ids = set(frozen_split["dev_sample_ids"])
    if len(pilot_ids) != 3000 or not pilot_ids.issubset(set(df["sample_id"].astype(str))):
        raise ValueError("Frozen DEV set is incomplete or absent from clean data")
    test_hashes = sorted(df.loc[~df["sample_id"].astype(str).isin(pilot_ids), "norm_hash"].tolist())
    if len(test_hashes) != 33478 or hashlib.sha256(",".join(test_hashes).encode()).hexdigest() != frozen_split["test_norm_hash_sha256"]:
        raise ValueError("TEST hashes disagree with the frozen manifest")

    tok = AutoTokenizer.from_pretrained(str(TOKENIZER_DIR))
    # Batch tokenize WITHOUT truncation to measure exact true token lengths
    texts = df["clean_text"].tolist()
    token_lens = np.zeros(len(texts), dtype=np.int32)
    tail_512tok_retains_end = 0
    for start in range(0, len(texts), 2000):
        enc = tok(texts[start : start + 2000], add_special_tokens=False, truncation=False)
        for i, ids in enumerate(enc["input_ids"]):
            token_lens[start + i] = len(ids)

    df["tok_len"] = token_lens
    df["is_pilot"] = df["sample_id"].astype(str).isin(pilot_ids)

    fam_stats = {}
    for fam, grp in df.groupby("family"):
        tl = grp["tok_len"].to_numpy()
        n_total = len(grp)
        n_pilot = int(grp["is_pilot"].sum())
        n_untouched = n_total - n_pilot
        # Check GSM8K / MC question structure on a sample
        sample_txt = grp["clean_text"].iloc[0]
        # Verify tail 510 tokens (leaving [CLS],[SEP]) on the longest query in this family
        longest_idx = grp["tok_len"].idxmax()
        longest_txt = df.loc[longest_idx, "clean_text"]
        longest_ids = tok(longest_txt, add_special_tokens=False, truncation=False)["input_ids"]
        tail_decoded = tok.decode(longest_ids[-510:]) if len(longest_ids) > 510 else longest_txt
        fam_stats[fam] = {
            "n_total": n_total,
            "n_pilot_locked_to_dev": n_pilot,
            "n_untouched_available": n_untouched,
            "tok_median": int(np.median(tl)),
            "tok_p90": int(np.quantile(tl, 0.90)),
            "tok_p99": int(np.quantile(tl, 0.99)),
            "tok_max": int(np.max(tl)),
            "pct_gt_128": round(float(np.mean(tl > 128) * 100), 2),
            "pct_gt_256": round(float(np.mean(tl > 256) * 100), 2),
            "pct_gt_510": round(float(np.mean(tl > 510) * 100), 2),
            "longest_tail510_preview": tail_decoded[:240],
        }

    # Verify specifically on GSM8K whether the final target "Question: ... Answer:" fits completely in last 510 tokens
    gsm = df[df["family"] == "gsm8k"]
    gsm_target_lens = []
    gsm_has_last_q = 0
    for t in gsm["clean_text"].tolist():
        pos = t.rfind("Question:")
        if pos != -1:
            gsm_has_last_q += 1
            q_tail = t[pos:]
            gsm_target_lens.append(len(tok(q_tail, add_special_tokens=False, truncation=False)["input_ids"]))
    gsm_target_stats = {
        "n_gsm8k": len(gsm),
        "n_with_Question_marker": gsm_has_last_q,
        "target_q_tok_median": int(np.median(gsm_target_lens)) if gsm_target_lens else 0,
        "target_q_tok_max": int(np.max(gsm_target_lens)) if gsm_target_lens else 0,
        "pct_target_q_fits_in_tail510": round(float(np.mean(np.array(gsm_target_lens) <= 510) * 100), 2) if gsm_target_lens else 0.0,
        "pct_target_q_fits_in_tail254": round(float(np.mean(np.array(gsm_target_lens) <= 254) * 100), 2) if gsm_target_lens else 0.0,
    }

    report = {
        "n_raw": n_raw,
        "n_after_drop_test_match": n_before_dedup,
        "n_clean_norm_dedup": n_clean,
        "n_pilot_ids_locked_to_dev": len(pilot_ids),
        "n_untouched_total": int((~df["is_pilot"]).sum()),
        "overall_tok_stats": {
            "median": int(np.median(token_lens)),
            "p90": int(np.quantile(token_lens, 0.90)),
            "p95": int(np.quantile(token_lens, 0.95)),
            "p99": int(np.quantile(token_lens, 0.99)),
            "max": int(np.max(token_lens)),
            "pct_gt_128": round(float(np.mean(token_lens > 128) * 100), 2),
            "pct_gt_256": round(float(np.mean(token_lens > 256) * 100), 2),
            "pct_gt_510": round(float(np.mean(token_lens > 510) * 100), 2),
        },
        "gsm8k_target_question_audit": gsm_target_stats,
        "per_family": fam_stats,
    }
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "per_family"}, indent=2, ensure_ascii=False))
    print("\nPer-family untouched counts & token stats:")
    for fam, st in sorted(fam_stats.items(), key=lambda x: -x[1]["n_total"]):
        print(
            f"  {fam:18s}: total={st['n_total']:5d}, pilot_dev={st['n_pilot_locked_to_dev']:3d}, "
            f"untouched={st['n_untouched_available']:5d} | tok med={st['tok_median']:3d}, "
            f"p90={st['tok_p90']:3d}, max={st['tok_max']:4d} | >128:{st['pct_gt_128']:5.1f}%, >256:{st['pct_gt_256']:5.1f}%, >510:{st['pct_gt_510']:5.1f}%"
        )


if __name__ == "__main__":
    main()
