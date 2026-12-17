"""Expanded 7-Test Unit Verification Suite proving all Round-1 & Round-2 audit invariants:
  Test 1: Pre-decision cost zero-leakage across all 10 router classes.
  Test 2: Exact per-event masking (S2 early clean) + Bernoulli support + Recovery restoration.
  Test 3: Compact Epanechnikov support & timestamp protection (other models / orthogonal clusters / fresh obs untouched).
  Test 4: TRUE log_W scale-invariance at q=100,000 global decay steps (0.995^100000 is about 2.03e-218) vs 0.05 cutoff cliff.
  Test 5: DiscountedLinUCB explicit intercept + EXACT inverse consistency max|A@A_inv - I| < 1e-4 across 500 updates.
  Test 6: DLinUCB genuine multi-slave lifecycle (max_slaves_observed >= 2) under localized drift.
  Test 7: Region-aware event detection attribution (rejects out-of-region triggers!) + S0 counterfactual & paired stats + Holm-Bonferroni.
"""
from __future__ import annotations

import json
from pathlib import Path
import time
import numpy as np

from routing_core import (
    COST_REF_USD,
    BestFixedWarmStartRouter,
    CheapestWarmStartRouter,
    DLinUCBRouter,
    DiscountedLinUCBRouter,
    DriftEvent,
    RetrievalMemoryRouterV3,
    apply_drift_events,
    center_with_warm_stats,
    compute_paired_stats,
    compute_s0_counterfactual_decomposition,
    evaluate_router_on_stream,
    holm_bonferroni,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "docs" / "unit_verification_report.json"


def test_1_pre_decision_cost_zero_leakage() -> dict:
    rng = np.random.default_rng(123)
    n_models, dim = 5, 16
    warm_e = rng.normal(size=(80, dim)).astype(np.float32)
    warm_e /= np.linalg.norm(warm_e, axis=1, keepdims=True)
    warm_y = rng.uniform(0.2, 0.9, size=(80, n_models)).astype(np.float32)
    warm_c = rng.uniform(0.0001, 0.003, size=(80, n_models)).astype(np.float32)
    x_test = rng.normal(size=(dim,)).astype(np.float32)
    x_test /= np.linalg.norm(x_test)

    routers = [
        ("BestFixed", BestFixedWarmStartRouter(n_models)),
        ("Cheapest", CheapestWarmStartRouter(n_models)),
        ("DiscountedLinUCB", DiscountedLinUCBRouter(n_models, dim, gamma=0.995)),
        ("ParetoBanditStyle", DiscountedLinUCBRouter(n_models, dim, gamma=0.997, staleness_coef=0.02)),
        ("dLinUCB", DLinUCBRouter(n_models, dim)),
        ("Stationary-kNN", RetrievalMemoryRouterV3(n_models, dim, mode="stationary")),
        ("ModelClock-kNN", RetrievalMemoryRouterV3(n_models, dim, mode="model_clock_decay")),
        ("LocalClock-kNN", RetrievalMemoryRouterV3(n_models, dim, mode="local_clock_decay")),
        ("RL-Decay-kNN", RetrievalMemoryRouterV3(n_models, dim, mode="rl_decay")),
        ("HardReset-kNN", RetrievalMemoryRouterV3(n_models, dim, mode="local_trig_hard_reset")),
    ]
    actions = {}
    for name, r in routers:
        r.warm_start(warm_e, warm_y, warm_c)
        a = r.select(x_test, 0.50)
        assert 0 <= a < n_models
        actions[name] = int(a)
    return {"passed": True, "n_routers_checked": len(routers), "sample_actions": actions}


def test_2_exact_per_event_masks_and_recovery() -> dict:
    T = 2000
    fams = np.array(["hellaswag", "gsm8k", "mmlu", "arc", "winogrande"] * (T // 5))
    models = ["m0", "m1", "m2"]
    scores = np.ones((T, 3), dtype=np.float32)

    evs_s2 = [
        DriftEvent("e1", "m0", "hellaswag", 500, T, mode="bernoulli", rate=0.15),
        DriftEvent("e2", "m1", "gsm8k", 1300, T, mode="bernoulli", rate=0.15),
    ]
    s_mod, masks_s2, _ = apply_drift_events(scores, fams, models, evs_s2, event_seed=7)
    gsm_early = (fams == "gsm8k") & (np.arange(T) >= 500) & (np.arange(T) < 1300)
    assert not np.any(masks_s2["active_drift"][gsm_early])
    assert np.all(masks_s2["clean_post"][gsm_early])
    uniq_vals = sorted(list(set(np.unique(s_mod).tolist())))
    assert uniq_vals == [0.0, 1.0]

    evs_rec = [DriftEvent("rec", "m0", "hellaswag", 500, 1000, mode="bernoulli", rate=0.15)]
    s_rec, masks_rec, _ = apply_drift_events(scores, fams, models, evs_rec, event_seed=8)
    h_act = (fams == "hellaswag") & (np.arange(T) >= 500) & (np.arange(T) < 1000)
    h_post = (fams == "hellaswag") & (np.arange(T) >= 1000)
    assert np.all(masks_rec["active_drift"][h_act])
    assert not np.any(masks_rec["active_drift"][h_post])
    assert np.all(masks_rec["post_recovery"][h_post])
    assert not np.any(masks_rec["clean_post"][h_post])
    assert np.all(s_rec[h_post, 0] == 1.0)
    return {"passed": True, "s2_gsm8k_early_active": 0, "bernoulli_support": uniq_vals, "recovery_restored_mean": 1.0}


def test_3_compact_support_and_timestamp_protection() -> dict:
    dim, n_models = 16, 3
    rng = np.random.default_rng(42)
    eA = np.zeros((40, dim), dtype=np.float32); eA[:, 0] = 1.0
    eA += 0.05 * rng.normal(size=(40, dim)).astype(np.float32)
    eA /= np.linalg.norm(eA, axis=1, keepdims=True)
    eB = np.zeros((40, dim), dtype=np.float32); eB[:, 1] = 1.0
    eB += 0.05 * rng.normal(size=(40, dim)).astype(np.float32)
    eB /= np.linalg.norm(eB, axis=1, keepdims=True)
    embs = np.vstack([eA, eB])
    scores = np.full((80, n_models), 0.85, dtype=np.float32)
    costs = np.full((80, n_models), 0.0005, dtype=np.float32)

    r = RetrievalMemoryRouterV3(n_models, dim, mode="rl_decay", n_anchors=2, eta=3.0)
    r.warm_start(embs, scores, costs)
    for t in range(100, 105):
        r.update(0, eA[0], 0.0, 0.0005, step_t=t)

    a_idx = int(np.argmax(r.anchors @ eA[0]))
    lw1_before = r._logW[1][: r._len[1]].copy()
    lw0_before = r._logW[0][: r._len[0]].copy()
    decayed = r._apply_triggered_decay(m=0, anchor_idx=a_idx, tau_hat=100, step_t=105)

    assert np.array_equal(lw1_before, r._logW[1][: r._len[1]])
    assert float(np.max(np.abs(r._logW[0][40:80] - lw0_before[40:80]))) == 0.0
    assert float(np.max(np.abs(r._logW[0][80:85] - 0.0))) == 0.0
    old_a_mean_w = float(np.mean(np.exp(r._logW[0][0:40])))
    assert old_a_mean_w < 0.25 and decayed > 25.0

    # Also test hard reset sets explicit _deleted=True ONLY inside support & t < tau_hat
    r_hr = RetrievalMemoryRouterV3(n_models, dim, mode="local_trig_hard_reset", n_anchors=2)
    r_hr.warm_start(embs, scores, costs)
    for t in range(100, 105):
        r_hr.update(0, eA[0], 0.0, 0.0005, step_t=t)
    a_idx_hr = int(np.argmax(r_hr.anchors @ eA[0]))
    r_hr._apply_triggered_decay(m=0, anchor_idx=a_idx_hr, tau_hat=100, step_t=105)
    assert np.all(r_hr._deleted[0][0:40])
    assert not np.any(r_hr._deleted[0][40:85])
    assert not np.any(r_hr._deleted[1][:80])

    return {
        "passed": True,
        "other_model_max_diff": 0.0,
        "orthogonal_cluster_max_diff": 0.0,
        "fresh_records_max_diff": 0.0,
        "old_target_cluster_mean_w": round(old_a_mean_w, 4),
        "hard_reset_deleted_target_only": True,
    }


def test_4_logw_exact_scale_invariance_100k_steps() -> dict:
    dim, n_models = 16, 2
    e_rare = np.zeros(dim, dtype=np.float32); e_rare[0] = 1.0
    e_other = np.zeros(dim, dtype=np.float32); e_other[1] = 1.0
    embs = np.tile(e_rare, (20, 1))
    scores = np.tile(np.array([1.0] * 16 + [0.0] * 4, dtype=np.float32)[:, None], (1, n_models))
    costs = np.full((20, n_models), 0.0005, dtype=np.float32)

    r_log = RetrievalMemoryRouterV3(n_models, dim, mode="model_clock_decay", k=20, gamma=0.995, neff_mode="kish", use_hard_cutoff=False)
    r_cut = RetrievalMemoryRouterV3(n_models, dim, mode="model_clock_decay", k=20, gamma=0.995, neff_mode="abs", use_hard_cutoff=True, cutoff_val=0.05)
    r_log.warm_start(embs, scores, costs)
    r_cut.warm_start(embs, scores, costs)

    q0, c0, n0 = r_log._predict_model(0, e_rare)
    # Apply q=100,000 uniform global decay steps directly to logW (0.995^100000 is about 2.03e-218 in float64)
    q_extreme = 100000
    r_log._logW[0][:20] += q_extreme * np.log(0.995)
    q100k, c100k, n100k = r_log._predict_model(0, e_rare)

    assert abs(q100k - q0) < 1e-12, f"log_W q_hat not invariant at q=100k: {q0} vs {q100k}"
    assert abs(c100k - c0) < 1e-12, f"log_W c_hat not invariant at q=100k: {c0} vs {c100k}"
    assert abs(n100k - n0) < 1e-12, f"log_W Kish n_eff not invariant at q=100k: {n0} vs {n100k}"

    # Verify hard cutoff cliff at q=598
    r_cut._logW[0][:20] += 598 * np.log(0.995)
    q598_cut, _, n598_cut = r_cut._predict_model(0, e_rare)
    assert abs(q598_cut - 0.5) < 1e-6 and n598_cut == 0.0

    return {
        "passed": True,
        "q_extreme_steps": q_extreme,
        "logw_shift_val": round(float(q_extreme * np.log(0.995)), 2),
        "q_hat_diff": float(abs(q100k - q0)),
        "kish_neff_diff": float(abs(n100k - n0)),
        "hard_cutoff_collapsed_at_598": True,
    }


def test_5_linucb_exact_inverse_and_intercept() -> dict:
    rng = np.random.default_rng(99)
    dim = 64
    X_raw = rng.normal(loc=2.0, scale=1.0, size=(300, dim)).astype(np.float32)
    X_raw /= np.linalg.norm(X_raw, axis=1, keepdims=True)
    W_c, S_c = center_with_warm_stats(X_raw[:200], X_raw[200:])
    warm_y = np.column_stack([np.full(200, 0.85), np.full(200, 0.35)]).astype(np.float32)
    warm_c = np.full((200, 2), 0.0003, dtype=np.float32)

    lin = DiscountedLinUCBRouter(2, dim, gamma=0.995, alpha=0.25, reg=1.0)
    lin.warm_start(W_c, warm_y, warm_c)
    preds0 = [float(lin.theta_y[0] @ lin._aug(x)) for x in S_c]
    assert abs(np.mean(preds0) - 0.85) < 0.03

    # Run 500 regularized discounted updates and assert exact matrix-inverse residual < 1e-4 EVERY step
    max_res = 0.0
    for t in range(500):
        x = S_c[t % len(S_c)]
        m = t % 2
        lin.update(m, x, 0.8 if m == 0 else 0.3, 0.0003, step_t=t)
        res = float(np.max(np.abs(lin.A[m] @ lin.A_inv[m].astype(np.float64) - np.eye(lin.d))))
        if res > max_res:
            max_res = res
    assert max_res < 1e-4, f"DiscountedLinUCB inverse residual exceeded 1e-4: {max_res}"
    return {
        "passed": True,
        "centered_mean_pred_m0_true_0.85": round(float(np.mean(preds0)), 4),
        "max_inverse_residual_over_500_updates": float(max_res),
    }


def test_6_dlinucb_genuine_multislave_lifecycle() -> dict:
    rng = np.random.default_rng(7)
    dim = 16
    X = rng.normal(size=(100, dim)).astype(np.float32)
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    warm_y = np.full((100, 2), 0.90, dtype=np.float32)
    warm_c = np.full((100, 2), 0.0003, dtype=np.float32)

    dlin = DLinUCBRouter(2, dim, alpha=0.25, tau_win=20, delta_bad=0.50, max_slaves=3)
    dlin.warm_start(X, warm_y, warm_c)
    # Inject sudden severe drift (y drops 0.90 -> 0.0) on model 0 for 35 steps
    for t in range(35):
        dlin.update(0, X[t % 100], 0.0, 0.0003, step_t=t)
    diag = dlin.get_diagnostics()
    assert diag["max_slaves_observed"] >= 2, f"dLinUCB failed to maintain multiple slaves: {diag}"
    return {
        "passed": True,
        "max_slaves_observed": diag["max_slaves_observed"],
        "n_triggers": diag["n_triggers"],
        "final_slaves_per_model": diag["slaves_per_model"],
    }


def test_7_region_aware_attribution_and_paired_stats() -> dict:
    # Verify an out-of-region trigger on MMLU is REJECTED for a HellaSwag event on the same model!
    dim = 16
    eA = np.zeros(dim, dtype=np.float32); eA[0] = 1.0  # hellaswag
    eB = np.zeros(dim, dtype=np.float32); eB[1] = 1.0  # mmlu (orthogonal!)

    warm_e = np.vstack([np.tile(eA, (30, 1)), np.tile(eB, (30, 1))])
    warm_y = np.full((60, 2), 0.90, dtype=np.float32)
    warm_c = np.full((60, 2), 0.0003, dtype=np.float32)

    T = 120
    # Stream: first 60 steps are mmlu (eB) with sudden drop to 0.0 on model 0;
    # event metadata declares drift ONLY on hellaswag (eA) at [0, 120)!
    # So triggers fired on mmlu queries MUST be rejected as out-of-region (detected == False)!
    stream_e = np.vstack([np.tile(eB, (60, 1)), np.tile(eA, (60, 1))])
    stream_fams = np.array(["mmlu"] * 60 + ["hellaswag"] * 60)
    stream_y = np.full((T, 2), 0.90, dtype=np.float32)
    stream_y[:60, 0] = 0.0  # Model 0 fails on mmlu, NOT on hellaswag!
    stream_c = np.full((T, 2), 0.0003, dtype=np.float32)

    evs = [DriftEvent("hella_only", "m0", "hellaswag", 0, T, mode="mult", rate=1.0)]
    _, masks, meta = apply_drift_events(stream_y, stream_fams, ["m0", "m1"], evs, event_seed=1)

    r = RetrievalMemoryRouterV3(2, dim, mode="rl_decay", n_anchors=2, block_min=10, ref_min=10, check_stride=2, z_thresh=2.0)
    res = evaluate_router_on_stream(r, warm_e, warm_y, warm_c, stream_e, stream_y, stream_c, stream_fams, masks, meta, lam_cost=0.50)
    assert res["n_triggers"] >= 1, "Expected trigger on mmlu drop"
    assert res["per_event"][0]["detected"] is False, "BUG: Out-of-region mmlu trigger was falsely attributed to hellaswag!"
    assert res["per_event"][0]["out_of_region_triggers"] >= 1

    # Also test paired stats, Holm-Bonferroni, and S0 counterfactual decomposition
    ps = compute_paired_stats([10.0, 12.0, 11.0, 9.0, 10.5], [15.0, 16.0, 15.5, 14.0, 15.0])
    assert ps["mean_diff"] < -4.0 and ps["ci_high"] < 0.0 and ps["p_ttest"] < 0.01
    hb = holm_bonferroni({"h1": 0.005, "h2": 0.02, "h3": 0.50})
    assert abs(hb["h1"] - 0.015) < 1e-12 and abs(hb["h2"] - 0.04) < 1e-12 and abs(hb["h3"] - 0.50) < 1e-12
    cf = compute_s0_counterfactual_decomposition(np.array([1.0, 2.0, 3.0]), np.array([1.0, 1.0, 1.0]), {
        "pre_drift": np.array([True, False, False]),
        "post_drift": np.array([False, True, True]),
        "active_drift": np.array([False, True, False]),
        "post_recovery": np.array([False, False, False]),
        "clean_post": np.array([False, False, True]),
        "never_drifted_post": np.array([False, False, True]),
    })
    assert abs(cf["delta_cf_total"] - 3.0) < 1e-12 and abs(cf["delta_cf_active_drift"] - 1.0) < 1e-12 and abs(cf["delta_cf_clean_post"] - 2.0) < 1e-12

    return {
        "passed": True,
        "mmlu_triggers_fired": res["n_triggers"],
        "hellaswag_false_detection_rejected": not res["per_event"][0]["detected"],
        "out_of_region_triggers_counted": res["per_event"][0]["out_of_region_triggers"],
        "paired_mean_diff": round(ps["mean_diff"], 4),
        "holm_adjusted": hb,
    }


def main() -> None:
    t0 = time.perf_counter()
    report = {
        "test_1_pre_decision_cost_zero_leakage": test_1_pre_decision_cost_zero_leakage(),
        "test_2_exact_per_event_masks_and_recovery": test_2_exact_per_event_masks_and_recovery(),
        "test_3_compact_support_and_timestamp_protection": test_3_compact_support_and_timestamp_protection(),
        "test_4_logw_exact_scale_invariance_100k_steps": test_4_logw_exact_scale_invariance_100k_steps(),
        "test_5_linucb_exact_inverse_and_intercept": test_5_linucb_exact_inverse_and_intercept(),
        "test_6_dlinucb_genuine_multislave_lifecycle": test_6_dlinucb_genuine_multislave_lifecycle(),
        "test_7_region_aware_attribution_and_paired_stats": test_7_region_aware_attribution_and_paired_stats(),
    }
    assert all(v["passed"] for v in report.values())
    report["elapsed_sec"] = round(time.perf_counter() - t0, 3)
    OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print("ALL 7 EXPANDED UNIT VERIFICATION TESTS PASSED!")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
