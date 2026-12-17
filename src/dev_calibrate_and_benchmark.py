"""DEV-only calibration, 1,000-step timing benchmark, and immutable DEV/TEST split freezing.

Strict anti-leakage contract:
- Locks ALL 3,000 Pilot v1/v2 sample_ids permanently into DEV (never touched by Phase 2 TEST).
- Phase 2 TEST pool uses ONLY the remaining 33,478 untouched unique queries.
- All hyperparameter grids are selected STRICTLY on DEV streams (3 seeds x 5 scenarios)
  and frozen into docs/frozen_phase2_config.json BEFORE Phase 2 TEST is ever run.
"""
from __future__ import annotations

import ast
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import time
from typing import Any
import numpy as np
import pandas as pd

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

from routing_core import (
    COST_REF_USD,
    DLinUCBRouter,
    DiscountedLinUCBRouter,
    DriftEvent,
    RetrievalMemoryRouterV3,
    apply_drift_events,
    center_with_warm_stats,
    evaluate_router_on_stream,
)

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "routerbench_0shot.pkl"
EMB_NPZ = ROOT / "data" / "routerbench_0shot_bge_small_tok510.npz"
SPLIT_JSON = ROOT / "docs" / "split_manifest.json"
FROZEN_CFG_JSON = ROOT / "results" / "dev_exploratory_config.json"
DEV_REPORT_JSON = ROOT / "results" / "dev_exploratory_report.json"
DEV_REPORT_JSON.parent.mkdir(parents=True, exist_ok=True)

MAJOR5 = ["gsm8k", "mmlu", "hellaswag", "arc", "winogrande"]
LAM_DEFAULT = 0.50
ALL_SCENARIOS = ["S0", "S0_mix", "S1_severe", "S1_mod", "S3_global"]
DEV_SEEDS = [101, 102, 103]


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
    return hashlib.sha256(" ".join(s.lower().split()).encode("utf-8")).hexdigest()[:16]


def load_clean_dataset_and_embeddings() -> tuple[pd.DataFrame, list[str], np.ndarray]:
    df = pd.read_pickle(DATA_PATH)
    df = df[df["eval_name"] != "test-match"].copy()
    df["clean_text"] = [clean_prompt_full(p) for p in df["prompt"].tolist()]
    df["norm_hash"] = [norm_text_hash(t) for t in df["clean_text"].tolist()]
    df = df.drop_duplicates(subset=["norm_hash"], keep="first").reset_index(drop=True)
    df["family"] = df["eval_name"].map(coarse_family)
    models = sorted([c.replace("|total_cost", "") for c in df.columns if c.endswith("|total_cost")])
    cached = np.load(EMB_NPZ, allow_pickle=True)
    assert len(cached["sample_ids"]) == len(df) and np.array_equal(cached["sample_ids"], df["sample_id"].to_numpy())
    return df, models, cached["embeddings"].astype(np.float32)


