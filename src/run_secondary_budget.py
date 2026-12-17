"""Secondary Robustness Check 1: 3-Tier Budget-Paced Non-Stationary Routing.

Follows docs/frozen_phase2_config.json -> secondary_checks_protocol.budget_paced_subexperiment:
- Streams: S1_sev (Group A, T=2,800) and LT_clean (Group B, T=5,000), 10 paired seeds [201..210].
- 3 budget tiers (tight=p25, medium=p50, loose=p75) derived STRICTLY from each seed's
  warm-start per-query mean model cost distribution (zero TEST leakage).
- Shared primal-dual outer loop (dual_lr=0.05, lam_max=5.0) built into routing_core.evaluate_router_on_stream.
- Methods (7): Stationary_kNN, ModelClock_kNN_drift, GlobalTrig_GlobalDec_matched,
  LocalTrig_HardReset_kNN, RL_Decay_kNN, DiscountedLinUCB_Fixed, ParetoBanditStyle.
- Output: results/secondary_budget_per_seed.jsonl (420 records) + results/secondary_budget_summary.json.
"""
from __future__ import annotations

import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import run_phase2_suite as runner
from src.routing_core import compute_paired_stats

METHODS = (
    "Stationary_kNN",
    "ModelClock_kNN_drift",
    "GlobalTrig_GlobalDec_matched",
    "LocalTrig_HardReset_kNN",
    "RL_Decay_kNN",
    "DiscountedLinUCB_Fixed",
    "ParetoBanditStyle",
)
STREAMS = (("A", "S1_sev"), ("B", "LT_clean"))
TIERS = (("tight_p25", 0.25), ("medium_p50", 0.50), ("loose_p75", 0.75))
DUAL_LR = 0.05
LAM_MAX = 5.0

_G: dict[str, Any] = {}


def _init_worker(root_str: str, cfg: dict[str, Any]) -> None:
    root = Path(root_str)
    core = runner.import_core(root)
    data = runner.load_dataset(root, core, cfg)
    _G.update(root=root, core=core, cfg=cfg, data=data)


def _run_seed_stream(args: tuple[int, str, str]) -> list[dict[str, Any]]:
    seed, group_name, scenario = args
    core = _G["core"]
    cfg = _G["cfg"]
    data = _G["data"]

    layout = runner.make_group(data, seed, group_name)
    warm_idx, stream_idx = layout.warm_idx, layout.base_idx
    warm_x, stream_x = runner.centered_arrays(core, data, warm_idx, stream_idx, centered=True)
    warm_c = data.costs[warm_idx]
    # Warm-start-only per-query mean model cost quantiles (zero TEST leakage)
    warm_query_mean_c = warm_c.mean(axis=1)
    tier_budgets = {name: float(np.quantile(warm_query_mean_c, q)) for name, q in TIERS}

    events = [core.DriftEvent(*spec) for spec in runner.EVENT_SPECS[scenario]]
    event_seed = seed * 1000 + runner.SCENARIO_IDS[scenario]
    scores_mod, masks, per_event_meta = core.apply_drift_events(
        data.scores[stream_idx].copy(),
        data.families[stream_idx],
        list(data.model_names),
        events,
        event_seed,
    )
    rare_fams = list(runner.RARE_FAMS) if group_name == "B" else None

    records: list[dict[str, Any]] = []
    for tier_name, _ in TIERS:
        budget_usd = tier_budgets[tier_name]
        for method in METHODS:
            router, _ = runner.build_router(core, cfg, method, seed, data, warm_idx, warm_x)
            res = core.evaluate_router_on_stream(
                router,
                warm_x,
                data.scores[warm_idx].copy(),
                warm_c.copy(),
                stream_x,
                scores_mod,
                data.costs[stream_idx].copy(),
                data.families[stream_idx],
                masks,
                per_event_meta,
                lam_cost=float(cfg.get("lam_cost_default", 0.50)),
                budget_per_query_usd=budget_usd,
                dual_lr=DUAL_LR,
                lam_max=LAM_MAX,
                rare_families=rare_fams,
            )
            res.pop("step_gaps", None)
            res.pop("step_chosen_u", None)
            res.pop("step_oracle_u", None)
            res.pop("trigger_events", None)
            rec = {
                "suite": "secondary_budget",
                "scenario": scenario,
                "scenario_group": group_name,
                "tier": tier_name,
                "budget_per_query_usd": budget_usd,
                "method": method,
                "seed": seed,
                "budget_ratio": float(res["mean_est_cost_usd"] / max(budget_usd, 1e-12)),
                "budget_overshoot_pct": float(100.0 * (res["mean_est_cost_usd"] - budget_usd) / max(budget_usd, 1e-12)),
                **res,
            }
            records.append(rec)
    return records


