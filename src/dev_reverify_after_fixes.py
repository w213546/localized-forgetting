"""Fast DEV re-verification of ONLY the 4 fixed components + exact eta selection at z=3.6,
plus updated 1,000-step timing benchmark and clean frozen_phase2_config.json update.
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

    # 1. Re-measure exact 1,000-step timing after exact Cholesky LinUCB & multi-slave dLinUCB & logW kNN
    timing_report = run_1000_step_timing_benchmark(dev_eps[101], models)

    # Compute exact timing for the full 11-stream core suite (8x2.8k balanced + 3x5.0k long-tail = 37.4k steps/seed x 10 seeds = 374k steps)
    sum_sec = timing_report["sum_11_methods_1k_sec"]
    timing_report["est_10seed_11stream_1core_min"] = round((sum_sec * 374.0) / 60.0, 1)
    timing_report["est_10seed_11stream_6worker_min"] = round(((sum_sec * 374.0) / 60.0) / 4.5, 1)
    print(f"  Exact 10-seed x 11-stream (374k steps/method) est: {timing_report['est_10seed_11stream_1core_min']}m (1-core) / ~{timing_report['est_10seed_11stream_6worker_min']}m (6-worker)", flush=True)

    # 2. Re-verify affected methods + exact eta grid at calibrated z=3.6
    tasks: list[tuple[str, dict[str, Any]]] = [
        ("eta_2.5_z36", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 3.6, "eta": 2.5}}),
        ("eta_5.0_z36", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 3.6, "eta": 5.0}}),
        ("eta_8.0_z36", {"kind": "knn", "kwargs": {"mode": "rl_decay", "z_thresh": 3.6, "eta": 8.0}}),
        ("hard_reset_z36", {"kind": "knn", "kwargs": {"mode": "local_trig_hard_reset", "z_thresh": 3.6}}),
        ("global_trig_z36_e5", {"kind": "knn", "kwargs": {"mode": "global_trig_global_dec", "z_thresh": 3.6, "eta": 5.0}}),
        ("global_trig_z36_e8", {"kind": "knn", "kwargs": {"mode": "global_trig_global_dec", "z_thresh": 3.6, "eta": 8.0}}),
        ("lin_0.997_0.25", {"kind": "linucb", "kwargs": {"gamma": 0.997, "alpha": 0.25}}),
        ("lin_0.995_0.25", {"kind": "linucb", "kwargs": {"gamma": 0.995, "alpha": 0.25}}),
        ("lin_0.99_0.25", {"kind": "linucb", "kwargs": {"gamma": 0.99, "alpha": 0.25}}),
        ("pareto_0.02", {"kind": "linucb", "kwargs": {"gamma": 0.997, "alpha": 0.25, "staleness_coef": 0.02}}),
        ("dlin_0.40", {"kind": "dlinucb", "kwargs": {"alpha": 0.25, "delta_bad": 0.40}}),
        ("dlin_0.50", {"kind": "dlinucb", "kwargs": {"alpha": 0.25, "delta_bad": 0.50}}),
        ("dlin_0.60", {"kind": "dlinucb", "kwargs": {"alpha": 0.25, "delta_bad": 0.60}}),
    ]

    print(f"\n=== Re-verifying {len(tasks)} Affected Configs on DEV (6 workers) ===", flush=True)
    res_map: dict[str, dict[str, Any]] = {}
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=(models, dev_eps, dev_mix)) as ex:
        for label, res in ex.map(_eval_config_worker, tasks):
            res_map[label] = res
            print(
                f"  {label:18s} -> macro={res['macro_dev_gap']:6.2f} | "
                f"S0={res['S0']['mean_cum_gap']:5.1f} (t={res['S0']['mean_triggers']:4.1f}) | "
                f"S0m={res['S0_mix']['mean_cum_gap']:5.1f} (t={res['S0_mix']['mean_triggers']:4.1f}) | "
                f"S1={res['S1_severe']['mean_cum_gap']:5.1f} | S1m={res['S1_mod']['mean_cum_gap']:5.1f} | S3={res['S3_global']['mean_cum_gap']:5.1f}",
                flush=True,
            )

    prev_cfg = json.loads(FROZEN_CFG_JSON.read_text(encoding="utf-8"))
    prev_dev = json.loads(DEV_REPORT_JSON.read_text(encoding="utf-8"))

    eta_sub = {k.split("_")[1]: res_map[k] for k in res_map if k.startswith("eta_")}
    best_eta = float(min(eta_sub.keys(), key=lambda k: eta_sub[k]["macro_dev_gap"]))

    lin_sub = {k.replace("lin_", ""): res_map[k] for k in res_map if k.startswith("lin_")}
    best_lin_k = min(lin_sub.keys(), key=lambda k: lin_sub[k]["macro_dev_gap"])
    best_lin_g, best_lin_a = float(best_lin_k.split("_")[0]), float(best_lin_k.split("_")[1])

    dlin_sub = {k.replace("dlin_", ""): res_map[k] for k in res_map if k.startswith("dlin_")}
    best_dlin_db = float(min(dlin_sub.keys(), key=lambda k: dlin_sub[k]["macro_dev_gap"]))

    prev_cfg["config_version"] = "phase2-frozen-v2-post-audit"
    prev_cfg["RL_Decay_kNN"] = {"z_thresh": 3.6, "eta": best_eta}
    prev_cfg["LocalTrig_HardReset_kNN"] = {"z_thresh": 3.6}
    prev_cfg["GlobalTrig_GlobalDec_kNN"] = {"z_thresh": 3.6, "eta": best_eta}
    prev_cfg["DiscountedLinUCB_Fixed"] = {"gamma": best_lin_g, "alpha": best_lin_a, "reg": 1.0}
    prev_cfg["ParetoBanditStyle"] = {"gamma": 0.997, "alpha": best_lin_a, "reg": 1.0, "staleness_coef": 0.02}
    prev_cfg["dLinUCB"] = {"alpha": best_lin_a, "reg": 1.0, "tau_win": 40, "delta_bad": best_dlin_db}
    prev_cfg["timing_benchmark"] = timing_report

    FROZEN_CFG_JSON.write_text(json.dumps(prev_cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    prev_dev["frozen_config"] = prev_cfg
    prev_dev["post_fix_dev_reverification"] = res_map
    DEV_REPORT_JSON.write_text(json.dumps(prev_dev, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nPost-fix DEV re-verification done in {time.time() - t0:.1f}s! Updated {FROZEN_CFG_JSON}", flush=True)


if __name__ == "__main__":
    main()