def build_and_save_split_manifest(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    frozen_split = json.loads((ROOT / "docs" / "split_manifest.json").read_text(encoding="utf-8"))
    pilot_ids = set(frozen_split["dev_sample_ids"])
    if len(pilot_ids) != 3000 or not pilot_ids.issubset(set(df["sample_id"].astype(str))):
        raise ValueError("Frozen DEV set is incomplete or absent from clean data")
    test_hashes = sorted(df.loc[~df["sample_id"].astype(str).isin(pilot_ids), "norm_hash"].tolist())
    if len(test_hashes) != 33478 or hashlib.sha256(",".join(test_hashes).encode()).hexdigest() != frozen_split["test_norm_hash_sha256"]:
        raise ValueError("TEST hashes disagree with the frozen manifest")

    is_dev = df["sample_id"].astype(str).isin(pilot_ids).to_numpy()
    dev_idx = np.where(is_dev)[0]
    test_idx = np.where(~is_dev)[0]
    assert len(set(dev_idx.tolist()) & set(test_idx.tolist())) == 0
    assert len(dev_idx) == 3000

    manifest = {
        "split_version": "phase2-frozen-v1",
        "total_clean_unique": int(len(df)),
        "dev_count": int(len(dev_idx)),
        "test_untouched_count": int(len(test_idx)),
        "dev_family_counts": {k: int(v) for k, v in df.iloc[dev_idx]["family"].value_counts().items()},
        "test_family_counts": {k: int(v) for k, v in df.iloc[test_idx]["family"].value_counts().items()},
        "dev_sample_ids": df.iloc[dev_idx]["sample_id"].astype(str).tolist(),
        "test_norm_hash_sha256": hashlib.sha256(
            ",".join(sorted(df.iloc[test_idx]["norm_hash"].tolist())).encode("utf-8")
        ).hexdigest(),
    }
    if set(manifest["dev_sample_ids"]) != pilot_ids:
        raise ValueError("Unexpected DEV IDs")
    print(f"Validated frozen split from {SPLIT_JSON}: DEV={len(dev_idx)}, TEST_UNTOUCHED={len(test_idx)}", flush=True)
    return dev_idx, test_idx


def build_dev_episode(
    df: pd.DataFrame, models: list[str], embs_raw: np.ndarray, dev_idx: np.ndarray, seed: int, mix_shift: bool = False
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    fams_all = df["family"].to_numpy()
    scores_all = df[models].to_numpy(dtype=np.float32)
    costs_all = df[[f"{m}|total_cost" for m in models]].to_numpy(dtype=np.float32)

    warm_ids = []
    rem_by_fam: dict[str, list[int]] = {}
    for fam in MAJOR5:
        f_idx = dev_idx[fams_all[dev_idx] == fam]
        perm = rng.permutation(f_idx)
        warm_ids.extend(perm[:100].tolist())
        rem_by_fam[fam] = perm[100:600].tolist()

    if not mix_shift:
        stream_ids = []
        for fam in MAJOR5:
            stream_ids.extend(rem_by_fam[fam])
        stream_ids = rng.permutation(np.array(stream_ids))
    else:
        p1, p2 = [], []
        alloc1 = {"mmlu": 300, "hellaswag": 300, "gsm8k": 240, "arc": 80, "winogrande": 80}
        for fam in MAJOR5:
            k1 = alloc1[fam]
            p1.extend(rem_by_fam[fam][:k1])
            p2.extend(rem_by_fam[fam][k1:])
        stream_ids = np.concatenate([rng.permutation(np.array(p1)), rng.permutation(np.array(p2))])

    warm_ids = np.array(warm_ids)
    warm_e, stream_e = center_with_warm_stats(embs_raw[warm_ids], embs_raw[stream_ids])
    return {
        "warm_e": warm_e,
        "warm_y": scores_all[warm_ids],
        "warm_c": costs_all[warm_ids],
        "stream_e": stream_e,
        "stream_y": scores_all[stream_ids],
        "stream_c": costs_all[stream_ids],
        "stream_fams": fams_all[stream_ids],
    }


def make_router(spec: dict[str, Any], n_m: int, d: int, seed: int):
    kind = spec["kind"]
    kw = dict(spec.get("kwargs", {}))
    if kind == "knn":
        return RetrievalMemoryRouterV3(n_m, d, kmeans_seed=seed, **kw)
    if kind == "linucb":
        return DiscountedLinUCBRouter(n_m, d, **kw)
    if kind == "dlinucb":
        return DLinUCBRouter(n_m, d, **kw)
    raise ValueError(kind)


# Global worker state for ProcessPoolExecutor
_G_MODELS: list[str] = []
_G_DEV_EPS: dict[int, dict[str, Any]] = {}
_G_DEV_MIX: dict[int, dict[str, Any]] = {}


def _init_worker(models: list[str], dev_eps: dict[int, dict[str, Any]], dev_mix: dict[int, dict[str, Any]]) -> None:
    global _G_MODELS, _G_DEV_EPS, _G_DEV_MIX
    _G_MODELS = models
    _G_DEV_EPS = dev_eps
    _G_DEV_MIX = dev_mix


def _eval_config_worker(task: tuple[str, dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    label, spec = task
    n_m = len(_G_MODELS)
    d = _G_DEV_EPS[DEV_SEEDS[0]]["stream_e"].shape[1]
    out: dict[str, Any] = {}
    for sc in ALL_SCENARIOS:
        gaps, trigs, checks, act_gaps, cln_gaps = [], [], [], [], []
        for s in DEV_SEEDS:
            ep = _G_DEV_MIX[s] if sc == "S0_mix" else _G_DEV_EPS[s]
            T = len(ep["stream_e"])
            if sc in ("S0", "S0_mix"):
                evs = []
            elif sc == "S1_severe":
                evs = [DriftEvent("s1", "zero-one-ai/Yi-34B-Chat", "hellaswag", int(0.3 * T), T, mode="bernoulli", rate=0.15)]
            elif sc == "S1_mod":
                evs = [DriftEvent("s1m", "zero-one-ai/Yi-34B-Chat", "hellaswag", int(0.3 * T), T, mode="bernoulli", rate=0.70)]
            elif sc == "S3_global":
                evs = [DriftEvent("s3", "zero-one-ai/Yi-34B-Chat", None, int(0.3 * T), T, mode="bernoulli", rate=0.15)]
            else:
                raise ValueError(sc)
            y_mod, masks, meta = apply_drift_events(ep["stream_y"], ep["stream_fams"], _G_MODELS, evs, event_seed=s * 100 + 7)
            router = make_router(spec, n_m, d, s)
            r = evaluate_router_on_stream(
                router, ep["warm_e"], ep["warm_y"], ep["warm_c"],
                ep["stream_e"], y_mod, ep["stream_c"], ep["stream_fams"],
                masks, meta, lam_cost=LAM_DEFAULT,
            )
            gaps.append(r["cum_gap"])
            trigs.append(r["n_triggers"])
            checks.append(r["n_checks"])
            act_gaps.append(r["active_drift_cum_gap"])
            cln_gaps.append(r["clean_post_cum_gap"])
        out[sc] = {
            "mean_cum_gap": round(float(np.mean(gaps)), 2),
            "mean_active_gap": round(float(np.mean(act_gaps)), 2),
            "mean_clean_gap": round(float(np.mean(cln_gaps)), 2),
            "mean_triggers": round(float(np.mean(trigs)), 2),
            "any_trigger_rate": round(float(np.mean([t > 0 for t in trigs])), 3),
            "triggers_per_1k_checks": round(1000.0 * float(np.sum(trigs)) / max(float(np.sum(checks)), 1.0), 3),
        }
    out["macro_dev_gap"] = round(float(np.mean([out[sc]["mean_cum_gap"] for sc in ALL_SCENARIOS])), 2)
    return label, out


def run_1000_step_timing_benchmark(
    ep: dict[str, Any], models: list[str]
) -> dict[str, Any]:
    T = 1000
    s_e, s_y, s_c, s_f = ep["stream_e"][:T], ep["stream_y"][:T], ep["stream_c"][:T], ep["stream_fams"][:T]
    evs = [DriftEvent("s1_bench", "zero-one-ai/Yi-34B-Chat", "hellaswag", 300, T, mode="bernoulli", rate=0.15)]
    y_mod, masks, meta = apply_drift_events(s_y, s_f, models, evs, event_seed=1001)
    n_m, d = len(models), s_e.shape[1]

    specs = [
        ("Stationary-kNN", {"kind": "knn", "kwargs": {"mode": "stationary"}}),
        ("ModelClock-kNN", {"kind": "knn", "kwargs": {"mode": "model_clock_decay", "gamma": 0.995}}),
        ("GlobalClock-kNN", {"kind": "knn", "kwargs": {"mode": "global_clock_decay", "gamma": 0.999}}),
        ("SlidingWindow-kNN", {"kind": "knn", "kwargs": {"mode": "sliding_window", "window": 150}}),
        ("LocalClock-kNN", {"kind": "knn", "kwargs": {"mode": "local_clock_decay", "gamma_loc": 0.95}}),
        ("GlobalTrig-GlobalDec-kNN", {"kind": "knn", "kwargs": {"mode": "global_trig_global_dec", "z_thresh": 2.8, "eta": 3.5}}),
        ("LocalTrig-HardReset-kNN", {"kind": "knn", "kwargs": {"mode": "local_trig_hard_reset", "z_thresh": 2.8}}),
        ("RL-Decay-kNN", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 2.8, "eta": 3.5}}),
        ("DiscountedLinUCB-Fixed", {"kind": "linucb", "kwargs": {"gamma": 0.997, "alpha": 0.25}}),
        ("ParetoBanditStyle", {"kind": "linucb", "kwargs": {"gamma": 0.997, "alpha": 0.25, "staleness_coef": 0.02}}),
        ("dLinUCB", {"kind": "dlinucb", "kwargs": {"alpha": 0.25}}),
    ]
    print("\n=== 1,000-Step Timing Benchmark (Single Core) ===", flush=True)
    timings = {}
    total_1k_sec = 0.0
    for name, sp in specs:
        t0 = time.perf_counter()
        res = evaluate_router_on_stream(make_router(sp, n_m, d, 101), ep["warm_e"], ep["warm_y"], ep["warm_c"], s_e, y_mod, s_c, s_f, masks, meta, lam_cost=LAM_DEFAULT)
        dt = time.perf_counter() - t0
        total_1k_sec += dt
        timings[name] = {
            "wall_sec_1000_steps": round(dt, 3),
            "decision_p50_ms": res["decision_p50_ms"],
            "decision_p95_ms": res["decision_p95_ms"],
            "update_p50_ms": res["update_p50_ms"],
        }
        print(f"  {name:26s}: {dt:6.3f}s | dec p50={res['decision_p50_ms']:.3f}ms p95={res['decision_p95_ms']:.3f}ms | upd p50={res['update_p50_ms']:.3f}ms", flush=True)

    # 10 seeds x 8 scenarios (~268k steps across 11 methods), run across 6 workers (~4.5x speedup)
    est_single_min = (total_1k_sec * 268.0) / 60.0
    est_6core_min = est_single_min / 4.5
    print(f"  Sum 11 methods / 1,000 steps = {total_1k_sec:.2f}s -> Est. 10-seed x 8-scen core: {est_single_min:.1f}m (1-core) / ~{est_6core_min:.1f}m (6-worker parallel)", flush=True)
    return {
        "per_method": timings,
        "sum_11_methods_1k_sec": round(total_1k_sec, 3),
        "est_10seed_8scen_1core_min": round(est_single_min, 1),
        "est_10seed_8scen_6worker_min": round(est_6core_min, 1),
    }


def main() -> None:
    t_start = time.time()
    df, models, embs_raw = load_clean_dataset_and_embeddings()
    dev_idx, _ = build_and_save_split_manifest(df)
    dev_eps = {s: build_dev_episode(df, models, embs_raw, dev_idx, seed=s, mix_shift=False) for s in DEV_SEEDS}
    dev_mix = {s: build_dev_episode(df, models, embs_raw, dev_idx, seed=s, mix_shift=True) for s in DEV_SEEDS}

    timing_report = run_1000_step_timing_benchmark(dev_eps[101], models)

    # Build full parallel DEV task list (Stage 1: grids + detector z calibration)
    stage1_tasks: list[tuple[str, dict[str, Any]]] = []
    for g in [1.0, 0.999, 0.997, 0.995, 0.99, 0.98, 0.97]:
        stage1_tasks.append((f"mc_{g}", {"kind": "knn", "kwargs": {"mode": "model_clock_decay", "gamma": g}}))
    for g in [0.9995, 0.999, 0.997, 0.995]:
        stage1_tasks.append((f"gc_{g}", {"kind": "knn", "kwargs": {"mode": "global_clock_decay", "gamma": g}}))
    for w in [50, 150, 500, 1500]:
        stage1_tasks.append((f"sw_{w}", {"kind": "knn", "kwargs": {"mode": "sliding_window", "window": w}}))
    for gl in [0.99, 0.97, 0.95, 0.92, 0.88]:
        stage1_tasks.append((f"lc_{gl}", {"kind": "knn", "kwargs": {"mode": "local_clock_decay", "gamma_loc": gl}}))
    for zt in [2.4, 2.7, 3.0, 3.3]:
        stage1_tasks.append((f"rlz_{zt}", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": zt, "eta": 3.5}}))
    for g in [0.999, 0.997, 0.995, 0.99]:
        for a in [0.15, 0.25]:
            stage1_tasks.append((f"lin_{g}_{a}", {"kind": "linucb", "kwargs": {"gamma": g, "alpha": a}}))
    for db in [0.25, 0.32, 0.40]:
        stage1_tasks.append((f"dlin_{db}", {"kind": "dlinucb", "kwargs": {"alpha": 0.25, "delta_bad": db}}))

    print(f"\n=== Running {len(stage1_tasks)} DEV Calibration Configs in Parallel (6 workers) ===", flush=True)
    res_map: dict[str, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=(models, dev_eps, dev_mix)) as ex:
        for label, res in ex.map(_eval_config_worker, stage1_tasks):
            res_map[label] = res
            print(
                f"  {label:14s} -> macro={res['macro_dev_gap']:6.2f} | "
                f"S0={res['S0']['mean_cum_gap']:5.1f} (t={res['S0']['mean_triggers']:4.1f}) | "
                f"S0m={res['S0_mix']['mean_cum_gap']:5.1f} (t={res['S0_mix']['mean_triggers']:4.1f}) | "
                f"S1={res['S1_severe']['mean_cum_gap']:5.1f} | S1m={res['S1_mod']['mean_cum_gap']:5.1f} | S3={res['S3_global']['mean_cum_gap']:5.1f}",
                flush=True,
            )

    mc_grid = {k.replace("mc_", ""): res_map[k] for k in res_map if k.startswith("mc_")}
    gc_grid = {k.replace("gc_", ""): res_map[k] for k in res_map if k.startswith("gc_")}
    sw_grid = {k.replace("sw_", ""): res_map[k] for k in res_map if k.startswith("sw_")}
    lc_grid = {k.replace("lc_", ""): res_map[k] for k in res_map if k.startswith("lc_")}
    det_grid = {k.replace("rlz_", ""): res_map[k] for k in res_map if k.startswith("rlz_")}
    lin_grid = {k.replace("lin_", ""): res_map[k] for k in res_map if k.startswith("lin_")}
    dlin_grid = {k.replace("dlin_", ""): res_map[k] for k in res_map if k.startswith("dlin_")}

    best_mc_g = float(min(mc_grid.keys(), key=lambda k: mc_grid[k]["macro_dev_gap"]))
    best_gc_g = float(min(gc_grid.keys(), key=lambda k: gc_grid[k]["macro_dev_gap"]))
    best_sw_w = int(min(sw_grid.keys(), key=lambda k: sw_grid[k]["macro_dev_gap"]))
    best_lc_g = float(min(lc_grid.keys(), key=lambda k: lc_grid[k]["macro_dev_gap"]))

    # Strict stationary false-alarm calibration on S0 + S0_mix first
    qual_z = [
        k for k in det_grid.keys()
        if det_grid[k]["S0"]["mean_triggers"] <= 2.0 and det_grid[k]["S0_mix"]["mean_triggers"] <= 2.5
    ]
    best_z = float(min(qual_z, key=lambda k: det_grid[k]["macro_dev_gap"])) if qual_z else float(
        min(det_grid.keys(), key=lambda k: det_grid[k]["S0"]["mean_triggers"] + det_grid[k]["S0_mix"]["mean_triggers"])
    )
    best_lin_key = min(lin_grid.keys(), key=lambda k: lin_grid[k]["macro_dev_gap"])
    best_lin_g = float(best_lin_key.split("_")[0])
    best_lin_a = float(best_lin_key.split("_")[1])
    best_dlin_db = float(min(dlin_grid.keys(), key=lambda k: dlin_grid[k]["macro_dev_gap"]))

    # Stage 2: eta grid + LocalTrig-HardReset + GlobalTrig-GlobalDec + ParetoBanditStyle at calibrated best_z
    stage2_tasks = [
        ("eta_2.0", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": best_z, "eta": 2.0}}),
        ("eta_3.5", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": best_z, "eta": 3.5}}),
        ("eta_5.0", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": best_z, "eta": 5.0}}),
        ("eta_8.0", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": best_z, "eta": 8.0}}),
        ("hard_reset", {"kind": "knn", "kwargs": {"mode": "local_trig_hard_reset", "z_thresh": best_z}}),
        ("global_trig", {"kind": "knn", "kwargs": {"mode": "global_trig_global_dec", "z_thresh": best_z, "eta": 3.5}}),
        ("pareto_0.02", {"kind": "linucb", "kwargs": {"gamma": 0.997, "alpha": best_lin_a, "staleness_coef": 0.02}}),
    ]
    res2: dict[str, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=(models, dev_eps, dev_mix)) as ex:
        for label, res in ex.map(_eval_config_worker, stage2_tasks):
            res2[label] = res
            print(
                f"  [Stage2] {label:12s} -> macro={res['macro_dev_gap']:6.2f} | "
                f"S0={res['S0']['mean_cum_gap']:5.1f} (t={res['S0']['mean_triggers']:4.1f}) | "
                f"S1={res['S1_severe']['mean_cum_gap']:5.1f} | S1m={res['S1_mod']['mean_cum_gap']:5.1f} | S3={res['S3_global']['mean_cum_gap']:5.1f}",
                flush=True,
            )

    eta_grid = {k.replace("eta_", ""): res2[k] for k in res2 if k.startswith("eta_")}
    best_eta = float(min(eta_grid.keys(), key=lambda k: eta_grid[k]["macro_dev_gap"]))

    frozen_cfg = {
        "config_version": "phase2-frozen-v1",
        "cost_ref_usd": COST_REF_USD,
        "lam_cost_default": LAM_DEFAULT,
        "encoder": {"name": "BAAI/bge-small-en-v1.5", "truncation": "tail_510_tokens_plus_cls_sep"},
        "centering": "unsupervised_warm_start_mean_only",
        "knn_shared": {"k": 30, "tau": 12.0, "beta": 0.25, "neff_mode": "kish", "use_hard_cutoff": False},
        "ModelClock_kNN": {"gamma": best_mc_g},
        "GlobalClock_kNN": {"gamma": best_gc_g},
        "SlidingWindow_kNN": {"window": best_sw_w},
        "LocalClock_kNN": {"gamma_loc": best_lc_g},
        "CalibratedDetector": {"n_anchors": 10, "block_min": 14, "ref_min": 15, "check_stride": 4, "z_thresh": best_z},
        "RL_Decay_kNN": {"z_thresh": best_z, "eta": best_eta},
        "LocalTrig_HardReset_kNN": {"z_thresh": best_z},
        "GlobalTrig_GlobalDec_kNN": {"z_thresh": best_z, "eta": best_eta},
        "DiscountedLinUCB_Fixed": {"gamma": best_lin_g, "alpha": best_lin_a, "reg": 1.0},
        "ParetoBanditStyle": {"gamma": 0.997, "alpha": best_lin_a, "reg": 1.0, "staleness_coef": 0.02},
        "dLinUCB": {"alpha": best_lin_a, "reg": 1.0, "tau_win": 40, "delta_bad": best_dlin_db},
        "timing_benchmark": timing_report,
    }
    FROZEN_CFG_JSON.write_text(json.dumps(frozen_cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    DEV_REPORT_JSON.write_text(
        json.dumps(
            {
                "frozen_config": frozen_cfg,
                "dev_grids": {
                    "ModelClock_kNN": mc_grid,
                    "GlobalClock_kNN": gc_grid,
                    "SlidingWindow_kNN": sw_grid,
                    "LocalClock_kNN": lc_grid,
                    "RL_Decay_z_calibration": det_grid,
                    "RL_Decay_eta_grid": eta_grid,
                    "LocalTrig_HardReset": res2["hard_reset"],
                    "GlobalTrig_GlobalDec": res2["global_trig"],
                    "DiscountedLinUCB_Fixed": lin_grid,
                    "ParetoBanditStyle": res2["pareto_0.02"],
                    "dLinUCB": dlin_grid,
                },
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    print(f"\nDEV Calibration completed in {time.time() - t_start:.1f}s! Frozen config saved to {FROZEN_CFG_JSON}", flush=True)


if __name__ == "__main__":
    main()