def main() -> None:
    t0 = time.time()
    cfg = runner.read_json(ROOT / "docs" / "frozen_phase2_config.json")
    runner.validate_config(cfg)
    jobs = [(seed, grp, sc) for seed in runner.SEEDS for grp, sc in STREAMS]
    out_jsonl = ROOT / "results" / "secondary_budget_per_seed.jsonl"
    out_sum = ROOT / "results" / "secondary_budget_summary.json"
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)

    all_records: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=6, initializer=_init_worker, initargs=(str(ROOT), cfg)) as ex:
        for idx, recs in enumerate(ex.map(_run_seed_stream, jobs), 1):
            all_records.extend(recs)
            print(f"[Budget {idx:2d}/{len(jobs)}] total_records={len(all_records)} ({time.time()-t0:.1f}s)", flush=True)

    with out_jsonl.open("w", encoding="utf-8") as fh:
        for rec in all_records:
            fh.write(runner.canonical_json(rec) + "\n")

    # Build clean summary table (quality, est cost, overshoot%, cum_gap, rare_clean_mean_gap)
    summary: dict[str, Any] = {"n_records": len(all_records), "by_scenario_tier": {}}
    for _, sc in STREAMS:
        summary["by_scenario_tier"][sc] = {}
        for tier_name, _ in TIERS:
            tier_map: dict[str, Any] = {}
            sub = [r for r in all_records if r["scenario"] == sc and r["tier"] == tier_name]
            mean_budget = float(np.mean([r["budget_per_query_usd"] for r in sub]))
            for m in METHODS:
                ms = sorted([r for r in sub if r["method"] == m], key=lambda x: x["seed"])
                tier_map[m] = {
                    "mean_quality": round(float(np.mean([r["mean_quality"] for r in ms])), 5),
                    "mean_est_cost_usd": round(float(np.mean([r["mean_est_cost_usd"] for r in ms])), 6),
                    "mean_overshoot_pct": round(float(np.mean([r["budget_overshoot_pct"] for r in ms])), 2),
                    "mean_cum_gap": round(float(np.mean([r["cum_gap"] for r in ms])), 2),
                    "mean_rare_clean_gap": (
                        round(float(np.mean([r["rare_clean_mean_gap"] for r in ms])), 5)
                        if sc == "LT_clean"
                        else None
                    ),
                }
            # Paired quality comparison RL_Decay vs ParetoBanditStyle & ModelClock_kNN_drift
            rl_q = [r["mean_quality"] for r in sorted([r for r in sub if r["method"] == "RL_Decay_kNN"], key=lambda x: x["seed"])]
            pb_q = [r["mean_quality"] for r in sorted([r for r in sub if r["method"] == "ParetoBanditStyle"], key=lambda x: x["seed"])]
            mc_q = [r["mean_quality"] for r in sorted([r for r in sub if r["method"] == "ModelClock_kNN_drift"], key=lambda x: x["seed"])]
            hr_q = [r["mean_quality"] for r in sorted([r for r in sub if r["method"] == "LocalTrig_HardReset_kNN"], key=lambda x: x["seed"])]
            summary["by_scenario_tier"][sc][tier_name] = {
                "mean_budget_usd": round(mean_budget, 6),
                "methods": tier_map,
                "paired_quality_RL_vs_ParetoBandit": compute_paired_stats(rl_q, pb_q),
                "paired_quality_RL_vs_ModelClock": compute_paired_stats(rl_q, mc_q),
                "paired_quality_HardReset_vs_ParetoBandit": compute_paired_stats(hr_q, pb_q),
            }

    out_sum.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {len(all_records)} budget-paced records to {out_jsonl} & {out_sum} in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
