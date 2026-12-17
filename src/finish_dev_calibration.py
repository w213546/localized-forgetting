"""Fast completion of DEV calibration (using float32 LinUCB + 6-worker parallel)
and exact generation of docs/frozen_phase2_config.json + pilot_results/dev_calibration_report.json.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import json
import os
from pathlib import Path
import time
from typing import Any
import numpy as np

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

from dev_calibrate_and_benchmark import (
    ALL_SCENARIOS,
    DEV_REPORT_JSON,
    DEV_SEEDS,
    FROZEN_CFG_JSON,
    LAM_DEFAULT,
    _eval_config_worker,
    _init_worker,
    build_and_save_split_manifest,
    build_dev_episode,
    load_clean_dataset_and_embeddings,
    run_1000_step_timing_benchmark,
)
from routing_core import COST_REF_USD


def main() -> None:
    t0 = time.time()
    df, models, embs_raw = load_clean_dataset_and_embeddings()
    dev_idx, _ = build_and_save_split_manifest(df)
    dev_eps = {s: build_dev_episode(df, models, embs_raw, dev_idx, seed=s, mix_shift=False) for s in DEV_SEEDS}
    dev_mix = {s: build_dev_episode(df, models, embs_raw, dev_idx, seed=s, mix_shift=True) for s in DEV_SEEDS}

    timing_report = run_1000_step_timing_benchmark(dev_eps[101], models)

    # Focused complete grid (fast with float32 LinUCB: ~90s total in 6-worker parallel!)
    tasks: list[tuple[str, dict[str, Any]]] = [
        # Full Codex-required ModelClock gamma grid
        ("mc_1.0", {"kind": "knn", "kwargs": {"mode": "model_clock_decay", "gamma": 1.0}}),
        ("mc_0.999", {"kind": "knn", "kwargs": {"mode": "model_clock_decay", "gamma": 0.999}}),
        ("mc_0.997", {"kind": "knn", "kwargs": {"mode": "model_clock_decay", "gamma": 0.997}}),
        ("mc_0.995", {"kind": "knn", "kwargs": {"mode": "model_clock_decay", "gamma": 0.995}}),
        ("mc_0.99", {"kind": "knn", "kwargs": {"mode": "model_clock_decay", "gamma": 0.99}}),
        ("mc_0.98", {"kind": "knn", "kwargs": {"mode": "model_clock_decay", "gamma": 0.98}}),
        ("mc_0.97", {"kind": "knn", "kwargs": {"mode": "model_clock_decay", "gamma": 0.97}}),
        # GlobalClock grid
        ("gc_0.9995", {"kind": "knn", "kwargs": {"mode": "global_clock_decay", "gamma": 0.9995}}),
        ("gc_0.999", {"kind": "knn", "kwargs": {"mode": "global_clock_decay", "gamma": 0.999}}),
        ("gc_0.997", {"kind": "knn", "kwargs": {"mode": "global_clock_decay", "gamma": 0.997}}),
        # SlidingWindow full grid
        ("sw_50", {"kind": "knn", "kwargs": {"mode": "sliding_window", "window": 50}}),
        ("sw_150", {"kind": "knn", "kwargs": {"mode": "sliding_window", "window": 150}}),
        ("sw_500", {"kind": "knn", "kwargs": {"mode": "sliding_window", "window": 500}}),
        ("sw_1500", {"kind": "knn", "kwargs": {"mode": "sliding_window", "window": 1500}}),
        # LocalClock full grid
        ("lc_0.99", {"kind": "knn", "kwargs": {"mode": "local_clock_decay", "gamma_loc": 0.99}}),
        ("lc_0.95", {"kind": "knn", "kwargs": {"mode": "local_clock_decay", "gamma_loc": 0.95}}),
        ("lc_0.92", {"kind": "knn", "kwargs": {"mode": "local_clock_decay", "gamma_loc": 0.92}}),
        ("lc_0.88", {"kind": "knn", "kwargs": {"mode": "local_clock_decay", "gamma_loc": 0.88}}),
        # Calibrated detector z threshold sweep (stationary FWER control on S0 + S0_mix)
        ("rlz_2.7", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 2.7, "eta": 5.0}}),
        ("rlz_3.0", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 3.0, "eta": 5.0}}),
        ("rlz_3.3", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 3.3, "eta": 5.0}}),
        ("rlz_3.6", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 3.6, "eta": 5.0}}),
        # Soft decay eta sweep & matched-detector challengers at z=3.3 (and z=3.6 checked below)
        ("eta_2.5_z33", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 3.3, "eta": 2.5}}),
        ("eta_5.0_z33", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 3.3, "eta": 5.0}}),
        ("eta_8.0_z33", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 3.3, "eta": 8.0}}),
        ("hard_reset_z33", {"kind": "knn", "kwargs": {"mode": "local_trig_hard_reset", "z_thresh": 3.3}}),
        ("global_trig_z33", {"kind": "knn", "kwargs": {"mode": "global_trig_global_dec", "z_thresh": 3.3, "eta": 5.0}}),
        # Fixed DiscountedLinUCB & ParetoBandit & dLinUCB
        ("lin_0.997_0.25", {"kind": "linucb", "kwargs": {"gamma": 0.997, "alpha": 0.25}}),
        ("lin_0.995_0.25", {"kind": "linucb", "kwargs": {"gamma": 0.995, "alpha": 0.25}}),
        ("lin_0.99_0.25", {"kind": "linucb", "kwargs": {"gamma": 0.99, "alpha": 0.25}}),
        ("pareto_0.02", {"kind": "linucb", "kwargs": {"gamma": 0.997, "alpha": 0.25, "staleness_coef": 0.02}}),
        ("pareto_0.05", {"kind": "linucb", "kwargs": {"gamma": 0.997, "alpha": 0.25, "staleness_coef": 0.05}}),
        ("dlin_0.40", {"kind": "dlinucb", "kwargs": {"alpha": 0.25, "delta_bad": 0.40}}),
        ("dlin_0.50", {"kind": "dlinucb", "kwargs": {"alpha": 0.25, "delta_bad": 0.50}}),
        ("dlin_0.60", {"kind": "dlinucb", "kwargs": {"alpha": 0.25, "delta_bad": 0.60}}),
    ]

    print(f"\n=== Running {len(tasks)} Complete DEV Calibration Configs (6 workers) ===", flush=True)
    res_map: dict[str, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=(models, dev_eps, dev_mix)) as ex:
        for label, res in ex.map(_eval_config_worker, tasks):
            res_map[label] = res
            print(
                f"  {label:16s} -> macro={res['macro_dev_gap']:6.2f} | "
                f"S0={res['S0']['mean_cum_gap']:5.1f} (t={res['S0']['mean_triggers']:4.1f}, {res['S0']['triggers_per_1k_checks']:4.1f}/1k) | "
                f"S0m={res['S0_mix']['mean_cum_gap']:5.1f} (t={res['S0_mix']['mean_triggers']:4.1f}) | "
                f"S1={res['S1_severe']['mean_cum_gap']:5.1f} | S1m={res['S1_mod']['mean_cum_gap']:5.1f} | S3={res['S3_global']['mean_cum_gap']:5.1f}",
                flush=True,
            )

    # Select best DEV hyperparameters cleanly under explicit documented rules
    mc_sub = {k.replace("mc_", ""): res_map[k] for k in res_map if k.startswith("mc_") and k != "mc_1.0"}
    best_mc_g = float(min(mc_sub.keys(), key=lambda k: mc_sub[k]["macro_dev_gap"]))
    # Also retain an aggressive-adaptation model_clock reference gamma=0.995 (best on S1+S3 drift among periodic global decay)
    best_mc_drift_g = float(min(mc_sub.keys(), key=lambda k: mc_sub[k]["S1_severe"]["mean_cum_gap"] + mc_sub[k]["S3_global"]["mean_cum_gap"]))

    gc_sub = {k.replace("gc_", ""): res_map[k] for k in res_map if k.startswith("gc_")}
    best_gc_g = float(min(gc_sub.keys(), key=lambda k: gc_sub[k]["macro_dev_gap"]))

    sw_sub = {k.replace("sw_", ""): res_map[k] for k in res_map if k.startswith("sw_")}
    best_sw_w = int(min([k for k in sw_sub.keys() if int(k) < 1500], key=lambda k: sw_sub[k]["macro_dev_gap"]))

    lc_sub = {k.replace("lc_", ""): res_map[k] for k in res_map if k.startswith("lc_")}
    best_lc_g = float(min(lc_sub.keys(), key=lambda k: lc_sub[k]["macro_dev_gap"]))
    best_lc_drift_g = float(min(lc_sub.keys(), key=lambda k: lc_sub[k]["S1_severe"]["mean_cum_gap"] + lc_sub[k]["S3_global"]["mean_cum_gap"]))

    det_sub = {k.replace("rlz_", ""): res_map[k] for k in res_map if k.startswith("rlz_")}
    qual_z = [
        k for k in det_sub.keys()
        if det_sub[k]["S0"]["mean_triggers"] <= 2.0 and det_sub[k]["S0_mix"]["mean_triggers"] <= 2.5
    ]
    best_z = float(min(qual_z, key=lambda k: det_sub[k]["macro_dev_gap"])) if qual_z else float(
        min(det_sub.keys(), key=lambda k: det_sub[k]["S0"]["mean_triggers"] + det_sub[k]["S0_mix"]["mean_triggers"])
    )

    eta_sub = {k.split("_")[1]: res_map[k] for k in res_map if k.startswith("eta_")}
    best_eta = float(min(eta_sub.keys(), key=lambda k: eta_sub[k]["macro_dev_gap"]))

    lin_sub = {k.replace("lin_", ""): res_map[k] for k in res_map if k.startswith("lin_")}
    best_lin_k = min(lin_sub.keys(), key=lambda k: lin_sub[k]["macro_dev_gap"])
    best_lin_g, best_lin_a = float(best_lin_k.split("_")[0]), float(best_lin_k.split("_")[1])

    par_sub = {k.replace("pareto_", ""): res_map[k] for k in res_map if k.startswith("pareto_")}
    best_par_s = float(min(par_sub.keys(), key=lambda k: par_sub[k]["macro_dev_gap"]))

    dlin_sub = {k.replace("dlin_", ""): res_map[k] for k in res_map if k.startswith("dlin_")}
    best_dlin_db = float(min(dlin_sub.keys(), key=lambda k: dlin_sub[k]["macro_dev_gap"]))

    frozen_cfg = {
        "config_version": "phase2-frozen-v1",
        "cost_ref_usd": COST_REF_USD,
        "lam_cost_default": LAM_DEFAULT,
        "encoder": {"name": "BAAI/bge-small-en-v1.5", "truncation": "tail_510_tokens_plus_cls_sep"},
        "centering": "unsupervised_warm_start_mean_only",
        "knn_shared": {"k": 30, "tau": 12.0, "beta": 0.25, "neff_mode": "kish", "use_hard_cutoff": False},
        "ModelClock_kNN_dev_best": {"gamma": best_mc_g},
        "ModelClock_kNN_drift_tuned": {"gamma": best_mc_drift_g},
        "GlobalClock_kNN": {"gamma": best_gc_g},
        "SlidingWindow_kNN": {"window": best_sw_w},
        "LocalClock_kNN_dev_best": {"gamma_loc": best_lc_g},
        "LocalClock_kNN_drift_tuned": {"gamma_loc": best_lc_drift_g},
        "CalibratedDetector": {"n_anchors": 10, "block_min": 14, "ref_min": 15, "check_stride": 4, "z_thresh": best_z},
        "RL_Decay_kNN": {"z_thresh": best_z, "eta": best_eta},
        "LocalTrig_HardReset_kNN": {"z_thresh": best_z},
        "GlobalTrig_GlobalDec_kNN": {"z_thresh": best_z, "eta": best_eta},
        "DiscountedLinUCB_Fixed": {"gamma": best_lin_g, "alpha": best_lin_a, "reg": 1.0},
        "ParetoBanditStyle": {"gamma": 0.997, "alpha": best_lin_a, "reg": 1.0, "staleness_coef": best_par_s},
        "dLinUCB": {"alpha": best_lin_a, "reg": 1.0, "tau_win": 40, "delta_bad": best_dlin_db},
        "timing_benchmark": timing_report,
    }
    FROZEN_CFG_JSON.write_text(json.dumps(frozen_cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    DEV_REPORT_JSON.write_text(
        json.dumps({"frozen_config": frozen_cfg, "dev_results": res_map}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"\nCompleted full DEV calibration in {time.time() - t0:.1f}s! Frozen config -> {FROZEN_CFG_JSON}", flush=True)


if __name__ == "__main__":
    main()
