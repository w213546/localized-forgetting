"""Secondary Robustness Check 2: Second Embedding Backbone (all-MiniLM-L6-v2, tail-254 tokens).

Strictly follows docs/frozen_phase2_config.json -> secondary_checks_protocol.second_encoder_check:
- Reuses frozen phase2-frozen-v3-gate-ready hyperparameters verbatim (ZERO re-tuning on TEST).
- Streams: S0, S1_sev, S3_global (Group A, T=2,800) and LT_S0, LT_clean (Group B, T=5,000), 10 paired seeds [201..210].
- 8 methods: Stationary_kNN, ModelClock_kNN_drift, LocalClock_kNN_drift, GlobalTrig_GlobalDec_matched,
  LocalTrig_HardReset_kNN, RL_Decay_kNN, DiscountedLinUCB_Fixed, ParetoBanditStyle (400 records).
- Split CLI so model download can run standalone (--download-only), while GPU encoding (--encode-only)
  and 10-seed simulation (--run-only) run cleanly offline/sandboxed.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MODEL_REPO = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_DIR = ROOT / "data" / "all-MiniLM-L6-v2"
MINILM_NPZ = ROOT / "data" / "routerbench_0shot_minilm_l6_tok254.npz"

METHODS = (
    "Stationary_kNN",
    "ModelClock_kNN_drift",
    "LocalClock_kNN_drift",
    "GlobalTrig_GlobalDec_matched",
    "LocalTrig_HardReset_kNN",
    "RL_Decay_kNN",
    "DiscountedLinUCB_Fixed",
    "ParetoBanditStyle",
)
SCENARIOS_A = ("S0", "S1_sev", "S3_global")
SCENARIOS_B = ("LT_S0", "LT_clean")


def download_model() -> None:
    from huggingface_hub import snapshot_download

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id=MODEL_REPO,
        local_dir=str(MODEL_DIR),
        revision="1110a243fdf4706b3f48f1d95db1a4f5529b4d41",
        allow_patterns=["config.json","tokenizer.json","tokenizer_config.json","vocab.txt","special_tokens_map.json","model.safetensors"],
    )
    print(f"Downloaded {MODEL_REPO} to {MODEL_DIR}", flush=True)


def encode_minilm_tail254() -> None:
    import pandas as pd
    import torch
    from transformers import AutoModel, AutoTokenizer
    from src.run_phase2_suite import _clean_prompt_full, _norm_text_hash

    t0 = time.time()
    df = pd.read_pickle(ROOT / "data" / "routerbench_0shot.pkl")
    df = df.loc[df["eval_name"].ne("test-match")].copy()
    df["clean_text"] = [_clean_prompt_full(p) for p in df["prompt"].tolist()]
    df["norm_hash"] = [_norm_text_hash(t) for t in df["clean_text"].tolist()]
    df = df.drop_duplicates("norm_hash", keep="first").reset_index(drop=True)

    # Verify exact alignment with primary BGE archive
    ref = np.load(ROOT / "data" / "routerbench_0shot_bge_small_tok510.npz", allow_pickle=True)
    sids = df["sample_id"].astype(str).to_numpy()
    assert np.array_equal(sids, ref["sample_ids"].astype(str)), "sample_id order mismatch vs BGE archive!"

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Encoding {len(df)} prompts with local {MODEL_DIR} on {device} (tail-254 tokens)...", flush=True)
    tok = AutoTokenizer.from_pretrained(str(MODEL_DIR), local_files_only=True)
    model = AutoModel.from_pretrained(str(MODEL_DIR), local_files_only=True).to(device).eval()

    cls_id = tok.cls_token_id
    sep_id = tok.sep_token_id
    pad_id = tok.pad_token_id if tok.pad_token_id is not None else 0

    texts = df["clean_text"].tolist()
    embs = np.empty((len(texts), 384), dtype=np.float32)
    batch_size = 64
    with torch.no_grad():
        for start in range(0, len(texts), batch_size):
            batch_texts = texts[start : start + batch_size]
            raw_ids = tok(batch_texts, add_special_tokens=False, truncation=False)["input_ids"]
            seqs = [[cls_id] + ids[-254:] + [sep_id] for ids in raw_ids]
            max_len = max(len(s) for s in seqs)
            input_ids = np.full((len(seqs), max_len), pad_id, dtype=np.int64)
            attn_mask = np.zeros((len(seqs), max_len), dtype=np.int64)
            for i, s in enumerate(seqs):
                input_ids[i, : len(s)] = s
                attn_mask[i, : len(s)] = 1
            t_in = torch.from_numpy(input_ids).to(device)
            t_am = torch.from_numpy(attn_mask).to(device)
            out = model(input_ids=t_in, attention_mask=t_am)
            # Standard MiniLM mean pooling over non-pad tokens + L2 normalization
            mask_f = t_am.unsqueeze(-1).float()
            pooled = (out.last_hidden_state * mask_f).sum(dim=1) / mask_f.sum(dim=1).clamp(min=1e-9)
            pooled = torch.nn.functional.normalize(pooled, p=2, dim=1)
            embs[start : start + len(seqs)] = pooled.cpu().numpy().astype(np.float32)
            if (start // batch_size) % 100 == 0:
                print(f"  encoded {min(start + batch_size, len(texts))}/{len(texts)} ({time.time()-t0:.1f}s)", flush=True)

    np.savez_compressed(
        MINILM_NPZ,
        sample_ids=sids,
        norm_hashes=df["norm_hash"].astype(str).to_numpy(),
        embeddings=embs,
    )
    print(f"Saved MiniLM embeddings {embs.shape} to {MINILM_NPZ} in {time.time()-t0:.1f}s", flush=True)


_G: dict[str, Any] = {}


def _init_sim_worker(root_str: str, cfg: dict[str, Any]) -> None:
    for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[_v] = "1"
    from src import run_phase2_suite as runner

    root = Path(root_str)
    core = runner.import_core(root)
    data = runner.load_dataset(root, core, cfg)
    with np.load(MINILM_NPZ, allow_pickle=True) as arch:
        m_ids = runner.normalize_ids(arch["sample_ids"], "minilm sample_ids")
        assert np.array_equal(data.sample_ids, m_ids), "MiniLM sample_ids mismatch!"
        m_embs = np.asarray(arch["embeddings"], dtype=np.float32).copy()
    m_embs.setflags(write=False)
    data_minilm = runner.Dataset(
        data.sample_ids, data.families, m_embs, data.scores, data.costs,
        data.model_names, data.test_idx, data.dev_ids,
    )
    _G.update(root=root, core=core, cfg=cfg, data=data_minilm)


def _sim_worker(args: tuple[int, str]) -> list[dict[str, Any]]:
    from src import run_phase2_suite as runner

    seed, group_name = args
    core, cfg, data = _G["core"], _G["cfg"], _G["data"]
    layout = runner.make_group(data, seed, group_name)
    scenarios = SCENARIOS_A if group_name == "A" else SCENARIOS_B
    warm_idx, stream_idx = layout.warm_idx, layout.base_idx
    warm_x, stream_x = runner.centered_arrays(core, data, warm_idx, stream_idx, centered=True)
    rare_fams = list(runner.RARE_FAMS) if group_name == "B" else None

    out_recs: list[dict[str, Any]] = []
    for method in METHODS:
        for sc in scenarios:
            router, _ = runner.build_router(core, cfg, method, seed, data, warm_idx, warm_x)
            events = [core.DriftEvent(*spec) for spec in runner.EVENT_SPECS[sc]]
            event_seed = seed * 1000 + runner.SCENARIO_IDS[sc]
            scores_mod, masks, meta = core.apply_drift_events(
                data.scores[stream_idx].copy(),
                data.families[stream_idx],
                list(data.model_names),
                events,
                event_seed,
            )
            res = core.evaluate_router_on_stream(
                router,
                warm_x,
                data.scores[warm_idx].copy(),
                data.costs[warm_idx].copy(),
                stream_x,
                scores_mod,
                data.costs[stream_idx].copy(),
                data.families[stream_idx],
                masks,
                meta,
                lam_cost=float(cfg.get("lam_cost_default", 0.50)),
                rare_families=rare_fams,
            )
            res.pop("step_gaps", None)
            res.pop("step_chosen_u", None)
            res.pop("step_oracle_u", None)
            res.pop("trigger_events", None)
            out_recs.append({
                "suite": "secondary_minilm",
                "encoder": MODEL_REPO,
                "scenario": sc,
                "scenario_group": group_name,
                "method": method,
                "seed": seed,
                **res,
            })
    return out_recs


def run_simulation() -> None:
    from src import run_phase2_suite as runner
    from src.routing_core import compute_paired_stats

    t0 = time.time()
    cfg = runner.read_json(ROOT / "docs" / "frozen_phase2_config.json")
    runner.validate_config(cfg)
    jobs = [(s, g) for s in runner.SEEDS for g in ("A", "B")]
    all_recs: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=6, initializer=_init_sim_worker, initargs=(str(ROOT), cfg)) as ex:
        for idx, recs in enumerate(ex.map(_sim_worker, jobs), 1):
            all_recs.extend(recs)
            print(f"[MiniLM {idx:2d}/{len(jobs)}] records={len(all_recs)} ({time.time()-t0:.1f}s)", flush=True)

    out_jsonl = ROOT / "results" / "secondary_minilm_per_seed.jsonl"
    out_sum = ROOT / "results" / "secondary_minilm_summary.json"
    with out_jsonl.open("w", encoding="utf-8") as fh:
        for rec in all_recs:
            fh.write(runner.canonical_json(rec) + "\n")

    summary: dict[str, Any] = {"n_records": len(all_recs), "encoder": MODEL_REPO, "by_scenario": {}}
    for sc in SCENARIOS_A + SCENARIOS_B:
        sub = [r for r in all_recs if r["scenario"] == sc]
        sc_map = {}
        for m in METHODS:
            ms = sorted([r for r in sub if r["method"] == m], key=lambda x: x["seed"])
            sc_map[m] = {
                "mean_cum_gap": round(float(np.mean([r["cum_gap"] for r in ms])), 2),
                "std_cum_gap": round(float(np.std([r["cum_gap"] for r in ms], ddof=1)), 2),
                "mean_rare_clean_gap": (
                    round(float(np.mean([r["rare_clean_mean_gap"] for r in ms])), 5)
                    if sc in SCENARIOS_B
                    else None
                ),
            }
        rl = [r["cum_gap"] for r in sorted([r for r in sub if r["method"] == "RL_Decay_kNN"], key=lambda x: x["seed"])]
        hr = [r["cum_gap"] for r in sorted([r for r in sub if r["method"] == "LocalTrig_HardReset_kNN"], key=lambda x: x["seed"])]
        mc = [r["cum_gap"] for r in sorted([r for r in sub if r["method"] == "ModelClock_kNN_drift"], key=lambda x: x["seed"])]
        gt = [r["cum_gap"] for r in sorted([r for r in sub if r["method"] == "GlobalTrig_GlobalDec_matched"], key=lambda x: x["seed"])]
        summary["by_scenario"][sc] = {
            "methods": sc_map,
            "paired_RL_vs_ModelClock": compute_paired_stats(rl, mc),
            "paired_RL_vs_GlobalTrig_matched": compute_paired_stats(rl, gt),
            "paired_HardReset_vs_GlobalTrig_matched": compute_paired_stats(hr, gt),
        }

    out_sum.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(all_recs)} MiniLM records to {out_jsonl} & {out_sum} in {time.time()-t0:.1f}s", flush=True)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--download-only", action="store_true")
    p.add_argument("--encode-only", action="store_true")
    p.add_argument("--run-only", action="store_true")
    args = p.parse_args()
    if args.download_only:
        download_model()
    elif args.encode_only:
        encode_minilm_tail254()
    elif args.run_only:
        run_simulation()
    else:
        if not MODEL_DIR.exists():
            download_model()
        if not MINILM_NPZ.exists():
            encode_minilm_tail254()
        run_simulation()


if __name__ == "__main__":
    main()
